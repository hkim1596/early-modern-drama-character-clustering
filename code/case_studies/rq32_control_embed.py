"""Control run for case study RQ32: every part is embedded twice, once from the
text with the names masked (the text the site's vectors were made from) and
once from the same text with the names left in.

This script needs the embedding model, so it is run on the machine that made
the site's embeddings (stage 03). There, from the folder code/:

    python case_studies/rq32_control_embed.py

If the data are not in the folder data/ beside code/, name the project folder
as for stage 03:

    CHAR_CLUSTERING_BASE=<project folder on that machine> \\
        python case_studies/rq32_control_embed.py

Stage 03 embedded the 9,638 parts once in 5 minutes 15 seconds (July 2026).
This run embeds them twice, so it should take about 11 minutes after the model
is loaded.

It reads    character_documents.csv (or .csv.gz) in the data folder;
            docs/case-studies/rq32_control_texts.csv, the checksums of the two
            texts of every part, written by rq32_canon_leakage.py;
            embeddings.npy in the data folder, if it is there, only to print
            the check at the end.
It writes   rq32_control_embeddings.npz in the data folder (about 55 MB).
It changes  no other file.

Afterwards, put rq32_control_embeddings.npz in the data folder of the
repository and run code/case_studies/rq32_canon_leakage.py. That script finds
the file, runs its test 4 and rebuilds the page of the case study.

What the script does
  1. It builds the two versions of every part.
       masked   the column speech_text_embedding as it stands (version i).
       named    the column speech_text after the two steps that stage 02
                takes before it masks (its functions repair_tcp and
                strip_stage_directions), without the masking (version ii).
     The repair of abbreviation marks uses the corpus word list only, which is
     the rule of stage 02 when the package wordfreq is not installed. The text
     therefore does not depend on the machine. rq32_canon_leakage.py checks,
     word by word, that the two versions differ only where a name was masked.
  2. It compares a checksum of every text with the checksums written by the
     case-study script. If one differs it stops before the model is loaded,
     because the vectors would not belong to the texts that were counted.
  3. It embeds both versions with the functions of stage 03: the same model,
     the same instruction, the same windows of 1,024 tokens, the same
     weighted mean. Version (i) goes first, in the order of the table, as in
     stage 03.
  4. It writes the ids, both sets of vectors (as 16-bit numbers) and the
     settings of the run.

Options
  --check-only   build the texts, compare the checksums and stop (no model).
  --input        the table of documents, if it is not in the data folder.
  --texts        the checksum file, if the folder docs/ is somewhere else.
  --output       where to write the vectors.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]                  # the folder code/
TEXTS = CODE.parent / "docs" / "case-studies" / "rq32_control_texts.csv"
OUT_NAME = "rq32_control_embeddings.npz"
COLS = ["character_id", "TCP", "normalized_name", "raw_names", "speech_text", "speech_text_embedding"]


def load_stage(file: str):
    """A stage of the pipeline as a module (the file names start with a digit)."""
    if str(CODE) not in sys.path:
        sys.path.insert(0, str(CODE))                       # the stages import config
    spec = importlib.util.spec_from_file_location("stage" + file[:2], str(CODE / file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def checksum(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def digest(sums) -> str:
    """One checksum for the whole list of checksums."""
    return hashlib.sha256("\n".join(sums).encode("ascii")).hexdigest()[:16]


def find_documents(data_dir: Path) -> Path:
    for name in ("character_documents.csv", "character_documents.csv.gz"):
        if (data_dir / name).exists():
            return data_dir / name
    raise SystemExit(f"no character_documents.csv or .csv.gz in {data_dir}")


def read_documents(path):
    """The columns needed, every cell as the text that stands in the file."""
    import pandas as pd
    return pd.read_csv(path, usecols=COLS, dtype=str, keep_default_na=False)[COLS]


def build_texts(df, S2):
    """(masked, named): the two versions of every part, in the order of the table."""
    S2.known_word = lambda w, vocab: 2.0 if w.lower() in vocab else 0.0     # corpus word list only
    rows = df[["TCP", "normalized_name", "raw_names", "speech_text"]].to_dict("records")
    vocab = S2.build_corpus_vocab(rows)
    cast = S2.build_gazetteers(rows, "TCP")
    named = []
    for r in rows:
        text, _ = S2.repair_tcp(r["speech_text"], vocab)
        text, _ = S2.strip_stage_directions(text, cast.get(r["TCP"]))
        named.append(S2.WS.sub(" ", text).strip())
    return df["speech_text_embedding"].tolist(), named


def read_checksums(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [r["character_id"] for r in rows], [r["masked"] for r in rows], [r["named"] for r in rows]


def compare(ids, masked, named, path):
    """Stop if the texts built here are not the texts the case study counted."""
    want_ids, want_m, want_n = read_checksums(path)
    if list(ids) != want_ids:
        raise SystemExit(f"The table has {len(ids)} parts and the checksum file {len(want_ids)}, or their order differs. "
                         "Nothing was embedded.")
    bad_m = [i for i, tx in enumerate(masked) if checksum(tx) != want_m[i]]
    bad_n = [i for i, tx in enumerate(named) if checksum(tx) != want_n[i]]
    if bad_m or bad_n:
        show = ", ".join(ids[i] for i in (bad_m + bad_n)[:5])
        raise SystemExit(f"The texts on this machine are not the texts that the case study counted: the masked text differs "
                         f"for {len(bad_m)} parts and the text with names for {len(bad_n)} (first: {show}). "
                         "Nothing was embedded.")
    return digest(want_m + want_n)


def embed_documents(texts, S3, model, tokenizer, device):
    """One vector for each text, made as stage 03 makes them in its chunked mode
    (the lines below follow main() of 03_embed.py)."""
    import numpy as np
    config = S3.config
    chunk_tokens = config.EMBED_CHUNK_TOKENS
    chunk_texts, owners, weights = [], [], []
    for i, t in enumerate(texts):
        for sub, ntok in S3.chunk_document(t, tokenizer, chunk_tokens):
            chunk_texts.append(S3.format_with_instruction(sub))
            owners.append(i)
            weights.append(max(ntok, 1))
    owners_a = np.asarray(owners)
    weights_a = np.asarray(weights, dtype=np.float32)
    assert np.bincount(owners_a, minlength=len(texts)).min() >= 1
    instr_len = len(tokenizer(S3.format_with_instruction(""))["input_ids"])
    max_length = int(chunk_tokens * 1.25) + instr_len + 16
    batch_size = config.EMBED_CHUNK_BATCH_SIZE
    if device == "mps" and batch_size > 8:
        batch_size = 8
    chunk_emb = S3.embed_texts(chunk_texts, model, tokenizer, device, batch_size, max_length)
    arr = np.zeros((len(texts), chunk_emb.shape[1]), dtype=np.float64)
    np.add.at(arr, owners_a, chunk_emb * weights_a[:, None])
    arr /= np.bincount(owners_a, weights=weights_a, minlength=len(texts))[:, None]
    arr = (arr / np.clip(np.linalg.norm(arr, axis=1, keepdims=True), 1e-12, None)).astype(np.float32)
    return arr, len(chunk_texts)


def main() -> None:
    ap = argparse.ArgumentParser(description="Control run for case study RQ32 (see the top of the file).")
    ap.add_argument("--input", type=Path, default=None)
    ap.add_argument("--texts", type=Path, default=TEXTS)
    ap.add_argument("--output", type=Path, default=None)
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    S2 = load_stage("02_build_character_documents.py")
    import config
    import numpy as np

    src = args.input or find_documents(config.DATA_DIR)
    out = args.output or (config.DATA_DIR / OUT_NAME)
    print(f"documents: {src}")
    df = read_documents(src)
    ids = df["character_id"].tolist()
    masked, named = build_texts(df, S2)
    texts_digest = compare(ids, masked, named, args.texts)
    print(f"{len(ids):,} parts; the checksums of both versions agree with {args.texts.name} ({round(time.time() - t0)} s)")
    if args.check_only:
        return

    if config.EMBED_CHUNK_TOKENS is None:
        raise SystemExit("config.EMBED_CHUNK_TOKENS is None; the site's vectors were made with windows of 1,024 tokens.")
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
    model = S3.load_model(device, dtype)

    t1 = time.time()
    vec_m, chunks_m = embed_documents(masked, S3, model, tokenizer, device)
    t2 = time.time()
    vec_n, chunks_n = embed_documents(named, S3, model, tokenizer, device)
    t3 = time.time()

    settings = dict(
        model=config.EMBED_MODEL, instruction=config.EMBED_INSTRUCTION, chunk_tokens=config.EMBED_CHUNK_TOKENS,
        chunk_batch_size=config.EMBED_CHUNK_BATCH_SIZE, device=device, dtype=str(dtype),
        torch=torch.__version__, transformers=transformers.__version__, n_parts=len(ids),
        chunks_masked=chunks_m, chunks_named=chunks_n, seconds_masked=round(t2 - t1), seconds_named=round(t3 - t2),
        texts_digest=texts_digest, made=time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
        stored_as="float16")
    np.savez_compressed(out, ids=np.array(ids), masked=vec_m.astype(np.float16), named=vec_n.astype(np.float16),
                        settings=np.array(json.dumps(settings)))
    print(f"written {out}")
    print(f"masked: {chunks_m:,} windows in {round(t2 - t1)} s; with names: {chunks_n:,} windows in {round(t3 - t2)} s")

    between = (vec_m * vec_n).sum(1)
    print(f"cosine between the two versions of a part: mean {between.mean():.4f}, lowest {between.min():.4f}")
    stored = config.DATA_DIR / "embeddings.npy"
    if stored.exists():
        E = np.load(stored).astype(np.float32)
        if E.shape == vec_m.shape:
            E /= np.clip(np.linalg.norm(E, axis=1, keepdims=True), 1e-12, None)
            c = (E * vec_m).sum(1)
            share = float((c >= 0.99).mean())
            print(f"check against the stored vectors: cosine at least 0.99 for {100 * share:.1f}% of the parts "
                  f"(mean {c.mean():.5f}, lowest {c.min():.5f}). The rule asks for at least 95%: "
                  + ("passed." if share >= 0.95 else "NOT passed; the control is void as it stands."))
        else:
            print(f"embeddings.npy has the shape {E.shape}; the check is left to the case-study script.")


if __name__ == "__main__":
    main()
