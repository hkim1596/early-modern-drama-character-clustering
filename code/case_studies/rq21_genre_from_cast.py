"""Case study — RQ21: Is genre emergent from cast composition?

Builds docs/case-studies/rq21-genre-from-cast.html and
docs/case-studies/rq21_genre_profiles.csv. Read-only with respect to data/.

Rules fixed in advance:
  plays      8 or more clustered characters, and a genre class
             (common.genre_class) that has at least 20 such plays
  profile    the share of the play's clustered characters in each of the 25
             clusters (25 numbers). The clusters come from the play-adjusted
             space, from which each play's own average has been removed, so
             the profile records which kinds of speaker a play has and not
             how the play as a whole is written.
Tests fixed in advance:
  1. one character at a time: guess a character's genre from its cluster alone
     (the commonest genre among the other plays' members of the cluster,
     10-fold over plays), against always guessing the commonest genre
  2. the whole cast: multinomial logistic regression of genre class on the
     profile, stratified 10-fold cross-validation repeated 20 times;
     accuracy and balanced accuracy (the mean of the per-class recalls);
     against always guessing the commonest genre, and against 500 runs with
     the genre labels shuffled among plays
  3. comedy against tragedy only: the same, with the area under the ROC curve
  4. for comparison, the same model on 25 numbers that describe how the play
     as a whole is written: the first 25 principal components of the mean
     unadjusted vector of the play's characters
  5. which clusters differ between comedy and tragedy: mean share in each,
     Mann-Whitney over plays, Benjamini-Hochberg at 0.05 over the 25 clusters
  6. cast size: test 2 for plays with 8 to 12, 13 to 17, and 18 or more
     clustered characters (predictions taken from the runs of test 2)
Check added after the first results (not fixed in advance):
  a. other cluster solutions: the clustered characters are grouped again by
     k-means on the play-adjusted vectors with 10, 25 (another seed) and 50
     clusters, and test 2 is repeated on the new profiles (5 repeats each)

Usage:  python code/case_studies/rq21_genre_from_cast.py
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import common as C
from common import tag, clink, table

SLUG = "rq21-genre-from-cast"
MIN_CAST, MIN_PLAYS = 8, 20
REPEATS, N_PERM = 20, 500


def model():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=3000))


def cv_predict(Xf, yv, seed, proba=False):
    """One pass of stratified 10-fold cross-validation; returns out-of-fold predictions."""
    out = np.empty(len(yv), dtype=float if proba else object)
    for tr, te in StratifiedKFold(10, shuffle=True, random_state=seed).split(Xf, yv):
        m = model().fit(Xf[tr], yv[tr])
        out[te] = m.predict_proba(Xf[te])[:, 1] if proba else m.predict(Xf[te])
    return out


def main():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    K = len(names)
    T = t[t.clustered].copy()
    T["gc"] = T.genre.map(C.genre_class)
    g = T.groupby("TCP").agg(n=("character_id", "size"), gc=("gc", "first"), title=("title", "first"),
                             yg=("yg", "first"))
    g = g[(g.n >= MIN_CAST) & g.gc.notna()]
    keep = g.gc.value_counts()
    classes = [c for c in keep.index if keep[c] >= MIN_PLAYS]
    g = g[g.gc.isin(classes)]
    plays = list(g.index)
    pi = {p: i for i, p in enumerate(plays)}
    Tc = T[T.TCP.isin(pi)]
    P = np.zeros((len(plays), K))
    for tcp, k in zip(Tc.TCP, Tc.cluster):
        P[pi[tcp], k] += 1
    prof = P / P.sum(1, keepdims=True)
    yv = g.gc.values.astype(object)
    major = keep.index[0]
    base_acc = float((yv == major).mean())
    rng = np.random.default_rng(42)

    # 1. one character at a time
    ch_play = np.array([pi[q] for q in Tc.TCP])
    ch_k = Tc.cluster.values
    ch_y = yv[ch_play]
    fold = rng.integers(0, 10, len(plays))
    guess = np.empty(len(Tc), dtype=object)
    for f in range(10):
        te = fold[ch_play] == f
        tab = pd.crosstab(ch_k[~te], ch_y[~te])
        best = tab.idxmax(1)
        guess[te] = [best.get(k, major) for k in ch_k[te]]
    char_acc = float((guess == ch_y).mean())
    char_base = float((ch_y == pd.Series(ch_y).value_counts().index[0]).mean())
    char_bal = float(balanced_accuracy_score(ch_y, guess))
    nmi_char = C.nmi(ch_k, ch_y)

    # 2. the whole cast
    preds = [cv_predict(prof, yv, s) for s in range(REPEATS)]
    acc = np.array([(p == yv).mean() for p in preds])
    bal = np.array([balanced_accuracy_score(yv, p) for p in preds])
    conf = sum(pd.crosstab(pd.Series(yv, name="true"), pd.Series(p, name="guess")).reindex(
        index=classes, columns=classes, fill_value=0) for p in preds)
    conf_share = conf.div(conf.sum(1), axis=0)
    null_bal, null_acc = [], []
    for b in range(N_PERM):
        ys = yv[rng.permutation(len(yv))]
        pb = cv_predict(prof, ys, 1000 + b)
        null_bal.append(balanced_accuracy_score(ys, pb))
        null_acc.append((pb == ys).mean())
    null_bal, null_acc = np.array(null_bal), np.array(null_acc)
    p_bal = C.perm_p(bal.mean(), null_bal)

    # 3. comedy against tragedy
    two = np.isin(yv, ["Comedy", "Tragedy"])
    y2 = (yv[two] == "Tragedy").astype(int)
    X2 = prof[two]
    pr2 = [cv_predict(X2, y2, s, proba=True) for s in range(REPEATS)]
    auc2 = np.array([roc_auc_score(y2, p) for p in pr2])
    acc2 = np.array([((p > 0.5).astype(int) == y2).mean() for p in pr2])
    base2 = float(max(y2.mean(), 1 - y2.mean()))

    # 4. how the play as a whole is written: 25 components of the mean unadjusted vector
    R = sp["raw"]
    M = np.vstack([R[Tc.index[Tc.TCP == q]].mean(0) for q in plays])
    comp = PCA(25, random_state=0).fit_transform(M - M.mean(0))
    preds_s = [cv_predict(comp, yv, s) for s in range(REPEATS)]
    acc_s = np.array([(p == yv).mean() for p in preds_s])
    bal_s = np.array([balanced_accuracy_score(yv, p) for p in preds_s])
    both = np.column_stack([prof, comp])
    preds_b = [cv_predict(both, yv, s) for s in range(REPEATS)]
    bal_b = np.array([balanced_accuracy_score(yv, p) for p in preds_b])
    acc_b = np.array([(p == yv).mean() for p in preds_b])
    pr2s = [cv_predict(comp[two], y2, s, proba=True) for s in range(REPEATS)]
    auc2s = np.array([roc_auc_score(y2, p) for p in pr2s])

    # 5. clusters that differ between comedy and tragedy
    co, tr = prof[yv == "Comedy"], prof[yv == "Tragedy"]
    rows = []
    for k in range(K):
        rows.append(dict(k=k, comedy=float(co[:, k].mean()), tragedy=float(tr[:, k].mean()),
                         p=float(mannwhitneyu(co[:, k], tr[:, k]).pvalue)))
    CL = pd.DataFrame(rows)
    CL["diff"] = CL.tragedy - CL.comedy
    order = np.argsort(CL.p.values)
    passed = CL.p.values[order] <= 0.05 * np.arange(1, K + 1) / K
    kmax = np.where(passed)[0].max() if passed.any() else -1
    CL["sig"] = False
    CL.loc[order[:kmax + 1], "sig"] = True

    # 6. cast size
    size = pd.cut(g.n.values, [7, 12, 17, 99], labels=["8 to 12", "13 to 17", "18 or more"]).astype(str)
    SZ = []
    for lab in ["8 to 12", "13 to 17", "18 or more"]:
        m = size == lab
        SZ.append(dict(size=lab, plays=int(m.sum()),
                       acc=float(np.mean([(p[m] == yv[m]).mean() for p in preds])),
                       base=float((yv[m] == major).mean())))
    SZ = pd.DataFrame(SZ)

    # check a: other cluster solutions
    from sklearn.cluster import KMeans
    Xc = sp["adj"][T.index.values]
    row_of = {cid: i for i, cid in enumerate(T.character_id)}
    rows_c = np.array([row_of[c] for c in Tc.character_id])
    ALT = []
    for k_alt, seed in ((10, 1), (25, 1), (50, 1)):
        lab = KMeans(n_clusters=k_alt, n_init=10, random_state=seed).fit_predict(Xc)[rows_c]
        Pa = np.zeros((len(plays), k_alt))
        np.add.at(Pa, (ch_play, lab), 1)
        Pa = Pa / Pa.sum(1, keepdims=True)
        pa = [cv_predict(Pa, yv, s_) for s_ in range(5)]
        ALT.append(dict(k=k_alt, acc=float(np.mean([(p_ == yv).mean() for p_ in pa])),
                        bal=float(np.mean([balanced_accuracy_score(yv, p_) for p_ in pa]))))
    ALT = pd.DataFrame(ALT)
    print(ALT.round(3).to_string())

    out = pd.DataFrame(prof, index=plays, columns=[f"{k} {names[k]}" for k in range(K)]).round(4)
    out.insert(0, "genre_class", yv)
    out.insert(0, "title", g.title.values)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.to_csv(C.OUT_DIR / "rq21_genre_profiles.csv")
    pd.set_option("display.width", 250)
    print("plays", len(plays), dict(keep[classes]), "characters", len(Tc))
    print(f"1 character: acc {char_acc:.3f} base {char_base:.3f} balanced {char_bal:.3f} NMI {nmi_char:.3f}")
    print(f"2 cast: acc {acc.mean():.3f} (sd {acc.std():.3f}) base {base_acc:.3f}; balanced {bal.mean():.3f} "
          f"null {null_bal.mean():.3f} (95% {np.percentile(null_bal, 95):.3f}) p {p_bal:.4f}; null acc {null_acc.mean():.3f}")
    print(conf_share.round(2).to_string())
    print(f"3 comedy/tragedy: auc {auc2.mean():.3f} acc {acc2.mean():.3f} base {base2:.3f} n {len(y2)}")
    print(f"4 whole-play speech: acc {acc_s.mean():.3f} balanced {bal_s.mean():.3f}; both: acc {acc_b.mean():.3f} "
          f"balanced {bal_b.mean():.3f}; comedy/tragedy auc {auc2s.mean():.3f}")
    print(CL.sort_values("diff").round(4).to_string())
    print(SZ.round(3).to_string())

    # ------------------------------------------------------------------ page
    CLs = CL.sort_values("diff").reset_index(drop=True)
    fig_cl = C.bars_svg([f"{int(r.k)} {names[int(r.k)]}" for r in CLs.itertuples()],
                        [r["diff"] * 100 for _, r in CLs.iterrows()], fmt="{:+.1f}", ref=0.0,
                        ref_label="same share in comedy and tragedy",
                        marks={i for i, r in enumerate(CLs.itertuples()) if r.sig})
    more_c = CLs[CLs.sig & (CLs["diff"] < 0)]
    more_t = CLs[CLs.sig & (CLs["diff"] > 0)].iloc[::-1]
    conf_rows = [[c] + [f"{conf_share.loc[c, d]:.0%}" for d in classes] + [int(keep[c])] for c in classes]
    res_rows = [
        ("Each character: always guess comedy", f"{char_base:.0%}", "20%"),
        ("Each character: its own cluster alone (test 1)", f"{char_acc:.0%}", f"{char_bal:.0%}"),
        ("Each play: always guess comedy", f"{base_acc:.0%}", "20%"),
        ("Each play: the cast, as shares of the 25 clusters (test 2)", f"{acc.mean():.0%}", f"{bal.mean():.0%}"),
        ("Each play: the cast, with genre labels shuffled among plays", f"{null_acc.mean():.0%}",
         f"{null_bal.mean():.0%}"),
        ("Each play: how the play as a whole is written, 25 components (test 4)", f"{acc_s.mean():.0%}",
         f"{bal_s.mean():.0%}"),
        ("Each play: the cast and the whole-play components together", f"{acc_b.mean():.0%}",
         f"{bal_b.mean():.0%}"),
    ]
    alt_rows = [(int(r.k), f"{r.acc:.0%}", f"{r.bal:.0%}") for r in ALT.itertuples()]
    tc_row = conf_share.loc["Tragicomedy"]
    hi_row = conf_share.loc["History"]

    assert (len(plays), len(Tc), [int(keep[c]) for c in classes]) == (325, 5054, [147, 95, 32, 28, 23]), (len(plays), len(Tc), dict(keep[classes]))
    assert (f"{char_acc:.0%}", f"{char_base:.0%}", f"{acc.mean():.0%}", f"{base_acc:.0%}", f"{bal.mean():.0%}", f"{null_bal.mean():.0%}",
            f"{p_bal:.3f}", f"{auc2.mean():.2f}", f"{acc_s.mean():.0%}", f"{auc2s.mean():.2f}") == \
        ("46%", "44%", "55%", "45%", "40%", "20%", "0.002", "0.83", "77%", "0.96")
    assert hi_row.idxmax() == "Tragedy" and tc_row.idxmax() == "Comedy"                # the finding's last sentence
    assert (ALT.bal > np.percentile(null_bal, 95)).all()                               # "holds for other cluster solutions"
    assert (f"{tc_row['Comedy']:.0%}", f"{tc_row['Tragedy']:.0%}", f"{hi_row['Tragedy']:.0%}") == ("71%", "21%", "45%")
    NOTE = (f"Two plays are added to those whose genre the study can use: {len(plays)} plays and {len(Tc):,} "
            "characters, where there were 323 and 5,022 (one more comedy and one more tragedy). Every figure in the "
            f"finding prints the same except the area under the curve for comedy against tragedy ({auc2.mean():.2f}; it "
            f"was 0.82). In the table of guesses, tragicomedies are taken for comedies {tc_row['Comedy']:.0%} of the time "
            f"(69% before) and for tragedies {tc_row['Tragedy']:.0%} (24%), and histories for tragedies "
            f"{hi_row['Tragedy']:.0%} (44%). No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> Yes, in part. One character's cluster says almost nothing
about the genre of its play ({char_acc:.0%} correct against {char_base:.0%} for always guessing
comedy). The mix of clusters in a play's cast says much more: {acc.mean():.0%} correct over
five genres against {base_acc:.0%}, and a balanced accuracy of {bal.mean():.0%} against
{null_bal.mean():.0%} when the genre labels are shuffled (p = {p_bal:.3f}). Comedy and tragedy
are told apart with an area under the curve of {auc2.mean():.2f}. The result holds for other
cluster solutions. But the way a play as a whole is written predicts its genre much better
({acc_s.mean():.0%} correct; comedy against tragedy {auc2s.mean():.2f}). Genre is partly a
property of who is in the cast and mostly a property of the play's language. Histories are
most often taken for tragedies, and tragicomedies for comedies.</div>
{C.records_note(NOTE)}

<h2>1. Genre at the level of the character and the cast</h2>
<p>An earlier analysis reported a normalized mutual information of 0.042 between cluster
and genre and a maximum single-genre cluster share of 45%. The comparisons below measure
how well character and cast profiles predict genre in plays held out of the analysis.</p>
<p><b>Claim tested:</b> a play's genre can be read from the kinds of speaker it brings
together, although no single speaker shows it.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Map</b>, with the genre menu: comedy and tragedy characters are mixed in every region,
which is the register's starting point.</li>
<li><b>Cluster pages</b>: the roster gives the genre of each member's play; no cluster belongs
to one genre.</li>
<li>The site has no page for a play's cast as a whole. This study builds one profile for each
play (<a href="rq21_genre_profiles.csv">rq21_genre_profiles.csv</a>) and tests what it
predicts.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>Plays with {MIN_CAST} or more clustered characters, in genre classes that have at least
{MIN_PLAYS} such plays: {len(plays)} plays and {len(Tc):,} characters
({", ".join(f"{c} {int(keep[c])}" for c in classes)}). The genre class is the head word of the
first genre the metadata lists for the play.</p>
<p class="muted">The clusters were made after removing each play's own average from its
characters. A play's profile therefore records which kinds of speaker it has, and cannot
record the general manner of the play. Test 4 measures that general manner separately, from
the vectors before the play's average was removed.</p>

<h2>4. Results {tag('new')}</h2>
{table(["What is guessed, and from what", "Correct", "Balanced accuracy"], res_rows, num=(1, 2))}
<p class="muted">The first two rows count characters ({len(Tc):,}); the others count plays
({len(plays)}). Each result should be read against the "always guess comedy" row for the same
unit. Stratified 10-fold cross-validation, repeated {REPEATS} times; a multinomial
logistic regression in each play-level case. Balanced accuracy is the mean of the five per-genre
recalls, so always guessing one genre scores 20%. With labels shuffled {N_PERM} times, the
highest 5% of balanced accuracies begin at {np.percentile(null_bal, 95):.0%}. Comedy against
tragedy only ({len(y2)} plays): area under the curve {auc2.mean():.2f} from the cast,
{auc2s.mean():.2f} from the play as a whole. Putting the two predictors together does not
improve on the second alone.</p>
<h3>Which genres are confused</h3>
{table(["True genre"] + [f"Guessed {c}" for c in classes] + ["Plays"], conf_rows, num=tuple(range(1, len(classes) + 2)))}
<p>Tragicomedies are guessed as comedies {tc_row['Comedy']:.0%} of the time and as tragedies
{tc_row['Tragedy']:.0%}; they are recognised as tragicomedies {tc_row['Tragicomedy']:.0%} of the
time. Histories are guessed as tragedies {hi_row['Tragedy']:.0%} of the time, as comedies
{hi_row['Comedy']:.0%} and as histories {hi_row['History']:.0%}. By its cast profile a
tragicomedy is most often taken for a comedy, and a history for a tragedy.
<a href="rq22-tragicomic-blends.html">RQ22</a> measures where tragicomedy stands between comedy
and tragedy.</p>
<h3>Which clusters differ between comedy and tragedy</h3>
<p>Each bar is the cluster's mean share of a tragedy's cast minus its mean share of a comedy's
cast, in percentage points. Coloured bars pass correction over the 25 clusters.</p>
<div class="fig">{fig_cl}</div>
<h3>Cast size and other cluster solutions</h3>
{table(["Clustered characters in the play", "Plays", "Correct", "Always guessing comedy"],
       [(r.size, r.plays, f"{r.acc:.0%}", f"{r.base:.0%}") for r in SZ.itertuples()], num=(1, 2, 3))}
{table(["Number of clusters (refit)", "Correct", "Balanced accuracy"], alt_rows, num=(0, 1, 2))}
<p class="muted">The second table was added after the first results and was not fixed in
advance. The characters were grouped again with 10, 25 and 50 clusters, and the profiles and
the test were rebuilt. The answer does not depend on the recorded solution.</p>

<h2>5. Characters</h2>
<p>More common in comedy: {", ".join(clink(names, int(k)) for k in more_c.k)}. More common in
tragedy: {", ".join(clink(names, int(k)) for k in more_t.k)}. The members of each are listed on
the cluster pages. {clink(names, 3)} is as common in tragedy as in comedy
({CL.loc[3, 'tragedy']:.1%} against {CL.loc[3, 'comedy']:.1%} of a cast).</p>

<h2>6. Criticism</h2>
<blockquote>In tragedy, the persons are leaders, heroes, kings; in comedy, humble and private
citizens. &hellip; The differences, then, are three, in persons, subject, and
ending.<cite>Madeleine Doran, <i>Endeavors of Art</i> (1954), p. 107, reporting Diomedes and
Evanthius</cite></blockquote>
<p><b>Prediction.</b> If the persons distinguish the genres, as the grammarians taught, a
play's genre should be predictable from its cast, with kings, leaders and soldiers on the
tragic side and private persons on the comic side. Observed: the cast does predict genre.
Martial kings, statesmen, soldiers, mourners and ghosts mark tragedy; servants, tavern
railers, gulls, companions and wooers mark comedy. Citizens and tradesfolk do not mark comedy.
The persons are one of three differences in Doran's summary, and the other two (subject and
ending) are not in a cast profile, which fits the better result from the play as a whole.</p>

<h2>7. Evidence</h2>
<p>Part 4: four tables and one figure. Profiles for every play:
<a href="rq21_genre_profiles.csv">rq21_genre_profiles.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> genre can be predicted from the cast when it cannot be predicted from a
single character.</li>
<li><b>Qualified:</b> the cast holds a minority of the genre information. The play's general
manner holds much more.</li>
<li><b>Period.</b> Moral plays are early and tragicomedies late, and clusters have dates
(<a href="rq12-birthdates-and-extinctions.html">RQ12</a>). Part of the prediction of those two
genres may be a prediction of date. Comedy and tragedy are both found across the whole period,
and the two-genre result does not depend on this.</li>
<li><b>Genre labels.</b> One label for each play, from the catalogue. Mixed plays are forced
into one class.</li>
<li><b>The model.</b> A linear model on 25 shares. A different model might do better, so the
figures are lower bounds on what a cast can show.</li>
</ul>

<h2>9. Evidence and limits</h2>
{C.strength_table([
    ("Plays, classes and tests fixed before looking", "Yes; the refit check was added afterwards"),
    ("Result above chance", f"Yes: balanced accuracy {bal.mean():.0%} against {null_bal.mean():.0%}, p = {p_bal:.3f}"),
    ("Tested on plays not used to fit", "Yes: cross-validation, repeated"),
    ("Holds for other cluster solutions", "Yes: 10, 25 and 50 clusters"),
    ("Compared with a rival predictor", "Yes: the play's general manner predicts better"),
    ("Engages named criticism", "Yes: Doran, quoted with page"),
], ("strong", "The question has a clear two-part answer that does not depend on the cluster solution: the cast carries genre, and the play as a whole carries more."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq21_genre_from_cast.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Madeleine Doran, <i>Endeavors of Art: A Study of Form in Elizabethan Drama</i>
(Madison: University of Wisconsin Press, 1954), p. 107.</li>
</ul>"""
    C.page(SLUG, "Can a play's genre be read from its cast?", "RQ21", body, "RQ21")


if __name__ == "__main__":
    main()
