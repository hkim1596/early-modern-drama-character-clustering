"""RQ49. Do two authors sustain the voice of the same character?

Fixed before inspection of the new results, 9 December 2026.
Use Henry VIII as a bounded test if acts and scenes and a published division
of hands can be aligned to the corpus. Remove speeches with ambiguous attribution.
Pool each part's speeches by attributed hand. Compare profiles of common function
words for same-person pairs with every other eligible part in the other hand,
in both directions. Each sample needs 150 words; repeat at 100 and 250.
Show results excluding prefix-flagged parts, flagged plays, and other-language plays.
Use no whole-part site vector to stand for a single hand. One play can yield a
promising case if at least four parts qualify and over half of same-person matches
rank in the top half in both directions at 150 and 250 words; otherwise weak.
If attribution or fewer than two comparable parts are available, not yet testable.
The register and published methodological cautions were seen before fixing these rules.
"""

from collections import Counter, defaultdict
from html import escape
import re

import numpy as np
import pandas as pd
from bs4 import BeautifulSoup

import authorship_cases as M
import common as C
import playorder as O

TCP = "A11954.24"
# The mixed 3.2 and speeches outside act/scene divisions are deliberately excluded.
SHAKESPEARE = {(1, 1), (1, 2), (2, 3), (2, 4), (5, 1)}
WORDS = """a an and are as at be been but by can did do does for from had has have
he her him his how i if in is it me mine my no nor not of on or our she should
so than that the their them then there these they this those to us was we were
what when which who will with would you your""".split()


def samples_by_hand(parts):
    aliases = defaultdict(set)
    for row in parts.itertuples():
        for spelling in str(row.raw_names).split(" | "):
            aliases[spelling].add(row.character_id)
    # playorder.speeches_of inherits missing prefixes. Read only explicit speakers
    # in the same XML's ordered scenes for this scene-attribution comparison.
    doc = BeautifulSoup((O.XML_DIR / f"{TCP}.xml").read_text(), "html.parser")
    acts = doc.find_all("div", type="act")
    result = defaultdict(list)
    # Check the full speech-order record against this file-specific scene alignment.
    ordered = O.speeches_of(TCP)
    assert {s["scene"] for s in ordered if s["scene"] is not None} == set(
        range(1, 1 + sum(len(act.find_all("div",type="scene")) for act in acts)))
    for a, act in enumerate(acts, 1):
        scenes = act.find_all("div", type="scene")
        for s, scene in enumerate(scenes, 1):
            if (a, s) == (3, 2):
                continue
            hand = "Shakespeare" if (a, s) in SHAKESPEARE else "Fletcher"
            for sp in scene.find_all("sp"):
                speaker = sp.find("speaker")
                if speaker is None:
                    continue
                ids = aliases[O.collapse_ws(speaker.get_text(" "))]
                if len(ids) != 1:
                    continue
                text = O.collapse_ws(" ".join(el.get_text(" ") for el in sp.find_all(["l", "p"])))
                if text:
                    result[(next(iter(ids)), hand)].append((f"{a}.{s}", text))
    assert len(acts) == 5 and len(acts[2].find_all("div", type="scene")) == 2
    return result


def main():
    t, _, _ = C.load()
    parts = t[t.TCP == TCP]
    records = samples_by_hand(parts)
    functions = {}
    for key, speeches in records.items():
        words = re.findall(r"[a-z]+", " ".join(text for _, text in speeches).lower()
                           .replace("ſ", "s").replace("vpon", "upon").replace("haue", "have")
                           .replace("vs", "us").replace("vnto", "unto"))
        freq = Counter(words)
        v = np.array([freq[w] for w in WORDS], float)
        if len(words) and np.linalg.norm(v):
            functions[key] = (len(words), v / np.linalg.norm(v))
    rows, summary = [], []
    for label, subset in M.samples(t).items():
        ids = sorted(subset.loc[subset.TCP == TCP, "character_id"])
        for cutoff in [100, 150, 250]:
            eligible = [cid for cid in ids if all(functions.get((cid,h), (0,))[0] >= cutoff
                        for h in ("Shakespeare", "Fletcher"))]
            hits = []
            for source, target in [("Shakespeare","Fletcher"), ("Fletcher","Shakespeare")]:
                for cid in eligible:
                    scores = np.array([functions[(cid,source)][1] @ functions[(other,target)][1]
                                       for other in eligible])
                    own = scores[eligible.index(cid)]
                    rank = 1 + (scores > own + 1e-12).sum() + ((abs(scores-own) <= 1e-12).sum()-1)/2
                    hits.append(rank <= len(eligible)/2)
                    rows.append((label,cutoff,cid,source,target,functions[(cid,source)][0],
                                 functions[(cid,target)][0],len(eligible),rank,own,
                                 "; ".join(sorted(set(s for s,_ in records[(cid,source)])))))
            summary.append((label,cutoff,len(eligible),np.mean(hits) if hits else np.nan))
    details = pd.DataFrame(rows, columns=["sample","min_words","character_id","source","target",
                              "source_words","target_words","eligible_cast","rank","cosine","source_scenes"])
    stats = pd.DataFrame(summary, columns=["sample","minimum","parts","hit"])
    full = stats[stats["sample"] == "All eligible"].set_index("minimum")
    primary = details[(details["sample"]=="All eligible") & (details.min_words == 150)]
    both = primary.assign(top=lambda d:d["rank"] <= d.eligible_cast/2).groupby("source").top.mean()
    repeat = details[(details["sample"]=="All eligible") & (details.min_words == 250)]
    both250 = repeat.assign(top=lambda d:d["rank"] <= d.eligible_cast/2).groupby("source").top.mean()
    rating = ("not yet testable" if full.loc[150,"parts"]<2 else
              "promising" if full.loc[150,"parts"]>=4 and len(both250)==2 and min(both.min(),both250.min())>.5 else "weak")
    answer = (f'In <i>Henry VIII</i>, {int(full.loc[150,"parts"])} parts have at least 150 words in each hand. '
              f'The same person ranks in the top half in {M.fmt(100*full.loc[150,"hit"],1)}% of directional matches.')
    checks = C.table(["Sample","Min. words per hand","Parts","Top half"], [
        [s, k, n, M.fmt(rate*100,1)+"%" if np.isfinite(rate) else "—"] for s,k,n,rate in summary], [1,2,3])
    ranktable = C.table(["Part","From Shakespeare","From Fletcher"], [
        [C.who(t,cid), *[f'{g.loc[g.source==h,"rank"].item():g} of {int(g.eligible_cast.iloc[0])}' for h in ("Shakespeare","Fletcher")]]
        for cid,g in primary.groupby("character_id")], [1,2])
    fig = C.bars_svg([f"{k} words per hand" for k in full.index], list(full["hit"].fillna(0)*100),
                     fmt="{:.0f}%", ref=50, ref_label="half")
    k = TCP+"::KATHERINE"
    excerpts = []
    for hand in ("Shakespeare", "Fletcher"):
        scene, text = next((s,v) for s,v in records[(k,hand)] if len(v.split()) >= 18)
        excerpts.append(f"<blockquote>{escape(' '.join(text.split()[:22]))}…<cite>{C.who(t,k)}, {scene}, {hand}</cite></blockquote>")
    assert not stats.loc[stats["sample"] == "Omit flagged plays", "parts"].any()
    csv = M.write_data(__file__, details)
    body = ('<h2>One queen written by two hands</h2><p>The <i>New Oxford Shakespeare</i>, '
            'Modern Critical Edition, p. 3182, reports that “Fletcher wrote more than half the play” and locates Shakespeare in five whole scenes '
            'and part of 3.2. The split scene is omitted. Other whole scenes are assigned to Fletcher '
            'under the customary division. <a href="https://assets.cambridge.org/9780521228763/excerpt/9780521228763_excerpt.pdf">'
            'New Cambridge Shakespeare, introduction</a>.</p>'
            f'<p>{C.who(t,k)}, queen and petitioner, must speak before powerful men in both sets of scenes. '
            'These extracts come directly from labelled speeches in the same EEBO-TCP Folio transcription, '
            'in its original spelling.</p>' + "".join(excerpts)
            + '<h2>Can the two hands be matched?</h2><p>Pool a person’s explicitly attributed speeches '
            'in each hand. Count a fixed list of common grammatical words and compare the direction '
            'of each frequency profile with every two-hand part in the opposite hand. Rank 1 is '
            'the closest. The CSV lists eligible scenes, word totals and both directions.</p>'
            + ranktable + f'<div class="fig">{fig}</div><p>Share of directional matches in the top half '
            'at each minimum length. An odd cast has fewer than half its members in the top half.</p>'
            + checks + f'<p>With a 150-word minimum, {100*both["Shakespeare"]:.1f}% of matches '
            f'from Shakespeare’s scenes fall in the top half, compared with {100*both["Fletcher"]:.1f}% '
            f'from Fletcher’s. The prespecified rule required more than half in each direction '
            'at both 150 and 250 words. Removing every play flagged by the speech-prefix audit '
            'removes this play altogether.</p>'
            + '<p>The two directions share the same speeches. These are cast descriptions, '

            'not independent trials. Changing who speaks to whom, the scene subject, spelling and '
            'metrical form can change the profiles. A whole-part embedding cannot isolate a hand.</p>')
    M.publish(__file__,"RQ49","Does a character retain a voice across two authors?",answer,body,
              ["Names and scene boundaries are explicit in the Folio transcription.",
               "The table repeats length cutoffs and exclusions.","One collaboration and a word-frequency measure."],
              rating,"The comparison concerns this cast and this division of scenes.",csv,
              "Open Katherine’s character link above, read her full speech and compare the two scene extracts "
              "with the directional ranks in the table. The character page pools both hands.")


if __name__ == "__main__":
    main()
