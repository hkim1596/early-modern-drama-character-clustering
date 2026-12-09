"""RQ48. Fixed rules for direct statements about oneself.

For each clustered English-language role, count in the modernized corpus
explicit first-person singular 'I am' or 'I was' followed by a/an and a named
rank, occupation, kinship or stock role, or followed directly by a disposition
in the script's closed list. No future, negated, hypothetical or embedded
distinction beyond these literal patterns. Sum per 1,000 words by first
performance decade and cluster, 1576–1642 inclusive. Primary trend: slope
of rates per play weighted equally over performance years; bootstrap whole
plays within decades, 2,000 draws, seed 48. Repeat within genre and limiting
the word set to identities; report named villain/clown clusters, together
with the rates for all clusters. Repeat excluding prefix-affected parts,
affected texts, and non-English texts. Promising only for a decline with an
interval below zero and a negative trend under strict exclusions. Direct
address, plot function, and Vice descent cannot be identified by this count.

Identity vocabulary (singular): king queen prince princess duke duchess lord
lady knight gentleman gentlewoman soldier captain servant slave page clown
fool jester knave rogue villain vice thief murderer usurer merchant lawyer
doctor priest friar monk beggar tailor cobbler shoemaker poet actor player
scholar shepherd widow wife husband father mother son daughter brother sister
bastard Jew Moor stranger. Dispositions: honest proud jealous ambitious merry
melancholy faithful false cruel cowardly valiant guilty innocent ashamed.
"""

import re
import numpy as np
import pandas as pd

import common as C
import comedy_and_stage as S

IDENTITY = """king queen prince princess duke duchess lord lady knight gentleman gentlewoman soldier captain
servant slave page clown fool jester knave rogue villain vice thief murderer usurer merchant lawyer doctor
priest friar monk beggar tailor cobbler shoemaker poet actor player scholar shepherd widow wife husband
father mother son daughter brother sister bastard Jew Moor stranger""".lower().split()
TRAIT = "honest proud jealous ambitious merry melancholy faithful false cruel cowardly valiant guilty innocent ashamed".split()
PATTERN = re.compile(r"\bI\s+(?:am|was)\s+(?:an?\s+(?P<identity>"+"|".join(IDENTITY)+r")|(?P<trait>"+"|".join(TRAIT)+r"))\b",re.I)


def slope(x,y):
    dx=x-x.mean(axis=-1,keepdims=True)
    return np.sum(dx*y,axis=-1)/np.sum(dx*dx,axis=-1)


def trend(parts, measure):
    plays = parts.groupby("TCP",sort=True).agg(words=("n_words","sum"),count=(measure,"sum"),date=("date","first"))
    if len(plays)<3 or plays.date.nunique()<2:
        return len(plays),np.nan,np.nan,np.nan
    xs=plays.date.to_numpy(dtype=float)/10
    ys=1000*plays["count"].to_numpy()/plays.words.to_numpy()
    rng=np.random.default_rng(48)
    sampled=np.concatenate([rng.choice(ix,(2000,len(ix))) for _,ix in plays.groupby(plays.date//10,sort=True).indices.items()],axis=1)
    ci=np.quantile(slope(xs[sampled],ys[sampled]),[.025,.975])
    return len(plays),slope(xs,ys),*ci


def main():
    t, _, names = C.load()
    T=t[t.clustered].copy()
    T["date"]=C._year(T.date_first_performance)
    T=T[T.date.between(1576,1642)].copy()
    T["decade"]=(T.date//10*10).astype(int)
    T["genre_class"]=T.genre.map(C.genre_class)
    texts=S.speech_texts()
    counts={}
    for role,turns in S.modern_speeches(T):
        matches=[m for turn in turns for m in PATTERN.finditer(turn)]
        identities=sum(m.group("identity") is not None for m in matches)
        counts[role.character_id] = (identities,len(matches)-identities)
    T["identity"] = T.character_id.map(lambda cid: counts[cid][0])
    T["trait"] = T.character_id.map(lambda cid: counts[cid][1])
    T["count"]=T.identity+T.trait
    csv="rq48_self_descriptions.csv"
    T[["character_id","TCP","date","decade","genre_class","cluster","n_words","identity","trait","count"]].sort_values(
        "character_id").to_csv(C.OUT_DIR/csv,index=False)
    rows, main_tests=[],{}
    for label,sample in S.samples(T).items():
        for measure in ["count","identity"]:
            for genre,frame in [("All genres",sample),*list(sample.groupby("genre_class",sort=True))]:
                n,delta,lo,hi=trend(frame,measure)
                if genre=="All genres":
                    main_tests[label,measure]=(delta,lo,hi)
                if n>=3:
                    rows.append([label,"Both patterns" if measure=="count" else "Identity alone",genre,str(n),
                                 S.fnum(delta),f"{S.fnum(lo)} to {S.fnum(hi)}"])
    primary=S.samples(T)["English texts"]
    delta,lo,hi=main_tests["English texts","count"]
    strict=main_tests["Unaffected texts, English","count"][0]
    verdict="promising" if hi<0 and strict<0 else "weak"
    finding=(f"Across English-language plays the estimated change is {delta:+.3f} explicit statements per "
             f"1,000 words per decade (95% interval {lo:+.3f} to {hi:+.3f}).")
    def rates(column):
        a=primary.groupby(column).agg(words=("n_words","sum"), count=("count","sum"), identity=("identity","sum"), parts=("character_id","size"))
        a["both_rate"]=1000*a["count"]/a.words
        a["identity_rate"]=1000*a.identity/a.words
        return a
    decades=rates("decade")
    cluster=rates("cluster").sort_values("both_rate",ascending=False)
    focus=[k for k,name in names.items() if any(w in name.lower() for w in ("clowns","vices","schemers"))]
    assert len(focus)==3
    highlighted=", ".join(f"{C.clink(names,k)} ({cluster.loc[k,'both_rate']:.2f})" for k in focus)
    cluster_rows=[[C.clink(names,k),str(int(r.parts)),str(int(r['count'])),f"{r.both_rate:.2f}",f"{r.identity_rate:.2f}"]
                  for k,r in cluster.iterrows()]
    fig=C.line_svg({"All statements":(decades.index.values,decades.both_rate.values),
                    "Identities alone":(decades.index.values,decades.identity_rate.values)},
                   xlab="First-performance decade",ylab="Occurrences per 1,000 words",fmt="{:.2f}",xstep=10)
    rich="A11954.23::RICHARD"
    phrase="I am a Villain: yet I Lie, I am not."
    assert phrase in texts[rich] and PATTERN.search(phrase).group("identity").lower()=="villain"
    body=f"""<h2>What would count as self-explanation?</h2><p>Levin Ludwig Schücking, <i>Character Problems
in Shakespeare’s Plays</i>, pp. 29–30, says the stage figures “supply the audience with the most important
information about themselves”. His claim concerns how actors inform an audience, including in dialogue.
A literal pattern captures only a small, inspectable part of that practice.</p>
<p>We count <i>I am</i> or <i>I was</i> followed by an article and one of {len(IDENTITY)} identity words,
or immediately by one of {len(TRAIT)} dispositions. All spellings are those of the project’s modernized
corpus. Negation before an identity, contractions and self-description without the formula fall outside
the rule. A quotation, irony or later retraction still counts. The denominator is the recorded word count.
Only dates of first performance in 1576–1642 qualify.</p>
<h2>The change across plays</h2><p>The figure pools words in each decade. The slope gives each play
equal weight. The intervals resample whole plays within decade, 2,000 times. The first and last decades
cover only the years within the study period. The primary sample uses English-language texts.</p><div class="fig">{fig}</div>
{C.table(['Corpus','Measure','Genre','Plays','Change per decade','95% interval'],[r for r in rows if r[2]=='All genres'])}
<details><summary>Show trends within each genre</summary>{C.table(['Corpus','Measure','Genre','Plays','Change per decade','95% interval'],[r for r in rows if r[2]!='All genres'])}</details>
<h2>Who speaks the formula?</h2><p>Three recorded groups relevant to the question have the following
rates per 1,000 words: {highlighted}. The remaining groups provide comparison. The cluster names are
interpretive labels; there is no historical lineage field for descent from the Vice.</p>
{C.table(['Cluster','Parts','Statements','Both per 1,000','Identities per 1,000'],cluster_rows)}
<h2>A self-description that undoes itself</h2><p>{C.who(t,rich)}, confronting his own acts before
Bosworth, supplies both a match and its immediate withdrawal.</p>{S.quote(phrase)}
<p>Only the first clause satisfies the rule. Read Richard’s full speech and follow his cluster
({C.clink(names,int(t.loc[t.character_id.eq(rich),'cluster'].iloc[0]))}) to compare other speakers.
The episode explains why an automatic count cannot settle how much of a role the audience understands.</p>"""
    S.write_study(48,"rq48-self-explanation","Does direct self-explanation decline, and which types keep it?",
                  finding,body,verdict,[("Date and genre","Each play contributes one rate to the trend; genre and exclusion checks are shown."),
                  ("Scope","Literal self-naming neither establishes direct audience contact nor covers all means of self-explanation.")],
                  csv,"Download the lexical counts and denominators for each part")


if __name__=="__main__":
    main()
