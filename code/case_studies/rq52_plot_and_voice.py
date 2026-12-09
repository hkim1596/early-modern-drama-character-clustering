"""RQ52. Do the most distinctive voices matter least to a plot summary?

Fixed before inspection of the new results, 9 December 2026.
Count whole-word mentions in each available Wiggins plot summary for clustered
parts with an unambiguous proper-name token. Drop titles, generic roles and
tokens shared by members of a cast. Retain measured zero counts. Relate
distinctiveness (negative centroid similarity) to mentions by within-play
Spearman correlation, recording the same relationship with words spoken and
the partial rank correlation controlling for word count. Each play needs five
eligible names and variation. Give plays equal weight; bootstrap plays 2,000
times. Inspect King John / Constance as a source-nominated example. Report
coverage, OCR/name limitations and runs without flagged parts, flagged plays
and other-language texts. Promising if the adjusted mean is negative with a
95% interval excluding zero across exclusions; weak otherwise, not yet
testable if fewer than ten plays qualify. Mentions measure catalogue coverage.
"""

from collections import Counter
from html import escape
import re

import numpy as np
import pandas as pd
from scipy.stats import rankdata

import authorship_cases as M
import check_records as records
import common as C
import pieces

# The existing check_records list starts with stage occupations and ranks.
# Exclude common designations also found on their own in catalogue role lists.
GENERIC = records.GENERIC | set("""doctor officer nurse gentleman gentlewoman husband wife mother
father boy girl fool ghost porter herald judge poet soldier spirit clown chorus provost
senator citizen captain messenger page justice keeper servant brother sister king queen
prince princess cardinal bishop friar nun scholar vice death love time fortune truth
beauty wit wisdom knowledge death priest constable master mistress man woman child
daughter son countess empress guard watch ambassador general earl duke duchess""".split())


def name_data(t):
    C.add_roles(t)
    rows = []
    for tcp,g in t.groupby("TCP",sort=True):
        plot = g["plot"].iloc[0]
        if not isinstance(plot,str) or not plot.strip():
            continue
        tokens = [set(records.WORD.findall(str(n).lower())) for n in g.normalized_name]
        freq = Counter(w for ns in tokens for w in ns)
        for (_,r), words in zip(g.iterrows(),tokens):
            if not r.clustered or r.role_match != "exact":
                continue
            # Require a single distinctive token in both a corpus name and the
            # catalogue role heading, unshared even by the smaller parts.
            heading = set(C._CAPS.findall(r.role_line))
            options = sorted(w for w in words if w not in GENERIC and len(w)>=3
                             and freq[w]==1 and w.upper() in heading)
            if len(options)!=1:
                continue
            word = options[0]
            mentions = len(re.findall(r"\b"+re.escape(word)+r"\b", plot, flags=re.I))
            rows.append((r.character_id,tcp,r.title,word,r.n_words,r.centroid_sim,mentions))
    return pd.DataFrame(rows,columns=["character_id","TCP","title","token","words","typicality","mentions"])


def play_stats(data):
    rows = []
    for tcp,g in data.groupby("TCP",sort=True):
        if len(g)<5 or min(g.mentions.nunique(),g.words.nunique(),g.typicality.nunique())<2:
            continue
        ranks = np.column_stack([rankdata(v) for v in (g.mentions,g.words,-g.typicality)])
        corr = np.corrcoef(ranks.T)
        mr, md, wd = corr[0,1],corr[0,2],corr[1,2]
        denom = np.sqrt(max(0,(1-mr**2)*(1-wd**2)))
        if denom<1e-10:
            continue
        rows.append((tcp,len(g),md,mr,(md-mr*wd)/denom))
    return pd.DataFrame(rows,columns=["TCP","names","mention_distinct","mention_words","partial"])


def main():
    t,_,_ = C.load()
    base = name_data(t)
    groups = M.samples(t)
    groups["Omit disputed records"] = t[t.clustered & ~t.TCP.isin(pieces.wrong_records())]
    stats, out, bounds_high = [], [], []
    for label,eligible in groups.items():
        g = base[base.character_id.isin(eligible.character_id)]
        p = play_stats(g)
        bounds = M.boot_mean(p.partial,seed=52)
        bounds_high.append(bounds[1])
        stats.append([label,len(p),int(p.names.sum()),M.fmt(p.mention_distinct.mean()),
                      M.fmt(p.mention_words.mean()),M.fmt(p.partial.mean()),M.interval(bounds)])
        out.append(g.merge(p,on="TCP",how="left").assign(sample=label))
    d = pd.concat(out,ignore_index=True)
    mainset = play_stats(base)
    rating = ("not yet testable" if len(mainset)<10 else
              "promising" if all(np.isfinite(x) and x<0 for x in bounds_high[:4]) else "weak")
    answer = (f'Across {len(mainset)} measurable plays, the mean within-play rank correlation '
              f'between a name’s summary mentions and its speaker’s distinctiveness is '
              f'{mainset.mention_distinct.mean():+.3f}. After adjusting for word-count rank the estimate '
              f'is {mainset.partial.mean():+.3f}.')
    check = C.table(["Sample","Plays","Names in tested plays","Mentions vs voice","Mentions vs words",
                     "Length-adjusted","95% interval"],stats,[1,2,3,4,5,6])
    cid = "A11954.15::CONSTANCE"
    king = base[base.TCP=="A11954.15"]
    target = king[king.character_id==cid]
    assert len(target)==1
    plot = t.loc[t.character_id==cid,"plot"].item()
    assert "Arthur" in plot and "J@lih" in plot
    q = C.speech(t,cid,16,contains="Oh take his mother's thanks")
    assert q
    f = king.sort_values(["mentions","character_id"],ascending=[False,True]).head(6)
    if cid not in set(f.character_id):
        f = pd.concat([f,target])
    fig = C.bars_svg([C.short(t,c) for c in f.character_id],list(f.mentions),
                     fmt="{:.0f}",left=155,marks={i for i,c in enumerate(f.character_id) if c==cid})
    csv = M.write_data(__file__,d)
    body = ('<h2>Constance in <i>King John</i></h2><p>Wiggins explains in the introduction to '
            '<i>British Drama 1533–1642: A Catalogue</i>, vol. I, p. xxvi, that some figures '
            '“make a less significant contribution to the play’s narrative than to its tone.” '
            'His own example is Constance. Her son Arthur’s claim to the throne matters throughout '
            'the play; here she asks others to uphold it.</p>'
            + M.excerpt(t,cid,"Oh take his mother's thanks",23) + C.QUOTE_NOTE
            + f'<p>The joined summary has {target.mentions.item()} exact whole-word mentions of '
            f'“Constance”; she speaks {target.words.item():,} words in the corpus. '
            'At least one other name in that same OCR summary is visibly damaged. A measured zero '
            'means no exact name match. A pronoun, title, alternate name or OCR error can hide a reference.</p>'
            + f'<div class="fig">{fig}</div><p>Exact catalogue name mentions in <i>King John</i>. '
            'The plot summary and the role list are separate fields.</p>'
            + '<h2>Does her example generalize?</h2><p>Keep a unique name token from the corpus part '
            'and an exact Wiggins role match. Drop generic designations and tokens shared with '
            'any other stored part of the text. Count case-insensitive whole words in the joined '
            'summary. For each play with five or more eligible names and variation, correlate '
            'mention ranks with negative centroid similarity, the site’s inverse measure of typicality. '
            'The partial rank correlation removes the within-play word-count ranks from both measures. '
            'Give each play equal weight and resample whole plays 2,000 times, seed 52.</p>' + check
            + f'<p>{len(base):,} names in {base.TCP.nunique()} plays have both a countable token '
            'and a summary; plays with too few names or constant ranks drop out of correlation estimates. '
            'The last row is an additional check omitting texts with disputed catalogue records. '
            'A critic’s compressed summary and the action of a play are distinct measures of narrative weight.</p>')
    M.publish(__file__,"RQ52","Do distinctive voices receive fewer mentions in plot summaries?",
              answer,body,["Constance is a source-named example; the corpus comparison covers multiple plays.",
              "Exact name counts, matched name tokens and all inclusion checks are in the CSV.",
              "Spelling, OCR and references by title limit the interpretation of zero counts."],
              rating,"The comparison measures prominence in one catalogue’s narrative summaries.",csv,
              "Open Constance’s character page for her speech, then open the play page and compare "
              "the summary with the name counts. The CSV identifies each counted token.")


if __name__ == "__main__":
    main()
