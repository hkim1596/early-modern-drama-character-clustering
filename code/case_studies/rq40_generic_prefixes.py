"""Are characters with generic speech prefixes more typical?

Rules fixed 9 December 2026, before computing or inspecting any of these outcomes.
Earlier studies already report associations with gender, rank and service, and
document the coverage and errors in the catalogue and speech maps. Those results
were known. Use the published 25 clusters and the corrected catalogue joins.
Never treat an unmatched or unclassified role as an observed negative unless
the test explicitly defines the comparison that way. Report coverage, examples
and limitations. Every test is repeated with flagged parts removed, with whole
texts affected by a prefix error removed, and without the two partly non-English
texts. Inference keeps the play together or permutes within it. Random seed is
the RQ number. Figures and tables must distinguish an unavailable estimate from
zero. No source metadata is changed.

Use actual printed prefix spellings in the published speaker map. A strict
positive has an expanded occupational, kinship, social or functional role noun
and optional numerals or modifiers, with no conflicting full prefix. Compare
against speakers bearing an unabbreviated prefix matching a proper character
name. Leave ambiguous and short forms unknown. Within log-word length fifths
and broad genre, subtract cell means from centroid similarity. Compare the two
kinds inside plays (499 shuffles) and report decade shares among classified
parts, using first performance and the play as unit. Report the early/late
difference before/after 1600 and a 95% whole-play bootstrap interval within
each period. Require ten mixed plays. Strong for a positive typicality result
(p < .05) in all samples and a stable nonzero date difference; promising for
the reproducible positive typicality result alone, otherwise weak if testable.
"""

import re

import numpy as np
import pandas as pd

import common as C
import pieces
import role_evidence as R

# Conservative closed vocabularies avoid turning every unfamiliar noun (e.g. "Day")
# into a proper name. The listed spellings are printed below for reproducibility.
ROLE_NOUNS = set(
    """king queen prince princess duke duchess earl count countess lord lady knight
gentleman gentlewoman oldman oldwoman man woman boy girl child father mother son daughter brother
sister uncle aunt husband wife widow nurse maid maiden servant page clown fool parasite vice
porter messenger soldier captain lieutenant corporal sergeant general officer watch watchman
gaoler jailer keeper guard executioner hangman priest friar monk bishop cardinal abbot abbess nun
doctor physician surgeon lawyer judge justice notary scrivener scholar student schoolmaster merchant
citizen tailor carpenter weaver goldsmith shoemaker cobbler smith miller baker butcher farmer
shepherd shepherdess fisherman sailor mariner master mistress host hostess drawer vintner tapster
sheriff bailiff constable usher attendant herald chorus prologue epilogue king's queen's""".split()
)
MODIFIERS = set(
    "a an the one two three first second third fourth fifth old young eldest younger elder little blind poor rich chief great".split()
)
NAMES = set(
    """adam adriana adriano adonis aegisthus aeneas agnes ajax albert alberto alcibiades
alexander alfonso alice ambrose amelia andrew angelica angelo anne annabel anthony antigonus
antonio antony apemantus apollo ariel arthur augustus aumerle balthasar banquo baptista barabas
barnardine bartholomew bassanio beatrice beaumont bellario ben benedick benjamin bernard bertram
bianca borachio brutus caesar caliban calphurnia camillo capulet carlo cassandra cassio cassius
celia ceres charles christopher cicero cinna claudio claudius cleomenes cleopatra cob corbaccio
cordelia coriolanus corvino cranmer cressida cupid dapper david demetrius desdemona diana diego
diomedes dion dionysius dogberry dorcas dorinda dorothea dorothy edgar edmund edward eleanor
elizabeth emilia escales escalus fabian face falstaff faustus ferdinand ferneze feste florence
florizel ford fortinbras francis francisco frederick gabriel george gerald gertrude goneril
gonzalo gratiano gregory guido hamlet harry hector hecuba helen helena helenus henry hercules
hermione hermia hieronimo hipolito hipolita horace horatio hubert hugh humphrey iago isabella
isabel isis jack jacob jacques jaques james jane jasper jennet jessica joan john joseph judas
judith julia juliet julius juno jupiter kate katharine katherine laertes lance launce lauretta
lavinia lear leonardo leonato leontes lorenzo lucas lucentio lucian luciana lucifer lucio lucius
lucy lucrece macbeth macduff madge malcolm malvolio margaret maria mariana marine marina
martha martino mary matthew maurice mercutio michael miranda morose mosca nerissa nicholas
olivia oliver ophelia orlando orsino osric oswald othello paris paul paulina pedro penelope
perdita pericles peter petruchio philaster philip philo phoebe pompey polonius portia prospero
proteus puck pyramus raphael regan reynaldo richard robert roderigo roland romeo rosa rosalind
rosaline rose rosencrantz samson samuel sebastian silvia simon solomon stephen stephano susan
tamora tarquin terence thersites theseus thisbe thomas timon titania titus tobias toby tom
touchstone troilus tucca tybalt ulysses valentine venus vincent vincentio vindice viola
virgilia virginia voltaire volpone wagner walter william winifred wolsey york zachary""".split()
)
SPELL = {
    "iohn": "john",
    "iames": "james",
    "iustice": "justice",
    "iudge": "judge",
    "seruant": "servant",
    "souldier": "soldier",
    "souldiour": "soldier",
    "queene": "queen",
    "kinge": "king",
    "clowne": "clown",
    "frier": "friar",
    "nourse": "nurse",
    "iuno": "juno",
    "iupiter": "jupiter",
    "uolpone": "volpone",
}


def words(s):
    return [SPELL.get(w, w) for w in re.findall(r"[a-z]+|[0-9]+", str(s).lower().replace("ſ", "s"))]


def prefix_kind(raw, name):
    canon = set(words(name))
    found = set()
    for form in str(raw).split(" | "):
        tokens = [w for w in words(form) if not w.isdigit() and w not in MODIFIERS]
        if not tokens:
            continue
        if len(tokens) == 1 and tokens[0] in ROLE_NOUNS and (tokens[0] != "nun" or "nun" in canon):
            found.add("role noun")
        elif set(tokens) & canon & NAMES and set(tokens) <= canon | ROLE_NOUNS:
            found.add("proper name")
        elif not form.rstrip().endswith(".") and any(len(w) >= 4 for w in tokens):
            # A distinct expanded prefix of unknown meaning makes the part ambiguous.
            found.add("other")
    return found.pop() if len(found) == 1 and "other" not in found else None


def main():
    t, _, _ = R.corpus()
    t = t.copy()
    t["kind"] = [prefix_kind(r, n) for r, n in zip(t.raw_names, t.normalized_name)]
    t["genre_group"] = t.genre.map(C.genre_class)
    rows, dates = [], []
    for sample, d in R.samples(t).items():
        q = d.dropna(subset=["kind"]).copy()
        q["length fifth"] = pd.qcut(np.log(q.n_words), 5, labels=False, duplicates="drop")
        q["adjusted"] = q.centroid_sim - q.groupby(
            ["length fifth", "genre_group"], dropna=False
        ).centroid_sim.transform("mean")
        res = pieces.within_play_test(q.adjusted, q.kind == "role noun", q.TCP, 499, 40)
        dated = q.dropna(subset=["perf"]).assign(role=lambda g: g.kind == "role noun")
        plays = dated.groupby(["TCP", "decade", "perf"], as_index=False).role.mean()
        rng = np.random.default_rng(40)
        early = plays[plays.perf < 1600].role.to_numpy()
        late = plays[plays.perf >= 1600].role.to_numpy()
        change = late.mean() - early.mean()
        boot = np.array(
            [rng.choice(late, len(late)).mean() - rng.choice(early, len(early)).mean() for _ in range(1000)]
        )
        lo, hi = np.quantile(boot, [0.025, 0.975])
        rows.append(
            {
                "Sample": sample,
                "Role nouns": int((q.kind == "role noun").sum()),
                "Proper names": int((q.kind == "proper name").sum()),
                "Unknown": len(d) - len(q),
                "Mixed plays": res["plays"],
                "Fit gap": res["diff"],
                "p": res["p"],
                "Early plays": len(early),
                "Late plays": len(late),
                "Date gap": change,
                "Date low": lo,
                "Date high": hi,
            }
        )
        for decade, g in plays.groupby("decade"):
            dates.append(
                {"Sample": sample, "Decade": int(decade), "Plays": len(g), "Mean share": g.role.mean()}
            )
    data = pd.DataFrame(rows)
    date_data = pd.DataFrame(dates)
    pos = ((data["Fit gap"] > 0) & (data.p < 0.05) & (data["Mixed plays"] >= 10)).all()
    stable = (data["Date low"] > 0).all() or (data["Date high"] < 0).all()
    rating = (
        "not yet testable"
        if data.iloc[0]["Mixed plays"] < 10
        else "strong"
        if pos and stable
        else "promising"
        if pos
        else "weak"
    )
    main_row = data.iloc[0]
    finding = f"In {main_row['Mixed plays']} plays with both kinds of prefix, the adjusted difference in typicality (role noun minus proper name) is {main_row['Fit gap']:+.3f}."
    chosen = date_data[date_data.Sample == "All eligible parts"]
    fig = C.bars_svg([str(v) for v in chosen.Decade], chosen["Mean share"].tolist(), left=105)
    examples = []
    for k in ("role noun", "proper name"):
        d = t[t.kind == k].sort_values("character_id")
        r = d.iloc[len(d) // 2]
        examples.append(
            R.example(t, r, f"Classified as {k}. Printed forms in the speaker map: {r.raw_names}.")
        )
    examples.insert(
        0,
        R.speech_example(
            t,
            "A06343::BELLARIO",
            "The cunning of a boy hardened in lies:",
            "Philaster’s disguised page answers the prince’s suspicion by naming the part that the prefix BOY assigns. The speaker map also contains BEL.; under the rule an abbreviation alone supplies no personal name.",
        ),
    )
    examples.append(
        "<p><b>Classification check.</b> After the first run, a messenger’s Latin abbreviation Nun. (Nuntius) exposed a false positive. Nun is now accepted only for a part also identified as a nun; every test was repeated.</p>"
    )
    R.finish(
        40,
        "rq40-generic-prefixes",
        "Are characters with generic speech prefixes more typical?",
        (rating, finding),
        "Jeffrey Masten reads Viola’s name as “an effect of print” and follows the first quarto of <i>Philaster</i>, where "
        "Bellario speaks under the prefix BOY until the last act (“Editing Boys,” pp. 113, 124). An edition’s printed label can change what its reader knows.",
        "We compare unambiguous full role nouns with parts whose printed prefix contains a listed personal name also found in their normalized name. "
        "Abbreviations alone do not identify a part. The fixed vocabulary in the script deliberately leaves many parts unknown. After subtracting the "
        "average fit in the same length fifth and genre, the kinds are compared within plays in 499 deals. Each dated play contributes its own noun share. "
        "The date gap is the mean from 1600 onward minus the earlier mean; intervals resample plays inside period.",
        "<p>Mean role-noun share among the classified parts of each play, grouped by first-performance decade.</p>"
        + fig,
        R.frame(data, list(data.columns))
        + "<h3>Plays behind each decade</h3>"
        + R.frame(chosen, ["Decade", "Plays", "Mean share"]),
        "".join(examples),
        "Conclusions concern the two identifiable groups. Edition-specific prefix abbreviations and collective or changing labels limit coverage.",
        pd.concat(
            [data.assign(Analysis="typicality and period"), date_data.assign(Analysis="decade")],
            ignore_index=True,
        ),
        [
            (
                "Typicality",
                f"Primary p = {main_row.p:.3f}; {main_row['Unknown']} parts could not be assigned to either group.",
            ),
            (
                "Change over time",
                "The interval for the change excludes zero in all samples."
                if stable
                else "The date difference is sensitive to the exclusion of entire texts.",
            ),
            ("Tested population", "Only identifiable full role nouns and names in the declared vocabulary."),
        ],
    )


if __name__ == "__main__":
    main()
