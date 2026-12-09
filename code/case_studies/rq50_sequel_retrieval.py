"""RQ50. Are recurring characters recognisable across sequels?

Fixed before inspection of the new results, 9 December 2026.
Test surviving adjacent parts of Henry IV, Tamburlaine, The Honest Whore,
and Henry VI. Add Falstaff in The Merry Wives as a separate cross-genre case.
Use recurrring named identities verified in both casts; publish the mapping.
Rank the recurring character against the entire opposite clustered cast in
both directions, with midranks for ties. Report rank, target cast size, top-1
and top-quartile rates and the equally weighted series means. Raw embeddings
are a check on the site's adjusted embeddings. Repeat after excluding flagged
parts, flagged plays and the other-language plays. Give a promising rating
if top-quartile retrieval exceeds its random-cast expectation in both spaces
in at least two independent series; weak otherwise, not yet testable with
fewer than two series. The selected series cannot establish an author-wide effect.
"""

import numpy as np
import pandas as pd

import authorship_cases as M
import common as C

# A matched pair is an identity, not an office. In 2–3 Henry VI the younger
# Clifford inherits the title; the older Clifford of part 2 is not carried over.
PAIRS = [
    ("Henry IV","A11966","A11974","KING HENRY=KING;PRINCE;FALSTAFF;POINS;BARDOLPH;HOSTESS=QUICKLY;NORTHUMBERLAND;LADY PERCY;WESTMORLAND;ARCHBISHOP"),
    ("Tamburlaine","A07004.1","A07004.2","TAMBURLAINE;ZENOCRATE;THERIDAMAS;TECHELLES;USUMCASANE"),
    ("Honest Whore","A20062","A20065","BELLAFRONT;HIPPOLITO;MATHEO;CANDIDO;DUKE"),
    ("Henry VI","A11954.20","A68931","KING;MARGARET=QUEEN;GLOUCESTER;WINCHESTER=CARDINAL;YORK;SUFFOLK"),
    ("Henry VI","A68931","A11954.22","KING=HENRY;QUEEN=MARGARET;YORK;WARWICK;YOUNG CLIFFORD=CLIFFORD"),
    ("Merry Wives (separate)","A11966","A11954.3","FALSTAFF"),
    ("Merry Wives (separate)","A11974","A11954.3","FALSTAFF"),
]


def test(t, spaces):
    rows = []
    for label, subset in M.samples(t).items():
        for series, p, q, keys in PAIRS:
            for key in keys.split(";"):
                l, r = key.split("=") if "=" in key else (key,key)
                for src, left, target, right in [(p,l,q,r),(q,r,p,l)]:
                    cast = subset[subset.TCP == target]
                    here = subset[(subset.TCP == src) & (subset.normalized_name == left)]
                    there = cast[cast.normalized_name == right]
                    if label == "All eligible":
                        assert len(here) == len(there) == 1, (src,left,target,right)
                    if here.empty or there.empty or len(cast)<2:
                        continue
                    i, j = here.index.item(), there.index.item()
                    for space in ("adj","raw"):
                        score = spaces[space][cast.index] @ spaces[space][i]
                        value = score[cast.index.get_loc(j)]
                        rank = 1 + np.sum(score > value) + (np.sum(score == value) - 1)/2
                        k = len(cast)//4
                        rows.append((label,series,src,target,here.character_id.item(),
                                     there.character_id.item(),space,len(cast),rank,rank==1,
                                     rank<=k,k/len(cast),value))
    return pd.DataFrame(rows, columns=["sample","series","source_play","target_play","source_id",
            "target_id","space","cast","rank","first","quartile","expected","cosine"])


def main():
    t, spaces, _ = C.load()
    d = test(t, spaces)
    summary = d.groupby(["sample","series","space"]).agg(n=("rank","size"),median=("rank","median"),
                 first=("first","mean"),quartile=("quartile","mean"),expected=("expected","mean")).reset_index()
    rate_rows, series_count = [], []
    for label in M.samples(t):
        g = summary[(summary["sample"] == label) & ~summary.series.str.startswith("Merry")]
        pair = g.pivot(index="series",columns="space",values=["quartile","expected"])
        successes = int(((pair["quartile"] > pair["expected"]).all(axis=1)).sum())
        series_count.append(successes)
        rate_rows.append([label,len(pair),successes,*[
            M.fmt(100*g[g.space==s].quartile.mean(),1)+"%" for s in ("adj","raw")],
            M.fmt(100*g[g.space=="adj"].expected.mean(),1)+"%"])
    full = summary[summary["sample"]=="All eligible"]
    mainrows = full[~full.series.str.startswith("Merry")]
    n_series = mainrows.series.nunique()
    rating = "not yet testable" if n_series<2 else "promising" if series_count[0]>=2 else "weak"
    answer = (f'The recurring person reaches the top quarter of the opposite cast more often than '
              f'a random cast member in both spaces in {series_count[0]} of {n_series} named series. '
              'An exact first-place return is a stricter test.')
    table = C.table(["Series","Directional matches","Median rank","First","Top quarter","Random target"],[
        [r.series,r.n,M.fmt(r.median,1),f"{100*r.first:.0f}%",f"{100*r.quartile:.0f}%",f"{100*r.expected:.0f}%"]
        for r in full[full.space=="adj"].itertuples()], [1,2,3,4,5])
    check = C.table(["Sample","Series","Above chance in both","Adjusted","Raw","Random"],rate_rows,[1,2,3,4,5])
    fig = C.bars_svg(list(full.loc[full.space=="adj","series"]), list(100*full.loc[full.space=="adj","quartile"]),
                     fmt="{:.0f}%",left=180)
    fal = d[(d["sample"]=="All eligible") & (d.space=="adj") & (d.source_id=="A11966::FALSTAFF")]
    strings = [f'{C.who(t,r.target_id)} ranked {r.rank:g} of {r.cast}' for r in fal.itertuples()]
    csv = M.write_data(__file__,d)
    body = ('<h2>Falstaff on three stages</h2><p>Elizabeth Montagu writes that the persons in '
            '<i>2 Henry IV</i> “are like to what they were in the first part of Henry IV” '
            '(<i>An Essay on the Writings and Genius of Shakespear</i>, 1772 ed., p. 112). '
            'Allison Deutermann traces the figure under two names across “at least seven distinct '
            'productions” by 1600 (“The Persons of the Play,” p. 394). Their claim about recognition '
            'need not depend on vocabulary alone.</p><p>The companion who addresses Prince Hal in '
            'the first play speaks about a young man’s fitness for service in the second.</p>'
            + M.excerpt(t,"A11966::FALSTAFF","Now Hall",21)
            + M.excerpt(t,"A11974::FALSTAFF","What? a young",24) + C.QUOTE_NOTE
            + '<p>Starting with the first Falstaff, ' + '; '.join(strings) + '.</p>'
            + '<h2>Search the whole cast of the second play</h2><p>Take each named identity in the '
            'published mapping, search every clustered part of its counterpart play by cosine similarity, '
            'then reverse direction. First place answers the question literally. Top quarter means ranks '
            '1 through the integer part of cast size divided by four. The chance share uses that same '
            'cutoff in that cast. Silent and shorter parts cannot be retrieved. The Falstaff cross-genre '
            'comparison is separate from the series totals.</p>' + table
            + f'<div class="fig">{fig}</div><p>Top-quarter retrieval in the site space, by series. '
            'Both directions are included. Named roles and the same plays recur, so these ranks are '
            'descriptive and the directions cannot be counted as independent trials.</p>'
            + '<h2>How much does the choice of space matter?</h2>' + check
            + '<p>The last three columns give each series equal weight. Henry VI has two adjacent '
            'installment pairs; a Henry VI aggregation still counts as one series. The mapping uses '
            'curated identities, including the Prince and King, and leaves doubtful family titles out. '
            'Four selected series provide too few independent author comparisons to rank Shakespeare '
            'against other dramatists.</p>')
    M.publish(__file__,"RQ50","Can a sequel character be retrieved from the other cast?",answer,body,
              ["The test searches the entire eligible target cast.","Ranks are available in both directions and both spaces.",
               "A small selected set of series cannot establish an author-wide difference."],
              rating,"The series are separate opportunities to recover a returning character.",csv,
              "Open each Falstaff above and follow the cast link on the character page. Use the CSV "
              "to see how each Falstaff ranks against every eligible part of its counterpart play.")


if __name__ == "__main__":
    main()
