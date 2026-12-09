"""RQ44. Fixed rules for humour characters and comic types.

Use clustered parts only. Preselect Stephen, Matthew, Bobadill, Kitely,
Downright (Every Man In); Sogliardo, Sordido, Puntarvolo, Fastidious Brisk,
Fungoso, Macilente (Every Man Out). Plautine comparisons: both Dromios and
Antipholi (Comedy of Errors), Jaques (The Case Is Altered) and, in a corpus
Menaechmi, both Menaechmi, Messenio and Peniculus. Name variants require an
unambiguous match; report absences. Retain the earliest TCP identifier per
play/person. Show Morose and Jaques as Doran's separately specified contrast.
Compare the difference in group means after subtracting mean centroid
similarity for the whole corpus length decile. Also compare each humour part
with the nearest-length type, allowing reuse, and drop each play in turn.
Report unfiltered results and exclusions of prefix-affected parts, whole
affected texts, and the two non-English texts. Promising at most if signs
agree under length matching and each viable leave-play-out comparison;
otherwise weak. This purposive sample cannot establish a general theory.
"""

import numpy as np
import pandas as pd

import common as C
import comedy_and_stage as S

HUMOURS = {"A04647": ["STEPHANO", "MATHEO", "BOBADILLA", "THORELLO", "GIULIANO"],
           "A04648": ["SOGLIARDO", "SORDIDO", "PUNTARVOLO", "BRISK", "FUNGOSO", "MACILENTE"]}
TYPES = {"A04638": ["JAQUES"], "A11954.5": ["DROMIO OF SYRACUSE", "DROMIO OF EPHESUS",
                                                "ANTIPHOLUS OF SYRACUSE", "ANTIPHOLUS OF EPHESUS"]}
JAQUES, MOROSE = "A04638::JAQUES", "A04645::MOROSE"


def comparison(frame):
    if set(frame.group) != {"humour", "type"}:
        return np.nan, np.nan
    h, p = frame[frame.group.eq("humour")], frame[frame.group.eq("type")]
    matches = [p.loc[(np.log(p.n_words) - np.log(w)).abs().idxmin()].centroid_sim for w in h.n_words]
    return h.adjusted.mean() - p.adjusted.mean(), h.centroid_sim.mean() - np.mean(matches)


def main():
    t, _, names = C.load()
    T = t[t.clustered].copy()
    assert not T.normalized_name.str.fullmatch(r"MESSENIO|PENICULUS|MENAECHMUS(?: .*|)", case=False).any()
    ids = {f"{tcp}::{name}": group for group, groups in [("humour", HUMOURS), ("type", TYPES)]
           for tcp, parts in groups.items() for name in parts}
    T["group"] = T.character_id.map(ids)
    T["bin"] = pd.qcut(T.n_words, 10, labels=False)
    T["adjusted"] = T.centroid_sim - T.groupby("bin").centroid_sim.transform("mean")
    roster = T[T.group.notna()].sort_values("character_id")
    assert set(roster.character_id) == set(ids)
    rows, effects = [], []
    for label, frame in S.samples(roster).items():
        delta, matched = comparison(frame)
        rows.append([label, str(len(frame)), str(frame.TCP.nunique()), S.fnum(delta), S.fnum(matched)])
        effects.extend([delta, matched])
    leave = [(str(roster.loc[roster.TCP.eq(tcp), "title"].iloc[0]),
              comparison(roster[roster.TCP.ne(tcp)])[0]) for tcp in sorted(roster.TCP.unique())]
    delta, matched = comparison(roster)
    effects.extend(v for _, v in leave)
    viable = [v for v in effects if np.isfinite(v)]
    verdict = "promising" if all(np.sign(v) == np.sign(delta) for v in viable) else "weak"
    selected = T[T.character_id.isin(set(ids) | {MOROSE})].copy()
    selected["group"] = selected.group.fillna("Doran comparison")
    csv = "rq44_humour_parts.csv"
    selected[["character_id", "title", "group", "n_words", "cluster", "centroid_sim", "adjusted"]].to_csv(
        C.OUT_DIR / csv, index=False, float_format="%.6f")
    pair = []
    for cid, description in [(JAQUES, "Jaques hides his gold and fears its loss."),
                             (MOROSE, "Morose tries to build a household that will spare him noise.")]:
        r = selected[selected.character_id.eq(cid)].iloc[0]
        pair.append([C.who(t, cid), description, C.clus(t, names, cid), S.fnum(r.adjusted)])
    finding = (f"The named humour parts average {abs(delta):.3f} {'above' if delta >= 0 else 'below'} "
               f"the Plautine parts on length-adjusted typicality. The comparison draws on "
               f"{roster.TCP.nunique()} plays.")
    lines = S.speech_texts()
    gold = "My gold is in his nostrils, he has smelled it,"
    noise = "Out Rogue, and must thou blow thy Horn, too? Pain of thy life, be silent."
    assert gold in lines[JAQUES] and noise in lines[MOROSE]
    body = f"""<h2>What a humour concentrates</h2><p>Harry Newman, “Character™,” pp. 142–46,
traces the influence of Forster’s equation of humours with flat characters. Madeleine Doran,
<i>Endeavors of Art</i>, pp. 230–31, distinguishes the miser’s familiar conduct from Morose’s
“obsession against noise”. A figure drawn around one eccentricity could still speak unlike the
other members of a verbal cluster. Here typicality is the cosine to the centre of a part’s
own cluster. It measures a property of speech, not psychological depth.</p>
<h2>The fixed comparisons</h2><p>{len(roster[roster.group.eq('humour')])} humour parts from the two
<i>Every Man</i> plays and {len(roster[roster.group.eq('type')])} type parts from <i>The Case Is Altered</i>
and <i>The Comedy of Errors</i> qualify. The Italian setting of <i>Every Man In</i> supplies
Stephano, Matheo, Bobadilla, Thorello and Giuliano for the English Stephen, Matthew, Bobadill,
Kitely and Downright. The clustered corpus yields no identifiable <i>Menaechmi</i> comparison.
The difference subtracts each part’s corpus-wide length-decile mean. The last column uses
raw similarity after pairing each humour part with its closest type in log word count, allowing reuse.</p>
{S.compare_table(['Corpus','Parts','Plays','Decile difference','Matched difference'], rows)}
<h2>How much each play matters</h2><p>A bar gives the humour-minus-type difference after leaving
out the named play. These are sensitivity estimates from the four chosen plays.</p>
<div class="fig">{C.bars_svg([n for n,v in leave],[v for n,v in leave],fmt='{:.3f}',left=245)}</div>
<h2>Read Jaques against Morose</h2>{C.table(['Character','Plot role','Recorded cluster','Adjusted score'],pair)}
<p>Jaques, on possession</p>{S.quote(gold)}<p>Morose, on sound</p>{S.quote(noise)}
<p>Quotations use the project’s modernized corpus transcription. Follow each linked character
to the full speech, then open its cluster to compare the neighbours.</p>"""
    S.write_study(44,"rq44-humour-typicality","Is a humour character a type or an exaggerated individual?",
                  finding,body,verdict,[("Selection","Named before measurement; only two plays supply each group."),
                  ("Interpretation","Four deliberately chosen plays do not identify a general difference among playwrights or genres.")],
                  csv,"Download each part and its adjusted score")


if __name__ == "__main__":
    main()
