"""Run that embeds pieces of every part, for the case studies on change within a play
(RQ34 to RQ37) and for other studies that need to know where in a play something is said.

The site has one vector for each part. Stage 03 made it as the mean of the vectors of windows
of 1,024 tokens and did not keep the windows. This run makes vectors for pieces of a part: runs
of 256 tokens (about 200 words) of the part's speeches in the order in which they are spoken.

This script needs the embedding model, so it is run on the machine that made the site's
embeddings (stage 03). There, from the folder code/:

    python case_studies/rq34_piece_embed.py

If the data are not in the folder data/ beside code/, name the project folder as for stage 03:

    CHAR_CLUSTERING_BASE=<project folder on that machine> \\
        python case_studies/rq34_piece_embed.py

Stage 03 embedded the 9,638 parts in 5 minutes 15 seconds (July 2026). This run embeds about
the same amount of text one and a half times, so it should take about 10 minutes after the
model is loaded. It can be run in the same session as rq32_control_embed.py.

It reads    character_documents.csv (or .csv.gz) in the data folder;
            docs/case-studies/play_order.csv, written by playorder.py: for every part, how to
            put the words of its text in the order of the play, and a checksum of the result;
            embeddings.npy in the data folder, if it is there, only for the check in step 4.
It writes   rq34_piece_embeddings.npz in the data folder (about 200 MB).
It changes  no other file.

Afterwards, put rq34_piece_embeddings.npz in the data folder of the repository. The case-study
scripts rq34 to rq37 find it there.

Why the order file is needed
  The table joins the text of a part speech prefix by speech prefix (all speeches printed under
  "Ham.", then all under "Hamlet.", and so on), so the stored text of most long parts does not
  run in the order of the play. playorder.py finds the place of every word in the play from the
  TEI files. That needs the TEI files and is done beforehand; this script only moves the words.

What the script does
  1. For every part it takes the column speech_text_embedding as it stands (the text the site's
     vectors were made from) and moves its words into the order of the play as the order file
     says. For a part whose stored text is already in order nothing is moved.
  2. It compares a checksum of every ordered text with the order file. If one differs it stops
     before the model is loaded, because the vectors would not belong to the texts that the
     case studies read.
  3. It cuts every ordered text twice with the rule of stage 03 (its function chunk_document:
     cuts on token boundaries; a last piece shorter than a quarter of the size is joined to the
     piece before it): into windows of 1,024 tokens, the size of stage 03, and into pieces of
     256 tokens. It embeds them with the functions of stage 03: the same model, the same
     instruction, one vector for each window and each piece. A part that is one window (or one
     piece) long is not embedded again: its stored vector is the vector of that window.
  4. Check. For the parts whose stored text is already in the order of the play and that are
     two windows or longer, the windows are those of stage 03, so their weighted mean must give
     the stored vector again. The run passes if the cosine is at least 0.99 for at least 95%
     of these parts.
  5. It writes the vectors (as 16-bit numbers), for each of them the part it belongs to, its
     number of tokens and its first and last character in the ordered text, and the settings
     of the run.

Options
  --check-only   build the ordered texts, compare the checksums and stop (no model).
  --input        the table of documents, if it is not in the data folder.
  --order        the order file, if the folder docs/ is somewhere else.
  --output       where to write the vectors.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent                                          # the folder code/
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import playorder as P  # noqa: E402  (needs numpy only; the TEI reader is not used here)

OUT_NAME = "rq34_piece_embeddings.npz"
WINDOW, PIECE = 1024, 256
COLS = ["character_id", "speech_text_embedding"]


def load_stage(file: str):
    """A stage of the pipeline as a module (the file names start with a digit)."""
    if str(CODE) not in sys.path:
        sys.path.insert(0, str(CODE))                       # the stages import config
    spec = importlib.util.spec_from_file_location("stage" + file[:2], str(CODE / file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find_documents(data_dir: Path) -> Path:
    for name in ("character_documents.csv", "character_documents.csv.gz"):
        if (data_dir / name).exists():
            return data_dir / name
    raise SystemExit(f"no character_documents.csv or .csv.gz in {data_dir}")


def ordered_texts(src: Path, order_file: Path):
    """(ids, texts, moved): every part's embedded text in the order of the play, checked against
    the order file; moved[i] is True where words were moved."""
    import pandas as pd
    df = pd.read_csv(src, usecols=COLS, dtype=str, keep_default_na=False)[COLS]
    order = P.read_order_file(order_file)
    ids = df["character_id"].tolist()
    if ids != [o[0] for o in order]:
        raise SystemExit(f"The table has {len(ids)} parts and the order file {len(order)}, or their order differs. "
                         "Nothing was embedded.")
    texts, moved, bad = [], [], []
    for stored, (cid, runs, want) in zip(df["speech_text_embedding"], order):
        text = P.text_from_runs(stored.split(), runs) if runs else stored
        if P.checksum(text) != want:
            bad.append(cid)
        texts.append(text)
        moved.append(bool(runs))
    if bad:
        raise SystemExit(f"The texts on this machine are not the texts that the case studies read: the ordered text "
                         f"differs for {len(bad)} parts (first: {', '.join(bad[:5])}). Nothing was embedded.")
    return ids, texts, moved


def cuts(offsets, size: int):
    """[(first character, last character + 1, tokens)] of the pieces of one text: the rule of
    chunk_document() in 03_embed.py, keeping the places of the cuts."""
    n = len(offsets)
    if n == 0:
        return [(0, 0, 0)]                                 # a text without a token is one empty piece
    starts = list(range(0, n, size))
    if len(starts) > 1 and (n - starts[-1]) < size // 4:
        starts.pop()                                        # a short last piece joins the one before it
    out = []
    for si, s in enumerate(starts):
        e = starts[si + 1] if si + 1 < len(starts) else n
        out.append((int(offsets[s][0]), int(offsets[e - 1][1]), e - s))
    return out


def cut_all(texts, tokenizer, S3, sizes):
    """For every size: the cuts of every text. The cuts at the size of stage 03 are compared
    with chunk_document() for every text, and at the other sizes for every twentieth text."""
    out = {size: [] for size in sizes}
    tokens = []
    for i, text in enumerate(texts):
        enc = tokenizer(text, truncation=False, add_special_tokens=False, return_offsets_mapping=True)
        offsets = enc["offset_mapping"]
        tokens.append(len(offsets))
        for size in sizes:
            c = cuts(offsets, size)
            if size == S3.config.EMBED_CHUNK_TOKENS or i % 20 == 0:
                ref = S3.chunk_document(text, tokenizer, size)
                assert [(text[a:b], k) for a, b, k in c] == ref, f"text {i}: the cuts differ from those of stage 03"
            out[size].append(c)
    return out, tokens


def embed_pieces(texts, cut, S3, model, tokenizer, device, size, batch_size):
    """Vectors for the pieces of every text that is two pieces or longer, in the order of the
    texts. Returns (vectors, owner, tokens, first, last)."""
    import numpy as np
    pieces, owner, ntok, first, last = [], [], [], [], []
    for i, (text, c) in enumerate(zip(texts, cut)):
        if len(c) < 2:
            continue
        for a, b, k in c:
            pieces.append(S3.format_with_instruction(text[a:b]))
            owner.append(i)
            ntok.append(k)
            first.append(a)
            last.append(b)
    instr_len = len(tokenizer(S3.format_with_instruction(""))["input_ids"])
    max_length = int(size * 1.25) + instr_len + 16          # as stage 03: no piece is cut short
    vec = S3.embed_texts(pieces, model, tokenizer, device, batch_size, max_length)
    return (vec, np.asarray(owner, dtype=np.int32), np.asarray(ntok, dtype=np.int32),
            np.asarray(first, dtype=np.int32), np.asarray(last, dtype=np.int32))


def pooled(vec, owner, ntok, n_parts):
    """The weighted mean of the vectors of each part, at length one (as stage 03 pools its
    windows). Rows of parts without a vector are zero."""
    import numpy as np
    arr = np.zeros((n_parts, vec.shape[1]), dtype=np.float64)
    np.add.at(arr, owner, vec.astype(np.float64) * np.maximum(ntok, 1)[:, None])
    norm = np.linalg.norm(arr, axis=1, keepdims=True)
    return (arr / np.clip(norm, 1e-12, None)).astype(np.float32)


def main() -> None:
    ap = argparse.ArgumentParser(description="Vectors for pieces of every part (see the top of the file).")
    ap.add_argument("--input", type=Path, default=None)
    ap.add_argument("--order", type=Path, default=P.ORDER_FILE)
    ap.add_argument("--output", type=Path, default=None)
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    if str(CODE) not in sys.path:
        sys.path.insert(0, str(CODE))
    import config
    import numpy as np

    src = args.input or find_documents(config.DATA_DIR)
    out = args.output or (config.DATA_DIR / OUT_NAME)
    print(f"documents: {src}")
    ids, texts, moved = ordered_texts(src, args.order)
    order_sha = hashlib.sha256(Path(args.order).read_bytes()).hexdigest()[:16]
    moved_a = np.asarray(moved)
    print(f"{len(ids):,} parts; words moved into the order of the play in {int(moved_a.sum()):,}; "
          f"every ordered text agrees with {Path(args.order).name} ({round(time.time() - t0)} s)")
    if args.check_only:
        return

    if config.EMBED_CHUNK_TOKENS != WINDOW:
        raise SystemExit(f"config.EMBED_CHUNK_TOKENS is {config.EMBED_CHUNK_TOKENS}; the site's vectors were made "
                         f"with windows of {WINDOW:,} tokens.")
    S3 = load_stage("03_embed.py")
    import torch
    import transformers
    from transformers import AutoTokenizer

    if torch.cuda.is_available():
        device, dtype = "cuda", torch.bfloat16
    elif torch.backends.mps.is_available():
        device, dtype = "mps", torch.float16
    else:
        device, dtype = "cpu", torch.float32
    print(f"device: {device}  dtype: {dtype}")
    if device != "cuda":
        print("Note: the site's vectors were made on a graphics card with dtype bfloat16. "
              "On another device the check against the stored vectors may fail.")
    tokenizer = AutoTokenizer.from_pretrained(config.EMBED_MODEL, trust_remote_code=True)

    cut, tokens = cut_all(texts, tokenizer, S3, (WINDOW, PIECE))
    n_w = sum(len(c) for c in cut[WINDOW] if len(c) > 1)
    n_p = sum(len(c) for c in cut[PIECE] if len(c) > 1)
    print(f"to embed: {n_w:,} windows of {WINDOW:,} tokens and {n_p:,} pieces of {PIECE} tokens "
          f"({round(time.time() - t0)} s)")

    batch_w = config.EMBED_CHUNK_BATCH_SIZE
    if device == "mps" and batch_w > 8:
        batch_w = 8
    batch_p = batch_w * (WINDOW // PIECE)                   # the same number of tokens in a batch
    model = S3.load_model(device, dtype)

    t1 = time.time()
    w_vec, w_owner, w_tok, w_first, w_last = embed_pieces(texts, cut[WINDOW], S3, model, tokenizer, device,
                                                          WINDOW, batch_w)
    t2 = time.time()

    # ---- the check (step 4), made before the longer half of the run
    check = dict(parts=0, share=None, mean=None, lowest=None, passed=None)
    stored = config.DATA_DIR / "embeddings.npy"
    E = None
    if stored.exists():
        E = np.load(stored).astype(np.float32)
        if E.shape[0] != len(ids):
            print(f"embeddings.npy has {E.shape[0]} rows; the check is left to the case-study scripts.")
            E = None
    if E is not None:
        E /= np.clip(np.linalg.norm(E, axis=1, keepdims=True), 1e-12, None)
        has = np.zeros(len(ids), dtype=bool)
        has[w_owner] = True
        pw = pooled(w_vec, w_owner, w_tok, len(ids))
        c = (E * pw).sum(1)
        same = has & ~moved_a
        if same.any():
            share = float((c[same] >= 0.99).mean())
            check = dict(parts=int(same.sum()), share=share, mean=float(c[same].mean()),
                         lowest=float(c[same].min()), passed=bool(share >= 0.95))
            print(f"check against the stored vectors: {int(same.sum()):,} parts are already in the order of the "
                  f"play and two windows or longer; cosine at least 0.99 for {100 * share:.1f}% of them "
                  f"(mean {c[same].mean():.5f}, lowest {c[same].min():.5f}). The rule asks for at least 95%: "
                  + ("passed." if share >= 0.95 else "NOT passed; the case studies will not use this file as it stands."))
        other = has & moved_a
        if other.any():
            check.update(moved_parts=int(other.sum()), moved_mean=float(c[other].mean()),
                         moved_lowest=float(c[other].min()))
            print(f"for the {int(other.sum()):,} longer parts whose words were moved, the cosine between the mean of "
                  f"the new windows and the stored vector is {c[other].mean():.4f} on average (lowest {c[other].min():.4f})")

    t3 = time.time()
    p_vec, p_owner, p_tok, p_first, p_last = embed_pieces(texts, cut[PIECE], S3, model, tokenizer, device,
                                                          PIECE, batch_p)
    t4 = time.time()
    if E is not None:
        hasp = np.zeros(len(ids), dtype=bool)
        hasp[p_owner] = True
        pp = pooled(p_vec, p_owner, p_tok, len(ids))
        cp = (E * pp).sum(1)[hasp]
        check.update(piece_parts=int(hasp.sum()), piece_mean=float(cp.mean()), piece_lowest=float(cp.min()))
        print(f"for the {int(hasp.sum()):,} parts of two pieces or more, the cosine between the mean of the pieces and "
              f"the stored vector is {cp.mean():.4f} on average (lowest {cp.min():.4f})")

    settings = dict(
        model=config.EMBED_MODEL, instruction=config.EMBED_INSTRUCTION, window_tokens=WINDOW, piece_tokens=PIECE,
        batch_windows=batch_w, batch_pieces=batch_p, device=device, dtype=str(dtype),
        torch=torch.__version__, transformers=transformers.__version__, n_parts=len(ids),
        n_windows=int(len(w_owner)), n_pieces=int(len(p_owner)), parts_moved=int(moved_a.sum()),
        seconds_windows=round(t2 - t1), seconds_pieces=round(t4 - t3), order_file_sha256=order_sha,
        texts_digest=P.checksum("\n".join(P.checksum(t) for t in texts)), check=check,
        made=time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), stored_as="float16")
    np.savez_compressed(
        out, ids=np.array(ids), tokens=np.asarray(tokens, dtype=np.int32),
        w_vec=w_vec.astype(np.float16), w_owner=w_owner, w_tokens=w_tok, w_first=w_first, w_last=w_last,
        p_vec=p_vec.astype(np.float16), p_owner=p_owner, p_tokens=p_tok, p_first=p_first, p_last=p_last,
        settings=np.array(json.dumps(settings)))
    print(f"written {out}")
    print(f"windows: {len(w_owner):,} in {round(t2 - t1)} s; pieces: {len(p_owner):,} in {round(t4 - t3)} s")


if __name__ == "__main__":
    main()
