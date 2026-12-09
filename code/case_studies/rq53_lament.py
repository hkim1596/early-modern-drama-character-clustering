"""RQ53. Can the site locate a lament voice across gender?

Fixed before inspection of the new results, 9 December 2026.
Use a transparent lexical screen on whole clustered parts: count inflections
and common print variants of lament, mourn, weep, wail, sob, sorrow, grief,
grieve, tear(s) and alas per 1,000 words. Mark a high-rate part at or above
the corpus 90th percentile if it has at least two hits. Compare cluster
prevalence, the gender composition of marked parts with known gender, and
the largest speaking part of Marlowe plays with other leads in the same
decades. Show differences by decade, resample whole plays for the lead
comparison, and repeat without the ambiguous tear forms and without flagged
parts, flagged plays and other-language plays. Name the same highest-prevalence
cluster and find high-rate parts of both tagged genders there across all
checks for a promising lexical result; otherwise weak. If no eligible data,
not yet testable. No rating can establish a schoolroom source from word counts.
"""

from collections import Counter
from html import escape
import re

import numpy as np
import pandas as pd

import authorship_cases as M
import common as C

# Enumerated endings avoid partial hits such as "sober" and "tearing".
FORMS = {
    "lament": r"lament(?:s|ed|ing|eth|est|ation|ations)?",
    "mourn": r"mou?rn(?:e|s|es|ed|ing|eth|est|full?|er|ers)?",
    "weep": r"(?:weep|weepe|weepes|weeps|weeping|weepeth|weepest|wept)",
    "wail": r"wa[iy]l(?:e|s|es|ed|ing|eth|est)?",
    "sob": r"sob(?:s|bed|bing|beth)?",
    "sorrow": r"sorr?ow(?:e|s|es|ed|ing|eth|est|full?)?",
    "grief": r"gr(?:ie|ee)f(?:e|s|es)?",
    "grieve": r"gr(?:ie|ee)v(?:e|es|ed|ing|eth|est)",
    "tear": r"(?:tear|teare|tears|teares)",
    "alas": r"ala[sc](?:s|se)?",
}
WORDS = re.compile(r"[a-z]+(?:'[a-z]+)?")
PATTERN = re.compile(r"\b(?:"+"|".join(f"(?P<{k}>{v})" for k,v in FORMS.items())+r")\b",re.I)


def evidence(t):
    C.add_roles(t)
    base = t[t.clustered][["character_id","TCP","title","author","normalized_name","n_words",
                           "gender","cluster","yg"]].copy()
    texts = pd.read_csv(C.config.DATA_DIR / ("character_documents.csv" if
                        (C.config.DATA_DIR/"character_documents.csv").exists() else "character_documents.csv.gz"),
                        usecols=["character_id","speech_text"]).set_index("character_id")["speech_text"]
    counts = []
    for cid in base.character_id:
        text = texts.loc[cid].lower().replace("ſ","s")
        words = len(WORDS.findall(text))
        counts.append((words,Counter(hit.lastgroup for hit in PATTERN.finditer(text))))
    base["tokens"] = [w for w,_ in counts]
    for k in FORMS:
        base[k] = [v[k] for _,v in counts]
    base["lead"] = False
    lead = base.sort_values(["TCP","n_words","character_id"],ascending=[True,False,True]).drop_duplicates("TCP")
    base.loc[lead.index,"lead"] = True
    base["Marlowe"] = base.author.map(lambda a: "Marlowe, Christopher" in C.author_names(a))
    base["decade"] = (base.yg//10*10).astype("Int64")
    return base


def lead_test(g):
    leads = g[g.lead & g.decade.notna()]
    rng = np.random.default_rng(53)
    estim, trials, weight = 0., np.zeros(2000), 0
    nm = no = 0
    for _,era in leads.groupby("decade"):
        a, b = [era.loc[era.Marlowe==k,"high"].to_numpy(dtype=float) for k in (True,False)]
        if not len(a) or not len(b):
            continue
        estim += (a.mean()-b.mean())*len(a)
        trials += len(a)*(rng.choice(a,(2000,len(a))).mean(axis=1)
                          -rng.choice(b,(2000,len(b))).mean(axis=1))
        weight += len(a)
        nm +=len(a)
        no +=len(b)
    if not weight:
        return np.nan,(np.nan,np.nan),nm,no
    return estim/weight,np.quantile(trials/weight,[.025,.975]),nm,no


def main():
    t,_,names = C.load()
    base = evidence(t)
    result, stats, wins = [], [], []
    for label,subset in M.samples(t).items():
        for no_tears in [False,True]:
            g = base[base.character_id.isin(subset.character_id)].copy()
            forms = [k for k in FORMS if k!="tear" or not no_tears]
            hits = g[forms].sum(axis=1)
            rate = 1000*hits/g.tokens.clip(lower=1)
            cutoff = rate.quantile(.9)
            g["hits"],g["rate"],g["high"] = hits,rate,(rate>=cutoff)&(hits>=2)
            clusters = g.groupby("cluster").high.mean()
            winner = int(clusters.idxmax())
            high = g[g.high & (g.cluster == winner)]
            genders = high.gender.value_counts()
            wins.append((winner,genders.get("female",0)>0 and genders.get("male",0)>0))
            diff,ci,nm,no = lead_test(g)
            stats.append([label,"Omit tear" if no_tears else "Full list",f"{cutoff:.2f}",winner,
                          f"{clusters[winner]*100:.1f}%", "/".join(str(genders.get(k,0)) for k in ["female","male","unknown"]),
                          f"{nm}/{no}",M.fmt(100*diff,1),M.interval(np.asarray(ci)*100)])
            result.append(g.drop(columns="author").assign(sample=label,without_tear=no_tears,cutoff=cutoff))
    d = pd.concat(result,ignore_index=True)
    primary = d[(d["sample"]=="All eligible") & ~d.without_tear]
    rates = primary.groupby("cluster").high.mean().sort_values(ascending=False,kind="stable")
    winner = wins[0][0]
    assert winner == rates.index[0]
    rating = ("promising" if len(set(k for k,b in wins))==1 and all(b for k,b in wins) else "weak")
    main_high = primary[primary.high & (primary.cluster==winner)]
    genders = main_high.gender.value_counts()
    answer = (f'The highest concentration of parts meeting the lexical screen is in cluster {winner}, '
              f'{escape(names[winner])} ({100*rates.iloc[0]:.1f}%). Its marked parts include '
              f'{genders.get("female",0)} tagged female and {genders.get("male",0)} tagged male. '
              'A part can contain words of sorrow without being a sustained lament.')
    check = C.table(["Sample","Lexicon","90th percentile¹","Top cluster","Marked in cluster","F/M/unknown",
                     "Marlowe/peer leads","Lead gap²","95% interval²"],stats,[2,3,4,5,6,7,8])
    fig = C.bars_svg([f"{k} {C.fit(names[k],27)}" for k in rates.index[:6]], list(100*rates.iloc[:6]),
                     ref=100*primary.high.mean(),ref_label="all parts",fmt="{:.0f}%",left=220)
    decades = []
    for era,g in primary[primary.high & primary.decade.notna()].groupby("decade"):
        counts = g.gender.value_counts()
        decades.append([f"{era}s",len(g),*([int(counts.get(k,0)) for k in ("female","male","unknown")])])
    examples = []
    for cid in ("A07023::DIDO","A07009::FAUSTUS"):
        r = primary[primary.character_id==cid].iloc[0]
        examples.append([C.who(t,cid),C.clink(names,r.cluster),r.hits,f"{r.rate:.2f}",
                         "yes" if r.high else "no", "yes" if r.lead else "no"])

    assert not primary[primary.character_id.isin(["A07023::DIDO","A07009::FAUSTUS"])].high.any()
    primary_gap, _, primary_leads, _ = lead_test(primary)
    attributed = primary[primary.high].copy()
    authors_by_id = base.set_index("character_id").author.map(C.author_names)
    attributed["name"] = attributed.character_id.map(authors_by_id)
    by_author = (attributed.explode("name").groupby(["name","gender"]).size().unstack(fill_value=0)
                 .reindex(columns=["female","male","unknown"],fill_value=0))
    authors = []
    for author, counts in by_author.iterrows():
        known = counts.female + counts.male
        if known >= 5:
            authors.append([escape(author),int(counts.female),int(counts.male),int(counts.unknown),
                            f"{counts.male/known:.0%}"])
    csv = M.write_data(__file__,d)
    body = ('<h2>Dido and Faustus as cases to read</h2><p>A. D. Olson describes schoolroom exercises '
            'in “character making” and the influence of Ovid’s <i>Heroides</i> on Marlowe’s dramatic '
            'monologues (“Elegiac Ethopoeia,” pp. 84–86). Dido, listening to Aeneas recount the fall '
            'of Troy, addresses Hector. Her question imagines another person’s grief as well as her own.</p>'
            + M.excerpt(t,"A07023::DIDO","Oh Hector",19) + C.QUOTE_NOTE
            + C.table(["Character","Site cluster","Hits","Hits/1,000","High","Longest part"],examples,[2,3])
            + '<p>These are Olson’s two named plays. The whole-part rate can dilute a short lament, '
            'especially in a long leading role. A comparison of passages would answer a different question.</p>'
            + '<h2>Where do lament words concentrate?</h2><p>Count forms of lament, mourn, weep, wail, sob, '
            'sorrow, grief, grieve, tear and alas in the modernized corpus speech. A marked part '
            'has at least two matches and a rate at or above its sample’s 90th percentile. '
            'The CSV separates word families. Nouns and verbs spelled “tear” share a surface form; '
            'a second count omits the whole tear family. The assigned gender comes from rules '
            'on the Wiggins role description. Unknown labels stay visible.</p>'
            + f'<div class="fig">{fig}</div><p>Six clusters with the highest share of marked parts. '
            f'Open {C.clink(names,winner)} to compare the language of marked and unmarked parts.</p>' + check
            + '<p>¹ Hits per 1,000 lexical tokens. ² Percentage-point difference in marked leading '
            'parts, Marlowe minus other authors within decade. Weight decades by the number of Marlowe '
            'leads; resample plays within decade and author group 2,000 times (seed 53). Leading means '
            'the most words, including co-written plays credited to Marlowe. With very few Marlowe plays, '
            'the interval describes the available plays and may be narrow when a group has identical outcomes.</p>'
            + f'<p>In the full-list comparison the {primary_leads} Marlowe leads '
            f'have a marked share {abs(100*primary_gap):.1f} percentage points '
            f'{"lower" if primary_gap<0 else "higher"} than the decade-matched comparison. '
            'Neither Dido nor Faustus meets the whole-part screen in this run.</p>'
            + '<h2>Marked parts by decade</h2>' + C.table(["Decade","Marked","Female","Male","Unknown"],decades,[1,2,3,4])
            + '<h2>Marked parts by credited author</h2><p>Authors with at least five marked parts '
            'of known gender. The male percentage uses only parts tagged male or female; '
            'the unknown column reports the remaining parts. Collaborations count for each named author.</p>'
            + C.table(["Credited author","Female","Male","Unknown","Male among tagged"],authors,[1,2,3,4])
            + '<p>A lexical cluster can include funerals, reports of loss and figurative language. '
            'Neither a schoolroom exercise nor a speaker’s gender can be inferred from these words alone.</p>' + C.author_gap_note())
    M.publish(__file__,"RQ53","Does a lament vocabulary cross gender and cluster boundaries?",
              answer,body,["Source-nominated examples and a whole-corpus lexical screen.",
              "Eight runs vary corpus exclusions and the ambiguous tear family.",
              "The screen measures words of sorrow, not their rhetorical or educational origin."],
              rating,"The test asks whether the same cluster has the highest share of parts rich in lament words in all eight checks, and whether its high-rate parts include both tagged genders throughout.",csv,
              "Open Dido’s and Faustus’s linked speech pages, search for the listed word forms, "
              "then compare the surrounding speeches with examples in the leading cluster.")


if __name__ == "__main__":
    main()
