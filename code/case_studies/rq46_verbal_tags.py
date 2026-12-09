"""RQ46. Fixed rules for exact verbal tags and repetition with a change.

In the modernized text of each clustered role, lowercase alphabetic words
and count consecutive four-word sequences within an individual speech.
Exact score: occurrences beyond the first of each sequence divided by all
four-word windows. Variation score: share of distinct four-word sequences
with a different third word attested after the same first two and before the
same fourth word. Count each sequence once. Relate scores to centroid
similarity using effects within play, controlling log length and the other
score. Bootstrap whole plays for 95% intervals (1,000 draws, seed 46).
Compare comic and other plays and show cluster means with sample sizes.
Check Nym and Touchstone (literal phrases are illustrative). Repeat excluding
prefix-affected roles, affected texts and non-English texts. Promising only
if an exact effect keeps its direction away from zero across the main and
strict checks. These repeated sequences include ordinary syntax.
"""

from collections import Counter
import re

import numpy as np
import pandas as pd

import common as C
import comedy_and_stage as S

WORDS = re.compile(r"[A-Za-z]+")


def features(t):
    records = []
    for r, turns in S.modern_speeches(t):
        counts = Counter()
        for turn in turns:
            tokens = WORDS.findall(turn.lower())
            counts.update(zip(tokens,tokens[1:],tokens[2:],tokens[3:]))
        variants = Counter((a,b,d) for a,b,c,d in counts)
        n = sum(counts.values())
        common_tag, frequency = counts.most_common(1)[0] if counts else ((),0)
        exact = 100 * (n-len(counts)) / n if n else np.nan
        varying = 100 * sum(variants[a,b,d] > 1 for a,b,c,d in counts)/len(counts) if counts else np.nan
        records.append((r.character_id,n,exact,varying," ".join(common_tag),frequency))
    return pd.DataFrame(records,columns=["character_id","windows","exact","variation","top_phrase","repetitions"])


def effects(x):
    columns = ["exact","variation","log_words","centroid_sim"]
    centred = x[columns] - x.groupby("TCP")[columns].transform("mean")
    groups = [g.to_numpy() for _,g in centred.groupby(x.TCP,sort=True)]
    xx = np.stack([g[:,:3].T @ g[:,:3] for g in groups])
    xy = np.stack([g[:,:3].T @ g[:,3] for g in groups])
    beta = np.linalg.solve(xx.sum(axis=0),xy.sum(axis=0))
    rng = np.random.default_rng(46)
    weights = rng.multinomial(len(groups),np.full(len(groups),1/len(groups)),size=1000)
    bx = (weights @ xx.reshape(len(groups),9)).reshape(-1,3,3)
    by = (weights @ xy).reshape(-1,3,1)
    draws = np.linalg.solve(bx,by)[:,:,0]
    return beta,np.quantile(draws,[.025,.975],axis=0)


def main():
    t, _, names = C.load()
    T = t[t.clustered].copy()
    T = T.merge(features(T),on="character_id",validate="1:1").dropna(subset=["exact","variation"])
    assert T.exact.between(0,100).all() and T.variation.between(0,100).all()
    T["log_words"] = np.log(T.n_words)
    T["genre_class"] = T.genre.map(C.genre_class)
    rows, full = [], []
    for label, sample in S.samples(T).items():
        for genre,data in [("All plays",sample),("Comedy",sample[sample.genre_class.eq("Comedy")]),
                           ("Other known genres",sample[sample.genre_class.notna() & sample.genre_class.ne("Comedy")])]:
            beta, ci = effects(data)
            if genre=="All plays":
                full.append((beta,ci))
            rows.append([label,genre,f"{len(data):,}",f"{beta[0]:.4f} ({ci[0,0]:.4f}, {ci[1,0]:.4f})",
                         f"{beta[1]:.4f} ({ci[0,1]:.4f}, {ci[1,1]:.4f})"])
    exact_stable = (all(ci[0,0]>0 for _,ci in full) or all(ci[1,0]<0 for _,ci in full))
    verdict = "promising" if exact_stable else "weak"
    direction = "higher" if full[0][0][0]>0 else "lower"
    finding = (f"Within a play, one percentage point more exact repetition corresponds to "
               f"{abs(full[0][0][0]):.4f} {direction} centroid similarity after allowing for length "
               "and repetition with a changed word. Both full-sample coefficient intervals include zero."
               if all(ci[0,i] <= 0 <= ci[1,i] for i in (0,1) for _,ci in full[:1])
               else f"The exact-repetition coefficient is {full[0][0][0]:.4f} per percentage point.")
    cluster = T.groupby("cluster").agg(parts=("character_id","size"),exact=("exact","mean"),variation=("variation","mean"))
    cluster_rows = [[C.clink(names,k),str(int(r.parts)),f"{r.exact:.2f}",f"{r.variation:.2f}"] for k,r in cluster.iterrows()]
    texts = S.speech_texts()
    portraits = []
    for cid,pattern,role in [("A11975::NIM",r"humou?r","Nym, the soldier in Henry V"),
                             ("A18407::TOUCHSTONE",r"work\s+(?:upon|on)\s+that","Touchstone, the goldsmith in Eastward Ho")]:
        row = T[T.character_id.eq(cid)].iloc[0]
        text = texts[cid]
        match = re.search(pattern,text, re.I)
        assert match
        phrase = ("And theres the humour of it." if cid.endswith("::NIM") else
                  "Work upon that now. Prentices recreations are seldom with their masters profit.")
        assert phrase in text
        portraits.append(f"<p><b>{role}.</b> {C.who(t,cid)} has {row.exact:.2f}% exact repetition and "
                         f"{row.variation:.2f}% variation. Its most frequent four words, “{C.esc(row.top_phrase)}”, "
                         f"occur {row.repetitions} times. The literary tag need not be the character's most frequent sequence.</p>"
                         +S.quote(phrase))
    csv = "rq46_verbal_tags.csv"
    T[["character_id","TCP","cluster","genre_class","n_words","centroid_sim","windows","exact","variation",
       "top_phrase","repetitions"]].sort_values("character_id").to_csv(C.OUT_DIR/csv,index=False,float_format="%.6f")
    beta, ci = full[0]
    fig=C.interval_svg(["Exact repetition","Changed third word"],beta[:2],ci[0,:2],ci[1,:2],ref=0,
                       xlab="Change in similarity per percentage point",fmt="{:.4f}",left=170)
    body = f"""<h2>A comic tag and an ordinary repeated phrase</h2>
<p>Madeleine Doran, <i>Endeavors of Art</i>, p. 257, calls attention to “tricks of speech and manner”;
p. 231 discusses Nym’s humour catchphrase. Katherine Schaap Williams, “Character as Meme,” pp. 54, 57,
reads the goldsmith Touchstone’s “work upon that now” in <i>Eastward Ho</i> through its repeated use
on stage. Her example comes from the city comedy by Chapman, Jonson and Marston.</p>
<h2>What the counts measure</h2><p>Within each individual speech we count four consecutive alphabetic
words. The exact score counts all occurrences beyond the first for a part, as a percentage of its
windows. The variation score is the percentage of distinct four-word sequences that also occur
with a different third word. A sequence shared across two characters does not count as self-repetition.
The model compares parts of the same play, holding log length and the other score fixed. Each interval
resamples whole plays 1,000 times. Syntax, formulaic replies and the transcription can affect both scores.</p>
<div class="fig">{fig}</div>{C.table(['Corpus','Genre','Parts','Exact score (95% interval)','Variation score (95% interval)'],rows)}
<h2>Follow two named speakers</h2>{''.join(portraits)}<p>Quotations come from the modernized corpus speech.
The comedy comparison pools all catalogued comedies; the named <i>Eastward Ho</i> example illustrates
city comedy without implying that every comic play belongs to it.</p>
<h2>Where do the two signals occur?</h2><p>The table gives unadjusted means for all recorded clusters.
The linked cluster inventories allow a reader to compare the individual roles.</p>
{C.table(['Cluster','Parts','Exact (%)','Variation (%)'],cluster_rows)}"""
    S.write_study(46,"rq46-verbal-tags","Do verbal tags mark the most typical characters?",finding,body,verdict,
                  [("Corpus test","Every clustered part with a four-word window; length and play controlled."),
                   ("Meaning","A repeated sequence is measurable. Whether a performer makes it a signature requires reading its contexts.")],
                  csv,"Download both scores and the most frequent sequence for every part")


if __name__ == "__main__":
    main()
