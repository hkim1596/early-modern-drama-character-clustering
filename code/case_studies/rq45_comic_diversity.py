"""RQ45. Fixed rules for the humour and Character-book dates.

Per comedy with at least four clustered parts, calculate expected distinct
clusters in a sample of four cast members without replacement. For 1597, 1608
and 1614 compare five first-performance years before the cut with five
starting at the cut, giving each play equal weight. Report intervals from
2,000 bootstrap draws of whole plays within each side, seed 45. Repeat
without Jonson and apply a three-cut Bonferroni interval before interpreting
any rise as promising. Repeat excluding prefix-affected roles, all affected
texts, and non-English texts. Read the printed Every Man Out character
sketches against the named roles' clusters and closest cross-play neighbours
as illustrations, distinct from the date test. A date cannot show influence;
sensitivity to cuts or sparse casts caps the rating at promising.
"""

from math import comb
from bs4 import BeautifulSoup
import numpy as np
import pandas as pd

import common as C
import comedy_and_stage as S


def casts(frame):
    records = []
    for tcp, cast in frame.groupby("TCP", sort=True):
        n = len(cast)
        if n < 4:
            continue
        expected = sum(1 - comb(n - int(k), 4) / comb(n, 4) for k in cast.cluster.value_counts())
        assert 1 <= expected <= 4.000001
        records.append((tcp, cast.title.iloc[0], cast.date.iloc[0], n, expected, cast.jonson.iloc[0]))
    return pd.DataFrame(records, columns=["TCP","title","year","eligible_parts","expected_clusters","Jonson"])


def contrast(frame, cut):
    a, b = [frame.loc[frame.year.between(lo,lo+4), "expected_clusters"].to_numpy() for lo in (cut-5, cut)]
    if not len(a) or not len(b):
        return len(a), len(b), np.nan, np.nan, np.nan
    rng = np.random.default_rng(45)
    delta = rng.choice(b, (2000,len(b))).mean(axis=1) - rng.choice(a, (2000,len(a))).mean(axis=1)
    lo, hi = np.quantile(delta,[.025/3,1-.025/3])
    return len(a), len(b), float(b.mean()-a.mean()), lo, hi


def sketches(t, sp, names):
    tcp = "A04648"
    soup = BeautifulSoup((C.config.DATA_DIR / "tcp_drama_single_plays" / (tcp+".xml")).read_bytes(), "xml")
    elsewhere = t[t.clustered & t.TCP.ne(tcp)]
    rows = []
    for sketch in soup.find_all("div",type="character_description"):
        label = sketch.find("head").get_text(" ",strip=True).rstrip(".")
        title = label.replace("ASPER his Character", "ASPER").replace("FASTIDIUS BRISKE","BRISK")
        for role in title.split(" AND "):
            cid = tcp+"::"+role
            match = t[t.character_id.eq(cid) & t.clustered]
            excerpt = " ".join(sketch.find("p").get_text(" ",strip=True).split()[:9])
            if match.empty:
                rows.append([C.esc(role.title()), C.esc(excerpt)+" …", "No clustered part", "—"])
                continue
            row = match.iloc[0]
            similarities = sp["adj"][elsewhere.index] @ sp["adj"][row.name]
            neighbour = elsewhere.iloc[np.argmax(similarities)].character_id
            rows.append([C.who(t,cid,year=False), C.esc(excerpt)+" …",
                         C.clink(names,row.cluster), C.who(t,neighbour,year=False)])
    assert len(rows)==16
    return C.table(["Person","Opening of printed sketch","Speech cluster","Nearest other-play part"],rows)


def main():
    t, sp, names = C.load()
    frame = t[t.clustered & t.genre.map(C.genre_class).eq("Comedy")].copy()
    frame["date"] = C._year(frame.date_first_performance)
    frame = frame[frame.date.between(1400,1700)]
    frame["jonson"] = frame.author.map(lambda a: "Jonson, Ben" in C.author_names(a))
    assert frame.jonson.any()
    cuts = [1597,1608,1614]
    results, records = {}, []
    for label, sample in S.samples(frame).items():
        plays = casts(sample)
        for author_rule, data in [("All authors",plays), ("Without Jonson",plays[~plays.Jonson])]:
            key = (label,author_rule)
            results[key] = [contrast(data,cut) for cut in cuts]
            records.append(data.assign(sample=label, authors=author_rule))
    csv = "rq45_comedy_casts.csv"
    pd.concat(records,ignore_index=True).to_csv(C.OUT_DIR / csv,index=False,float_format="%.6f")
    main_set = results["All parts","All authors"]
    stable = [i for i in range(3) if all(r[i][3]>0 for r in results.values())]
    verdict = "promising" if stable else "weak"
    finding = ("A rise survives all checks at "+", ".join(str(cuts[i]) for i in stable)+"."
               if stable else "None of the three publication dates marks a rise in cast diversity that survives the three-date and corpus checks.")
    table = []
    for (label,author), values in results.items():
        for cut, (na,nb,e,lo,hi) in zip(cuts,values):
            table.append([label,author,str(cut),f"{na} / {nb}",S.fnum(e),f"{S.fnum(lo)} to {S.fnum(hi)}"])
    fig = C.interval_svg([str(x) for x in cuts],[x[2] for x in main_set],[x[3] for x in main_set],
                         [x[4] for x in main_set], ref=0,xlab="Change in expected clusters per four parts",left=70)
    tex = S.speech_texts()["A04648::SOGLIARDO"]
    wish = "I have land and money, my friends left me well, and I will be a gen tleman whatsoever it cost me."
    assert wish in tex
    body = f"""<h2>Three dates and a test of casts</h2><p>Harry Newman, “Character™,” pp. 146, 148 and 152,
places Chapman’s humour comedy in 1597, records the success of the 1614 Overbury volume, and
quotes the title page of <i>Every Man Out</i>, “the seuerall Character of euery Person”.
Samuel Fallon, “Formal Men,” pp. 26–27, identifies Joseph Hall’s 1608 collection.
A printed fashion could make types easier to name without increasing the variety of speaking
parts in a single comedy.</p><p>For each cut we compare the five preceding first-performance years
with the five starting at the cut. We hold cast size constant by asking how many clusters four
parts drawn without replacement would occupy. Each eligible comedy contributes one observation.
A performance year is required. The intervals resample whole plays 2,000 times within each side
and allow for three cuts (98.33% per comparison). The date windows overlap. A rise at a given date counts as evidence only if the adjusted interval lies above zero in every sample, including those without Jonson.</p>
<div class="fig">{fig}</div>
{C.table(['Corpus','Authorship','Cut','Plays before / after','After minus before','Adjusted interval'],table)}
<h2>Read a sketch beside a speaking part</h2><p>The 1600 quarto of <i>Every Man Out</i> prints the descriptions
in its front matter (EEBO-TCP A04648). The table follows every sketch in order. Clove and Orenge
share a sketch. The nearest neighbour uses the adjusted speech vectors and excludes the entire
play. The prose sketches supplied no words to that comparison.</p>
{sketches(t,sp,names)}<p>Sogliardo wants the standing of a gentleman. His spoken entrance can be
compared with the printed description above.</p>{S.quote(wish)}
<p>Follow a character to read the full speech, then open its cluster. The comparison asks whether
a prose label captures the work of speaking the role; a neighbour alone cannot establish a shared type.</p>"""
    S.write_study(45,"rq45-comic-diversity","Did the humour and Character-book fashions bring new comic types?",
                  finding,body,verdict,[("Historical comparison","Dates fixed from the criticism; windows measure association."),
                  ("Scope","Four-character richness measures diversity within plays. It cannot count newly invented dramatic types.")],
                  csv,"Download the play-by-play casts and sensitivity samples")


if __name__ == "__main__":
    main()
