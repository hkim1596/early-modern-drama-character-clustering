"""RQ47. Fixed rules for Weimann's stage-position group.

Take Shakespeare's Launce, Speed, Bottom, Juliet's Nurse, Richard of
Gloucester (Richard III), Iago, Lear's Fool, Edmund, Thersites, Falstaff
(both Henry IV plays and Merry Wives), Macbeth's Porter, Hamlet's
gravediggers, and parts explicitly named Clown. Exclude duplicate editions
within work and role by earliest TCP identifier. Compare mean pairwise
adjusted cosine across different plays with 999 random sets: replace each
target within its own play with a distinct non-target matching catalogue
rank (including unknown), choosing randomly among up to five closest in log
words. Count and omit unmatchable targets. Report null range, two-sided
distance-from-null-mean p, and deficits in known rank. Within texts with
marked scenes, measure shares of targets' and comparators' speeches that
close scenes, preserving the same matched design. Repeat after dropping
prefix-affected parts, affected plays, and non-English plays. Promising at
most if greater cohesion survives the strict exclusions and p < .05 in the
main test. Scene closure is a staging clue, not proof of audience address.
"""

import numpy as np
import pandas as pd

import common as C
import comedy_and_stage as S
import playorder as P
from rq04_organizing_axes import rank_of

NAMED = {"A11954.2":["LANCE","SPEED"],"A11989":["BOTTOM"],"A11954.28":["NURSE"],
         "A11954.23":["RICHARD"],"A11954.34":["IAGO"],"A11978":["FOOL","EDMUND"],
         "A11954.25":["THERSITES"],"A11966":["FALSTAFF"],"A11974":["FALSTAFF"],
         "A11954.3":["FALSTAFF"],"A11954.31":["PORTER"],"A11954.32":["GRAVEDIGGER"]}
EXTRA = {"A11954.24":["PORTER"],"A11954.29":["APEMANTUS"],"A12017":["AARON"],
         "A11954.15":["BASTARD"],"A11954.14":["AUTOLYCUS"],"A11978":["EDGAR","LEAR"],
         "A11954.32":["HAMLET","OPHELIA"]}


def id_set(roster):
    return {tcp+"::"+n for tcp, names in roster.items() for n in names}


def scene_counts(t, all_tcps):
    speeches = P.all_speeches(all_tcps)
    counts = {}
    for tcp,g in t.groupby("TCP"):
        scenes = [s for s in speeches[tcp] if s["scene"] is not None]
        last = {s["scene"]:s["k"] for s in scenes}
        endings = set(last.values())
        for r in g.itertuples():
            forms = set(r.raw_names.split(" | "))
            own = [s for s in scenes if s["speaker"] in forms]
            counts[r.character_id] = (sum(s["k"] in endings for s in own),len(own))
    return counts


def test(frame, targets, similarities, measure):
    data = frame if measure=="cohesion" else frame[frame.marked_speeches.gt(0)]
    target = data[data.character_id.isin(targets)].sort_values("character_id")
    others = data[~data.character_id.isin(targets)]
    slots = []
    for (tcp,rank),roles in target.groupby(["TCP","rank"],sort=True):
        others_here = others[others.TCP.eq(tcp) & others["rank"].eq(rank)]
        # If targets outnumber eligible speakers, keep the first IDs, fixed for every draw.
        for r in roles.iloc[:len(others_here)].itertuples():
            order = (np.log(others_here.n_words)-np.log(r.n_words)).abs().sort_values(kind="stable").index
            slots.append((int(r.Index),order.to_numpy()))
    picked = np.array([idx for idx,_ in slots],int)
    if len(picked)<2:
        return picked, np.nan, np.full(999,np.nan), np.nan
    rng = np.random.default_rng(47)
    ids = np.empty((1000,len(slots)),int)
    ids[0]=picked
    for j in range(1,len(ids)):
        used = set()
        for k,(_,pool) in enumerate(slots):
            available = [x for x in pool if x not in used][:5]
            idx = int(rng.choice(available))
            used.add(idx)
            ids[j,k] = idx
    if measure=="cohesion":
        plays = data.loc[picked,"TCP"].to_numpy()
        i,j = np.where(np.triu(plays[:,None]!=plays[None,:],1))
        if not len(i):
            return picked, np.nan, np.full(999,np.nan), np.nan
        values = similarities[ids[:,i],ids[:,j]].mean(axis=1)
    else:
        rates = frame.scene_rate.to_numpy()
        local = frame.index.get_indexer(ids.ravel()).reshape(ids.shape)
        values = rates[local].mean(axis=1)
    return picked, values[0], values[1:], C.two_sided_p(values[0],values[1:])


def main():
    t, sp, names = C.load()
    sh = t.author.map(lambda a: "Shakespeare, William" in C.author_names(a))
    generic = set(t.loc[sh & t.clustered & t.normalized_name.eq("CLOWN"),"character_id"])
    core, extra = id_set(NAMED)|generic, id_set(EXTRA)
    assert (core|extra) <= set(t[t.clustered].character_id)
    source = t[t.clustered & t.TCP.isin([x.split("::")[0] for x in core|extra])].copy()
    source = C.add_roles(source)
    source["rank"] = source.role_line.map(rank_of).fillna("unknown")
    counts = scene_counts(source,t.TCP.unique())
    source["scene_finals"] = source.character_id.map(lambda i:counts[i][0])
    source["marked_speeches"] = source.character_id.map(lambda i:counts[i][1])
    source["scene_rate"] = 100*source.scene_finals/source.marked_speeches.replace(0,np.nan)
    # A compact matrix indexed by local positions for repeated null draws.
    source["original_index"] = source.index
    source = source.reset_index(drop=True)
    X = sp["adj"][source.original_index]
    sim = X @ X.T
    rows, results = [], {}
    for set_name,targets in [("Register list",core),("Extended source list",core|extra)]:
        for label,frame in S.samples(source).items():
            for measure in ["cohesion","scene closure"]:
                picked, obs, null, p = test(frame,targets,sim,measure)
                results[set_name,label,measure] = (picked,obs,null,p)
                q = np.percentile(null,[2.5,97.5])
                rows.append([set_name,label,measure,str(len(picked)),S.fnum(obs),S.fnum(null.mean()),
                             f"{S.fnum(q[0])} to {S.fnum(q[1])}",S.fnum(p)])
    base = results["Register list","All parts","cohesion"]
    strict = results["Register list","Unaffected texts, English","cohesion"]
    verdict = "promising" if base[3]<.05 and base[1]>base[2].mean() and strict[1]>strict[2].mean() else "weak"
    roster = source[source.character_id.isin(core|extra)].copy()
    roster["selection"] = np.where(roster.character_id.isin(core),"Register","Extended source")
    roster["matched_in_primary_test"] = roster.index.isin(base[0])
    csv="rq47_stage_position.csv"
    roster[["character_id","title","selection","rank","n_words","cluster","matched_in_primary_test",
            "scene_finals","marked_speeches"]].sort_values("character_id").to_csv(C.OUT_DIR/csv,index=False)
    finding = (f"The {len(base[0])} matchable parts have a mean cross-play cosine of {base[1]:.3f}; "
               f"the mean for their matched replacements is {base[2].mean():.3f} (two-sided p = {base[3]:.3f}).")
    include_marker = np.r_[base[2],base[1]]
    lo, hi = min(include_marker), max(include_marker)
    fig = C.hist_svg(base[2],marks=[(base[1],"named roles")],bins=32,lo=lo-.003,hi=hi+.003,
                     left_label=f"{lo-.003:.3f}",right_label=f"{hi+.003:.3f}")
    closure = results["Register list","All parts","scene closure"]
    no_falstaff = source[~source.character_id.str.endswith("::FALSTAFF")]
    _, no_falstaff_score, no_falstaff_null, no_falstaff_p = test(no_falstaff,core,sim,"cohesion")
    who_rows = [[C.who(t,r.character_id),r.selection,r.rank,C.clink(names,r.cluster),
                 "yes" if r.matched_in_primary_test else "—",f"{r.scene_finals}/{r.marked_speeches}" if r.marked_speeches else "—"]
                for r in roster.sort_values(["selection","character_id"]).itertuples()]
    n_unknown = int(source.loc[base[0],"rank"].eq("unknown").sum())
    words = S.speech_texts()
    th = words["A11954.25::THERSITES"]
    body = f"""<h2>Position on stage</h2><p>Robert Weimann, <i>Shakespeare and the Popular Tradition
in the Theater</i> (1978), p. 224, defines <i>Figurenposition</i> through “the actor’s position on the stage”
and its relation to expression. The list cuts across court, household and tavern. On p. 236 it is
specifically Thersites who concludes scenes “with marked frequency”. Extending that to the entire list
is a new test.</p><h2>Can speech recover the list?</h2><p>We compare pairs from different plays. Each random
set keeps the same plays, hence also genres, and exactly matches the available catalogue rank within a
play. For each target the replacement comes from up to five available non-targets nearest in log word
count, without reusing a part. Unknown rank matches unknown rank for {n_unknown} of the {len(base[0])}
matched parts; this cannot verify social rank. The range covers the middle 95% of 999 draws.
Clustering labels play no part in the cosine measure.</p><div class="fig">{fig}</div>
<p>The fixed list includes Falstaff in three plays. An additional check drops all three Falstaff parts:
the observed similarity is {no_falstaff_score:.3f} against {no_falstaff_null.mean():.3f} in the comparison
sets (p = {no_falstaff_p:.3f}).</p>
<p>The register examples form the primary test. Reading p. 224 in full also gives the porter in
<i>Henry VIII</i> and Apemantus, followed by Aaron, the Bastard, Autolycus and, under real or feigned
madness, Edgar, Lear, Hamlet and Ophelia. We report this expanded reading separately; the expansion
was not in the fixed rule. The printed source qualifies several of these inclusions. “Clowns” is
represented conservatively by the literal role name Clown, in addition to separately named parts.</p>
{C.table(['Roster','Corpus','Measure','Matched parts','Observed','Null mean','Null range','p'],rows)}
<h2>Closing a marked scene</h2><p>Scene closure is a percentage of a part’s speeches in divisions
explicitly marked as scenes. The group value gives each eligible role equal weight. In the primary roster it is {closure[1]:.2f}%
against {closure[2].mean():.2f}% for the comparison sets (p = {closure[3]:.3f}). Unmarked divisions
supply no denominator. The XML speech order is read with <code>playorder.py</code>; a final speech
cannot by itself tell us who was being addressed.</p>{C.table(['Character','List','Catalogue rank','Speech cluster','Primary match','Finals / marked speeches'],who_rows)}
<p>Thersites, the abusive observer in the Greek camp, opens his stored speeches with the following
words. Follow his name to compare his full part with characters in the same cluster.</p>
{S.quote(" ".join(th.split()[:28]))}"""
    S.write_study(47,"rq47-stage-position","Does speech recover Weimann’s stage-position group across ranks?",
                  finding,body,verdict,[("Match quality","Play and recorded rank are fixed; matching unknown rank leaves rank unverified."),
                  ("Performance","The corpus identifies the last transcribed speech of a marked scene, without evidence of physical blocking.")],
                  csv,"Download the complete roster, eligibility and scene counts")


if __name__ == "__main__":
    main()
