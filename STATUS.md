# Project status and handoff

<!-- CURRENT RELEASE -->

## Current release on 10 December 2026

Site v1.16.0 shows the quarto of *Hamlet* printed in 1603 as a play in its own right: its 16 parts of 150 words or more were placed in the existing groups after clustering by `code/add_hamlet_quarto.py` (Map, character pages, cluster pages, Methods, and a section of case study RQ06); the groups were not formed again; see Entry 031 of the provenance log. Site v1.15.0 has a new landing page (the four main pages as filled cards with pictures, and a contact block), no GitHub item in the menu, one footer on every page, and a “Sources and code” section on the Methods page. The landing page no longer links to the presentation; the Case studies page does. The data table is not in the repository, so the menu, footer and stylesheet address of the published pages were written by `code/refresh_site_shell.py`; see Entry 030 of the provenance log.

The site includes the [presentation on the distribution and genealogy of character types](docs/talks/character-types/index.html), with 80 slides and fuller information under each. The earlier presentation on Hamlet’s theatrical genealogy was removed from the site on 2026-12-10. The site presents findings from all 53 studies, including the two GPU controls. Each entry leads with the result and explains how much support it has.

Eight findings are labelled “Well supported”, 23 “Tentative” and 19 “Limited support”. One study is labelled “More data needed” and two are labelled “Interpretation”. The [collection](docs/case-studies/index.html) links to the evidence for each finding. The [provenance log](PROVENANCE_LOG.md) records how the analyses and their presentation have changed.

Heejin decided to retain the DEEP rows for the two Jonson works. The corpus still uses the published 2026-07-07 run. On 8 December 2026 Heejin answered the question on the stored text of the parts with "After the case studies" (Entry 035 of the provenance log); the answer does not approve a corrected run. All case studies are now published, so that decision is due: on 14 December 2026 he was asked whether a plan for a corrected run should be written, and his answer is awaited.

The dated handoff below preserves the original assignment, methods and publication rules. Its counts, work queue and waiting items describe the site before these releases.

## Historical handoff of 8 December 2026

Written 8 December 2026 (UTC), at the state of `main` commit `78d00d27b` (merge of PR 10,
site v1.9.0, PROVENANCE_LOG Entries 001 to 023).

This file is for a person or a Claude session that picks up the work without the earlier
conversations. It is self-contained: read it, then `PROVENANCE_LOG.md` (the binding record),
then `code/README.md` (the pipeline). The top-level `README.md` is out of date (it still
describes the retired UMAP/HDBSCAN method and a stage-01 script name that no longer exists).

The owner of the project is Heejin Kim (he/him). He wants plain English in every reply,
page and log entry: no metaphor, no jokes, no jargon.

---

## 1. Goal

- The project groups the speaking parts of early modern English plays (EEBO-TCP drama,
  1530s to 1640s) by the language of their speeches, and publishes the result as a static
  website (GitHub Pages, built from `docs/` on `main`).
- The current task is a **case study for every research question** (RQ1 to RQ53) of his
  register. Each case study is a page under `docs/case-studies/` made by a script in
  `code/case_studies/`.
- **The case studies are for researchers, not for teaching.** They show how the site can be
  used for research. Heejin will write his own research paper from the strong cases. Each
  page is rated honestly: strong, promising, weak, framing, or not yet testable. Weak and
  untestable questions are reported as such.

## 2. What is published (site v1.9.0)

- Current run: 9,638 parts from 557 plays; 6,466 parts clustered (150 words or more,
  duplicate editions removed); spherical k-means, k = 25, seed 42, silhouette 0.021. All 25
  cluster names are approved by Heejin.
- 37 case studies, RQ1 to RQ37, all merged and live. Tally: 6 strong, 17 promising, 7 weak,
  2 framing, 5 not yet testable.

| RQ | Strand | Rating | Question |
|---|---|---|---|
| RQ1 | A | strong | Discrete archetypes or a continuum? |
| RQ2 | A | strong | Which stage types can be recovered from speech alone? |
| RQ3 | A | promising | Is stockness measurable, and is it lower in canonical characters? |
| RQ4 | A | promising | What organizes the space once length and play are removed? |
| RQ5 | A | framing | Is the prototype model the right account of an archetype? |
| RQ6 | B | strong | Where do landmark characters come from? |
| RQ7 | B | weak | Which characters were prototypes, and which dead ends? |
| RQ8 | B | promising | Do style lineages and function lineages diverge? |
| RQ9 | B | weak | What is the tempo of imitation? |
| RQ10 | B | weak | Which transmission mechanisms leave measurable signatures? |
| RQ11 | B | promising | What does a nearest-ancestor edge measure? |
| RQ12 | C | promising | Do archetypes have birthdates, peaks and extinctions? |
| RQ13 | C | promising | Is there a measurable change near 1600? |
| RQ14 | C | weak | Does inward speech increase over time? |
| RQ15 | C | weak | Does the clown region change when Armin replaces Kemp? |
| RQ16 | C | promising | Do boy companies, indoor playhouses and tragicomedy create new regions? |
| RQ17 | D | promising | Do playwrights have signature portfolios of character types? |
| RQ18 | D | promising | Is Shakespeare's range of characters exceptional? |
| RQ19 | D | weak | Can an actor's line be detected in the parts written for him? |
| RQ20 | D | promising | Do rival companies imitate each other's successful characters? |
| RQ21 | E | strong | Can a play's genre be read from its cast? |
| RQ22 | E | promising | Are tragicomic characters blends of the comic and the tragic? |
| RQ23 | E | promising | Is one blended lead among typical parts the normal cast? |
| RQ24 | E | promising | Do the small parts change with genre, date or playhouse? |
| RQ25 | F | promising | Which claims of 250 years of character criticism survive a quantitative test? |
| RQ26 | F | framing | Can this project be the quantitative wing of the new character criticism? |
| RQ27 | G | promising | Do women's parts form a narrower region, and does it widen? |
| RQ28 | G | strong | Do service relations structure the space more than genre does? |
| RQ29 | G | promising | Where do heroines in male disguise sit? |
| RQ30 | H | weak | What is a defensible typology when cluster structure is weak? |
| RQ31 | H | strong | How should dramatic character be represented computationally? |
| RQ32 | H | not yet testable | How much canon leakage survives name masking? |
| RQ33 | H | promising | How do survival bias and lost plays distort genealogies? |
| RQ34 | I | not yet testable | Do characters change in the course of a play, and is change rare outside Shakespeare? |
| RQ35 | I | not yet testable | When a part changes, is the change gradual or sudden? |
| RQ36 | I | not yet testable | Are female roles built from a sequence of conventional positions? |
| RQ37 | I | not yet testable | Do characters who imitate others resist classification? |

The ratings above are copied from `CASE_STUDIES` in `code/07_generate_site.py`, which is the
source of truth.

Release history of the case studies:

| Work | PR | Log entry | Site version |
|---|---|---|---|
| RQ6 (first case study) | 1 | 011 to 014 | 1.1.0 |
| Batch 1, strand A, RQ1 to RQ5 | 2 | 015 | 1.2.0 |
| Batch 2, strand B, RQ7 to RQ11 | 3 | 016 | 1.3.0 |
| Batch 3, strand C, RQ12 to RQ16 | 4, 5 | 017, 018 | 1.4.1 |
| Batch 4, strands D and E, RQ17 to RQ24 | 6 | 019 | 1.5.0 |
| Batch 5, strands F and G, RQ25 to RQ29 | 7 | 020 | 1.6.0 |
| Batch 6, strand H, RQ30 to RQ33 | 8 | 021 | 1.7.0 |
| Correction of 23 catalogue records (no rating changed) | 9 | 022 | 1.8.0 |
| Batch 7a, strand I, RQ34 to RQ37 | 10 | 023 | 1.9.0 |

## 3. What is in progress

Batch 7 covers strands I to M (RQ34 to RQ53), in four parts:

- **7a, strand I, RQ34 to RQ37: done and published** (all four "not yet testable" until the
  GPU run of section 4.1 is done).
Strand names (from `STRANDS` in `code/07_generate_site.py`): I, change within a play;
J, decorum, labels, and the Wiggins catalogue; K, types, humours, and Character-books in
comedy; L, stage position and self-explanation; M, authorship, sequels, and the play as a
unit.

- **7b, strand J, RQ38 to RQ43: next.** It will be PROVENANCE_LOG Entry 024 and site
  v1.10.0. Nothing of 7b is written yet.
- 7c, strands K and L, RQ44 to RQ48: not started.
- 7d, strand M, RQ49 to RQ53: not started.

The text of RQ34 to RQ53 is in Heejin's register file `Reports and Findings/RESEARCH_QUESTIONS.md`
in his project folder "Clustering Character Archetypes" on his computer (lines 236 to 425 at
the time of writing; strands I to M; next free number RQ54). **It is not in this repository.**
Ask him for the file, or for access to that folder, before starting 7b. Do not change his
file. The register is not always exact about its sources (for RQ26 it said a critic
"explicitly calls for" quantitative work, and he does not): check each source on the page.

Notes already made for 7b to 7d:

- The stored text of parts has three faults (section 4.2). Use `code/case_studies/playorder.py`
  for anything that depends on place in the play. Give every test again without the 461
  parts and 137 texts concerned (`pieces.prefix_check()`), and without the two texts not
  wholly in English (`pieces.other_language()`).
- RQ41 (verse share per part): short lines are often `<p>` in TCP; check this first.
- RQ47 (scene-final speeches): 238 texts have scene divisions; acts in 341 of 557.
- RQ45: compare the EMO character sketches in words with each person's cluster and
  neighbours; do not embed the sketches.
- RQ52: plot summaries are OCR text with garbled names.
- RQ49 and RQ53 can use `playorder.py` (halves by scene attribution; lament pieces).

## 4. Open items waiting on Heejin

### 4.1 Two runs on his GPU server (cannot be done in the cloud)

The embedding model (gte-Qwen2-1.5B-instruct) cannot be run in the cloud environment
(huggingface.co is blocked there) or on his laptop. He runs these from `code/` on his GPU
server, in one session:

```bash
python case_studies/rq32_control_embed.py   # about 11 minutes; writes data/rq32_control_embeddings.npz (about 55 MB)
python case_studies/rq34_piece_embed.py     # writes data/rq34_piece_embeddings.npz (about 200 MB)
```

Both have `--check-only`, which checks the input texts without the model. Set
`CHAR_CLUSTERING_BASE` only if the data folder is not beside `code/`.

Then he copies `data/rq34_piece_embeddings.npz` (and the RQ32 file) into the `data/` folder
of his local clone and of the working copy used for the case studies. Whether either file is
added to the repository is his decision; the RQ34 file is meant to stay local.

After the files are in place:

- RQ32: run `rq32_canon_leakage.py`. Test 4 runs and sets the rating (promising if the check
  passes). Log item 11.
- RQ34 to RQ37: run the four scripts. They set their ratings by their fixed rules. Then
  update the four entries in `CASE_STUDIES` in `code/07_generate_site.py` (the verdict and
  summary are typed there), rebuild RQ26 and stage 07, write a new log entry and raise the
  version. Log item 15.

### 4.2 Decision card: correct the stored text of the parts?

Question put to him on 8 December 2026: "Correct the stored text of the parts now, or after
the case studies?" Options: **After the case studies** (recommended; work goes on with the
present run while waiting), **Plan a corrected run now**, **Leave the corpus as it is**. No
answer yet. Until he answers, go on with 7b on the present run.

The three findings (log Entry 023, items 16 to 18 of section 7):

1. **Play order.** Stage 01 joins a part's text speech prefix by speech prefix, not in play
   order (3,566 of 9,638 parts are in order; of 2,867 parts of 1,000+ words only 301). The
   "Full speech" on character pages and the windows that stage 03 embedded follow the stored
   order. `docs/case-studies/play_order.csv` holds the play order.
2. **Two texts not wholly in English.** A09214 *Pedantius* (Latin comedy; 11 clustered parts)
   and A11911 *Hercules Furens* 1561 (Latin beside English; 6 clustered parts).
3. **Speeches without a speech prefix.** `extract_speeches` in `code/01_build_corpus.py`
   reads `<sp>` elements only; a `<sp>` without `<speaker>` goes to the last prefix read.
   Texts printed in the classical way (Jonson's folios; translations of Terence, Seneca,
   Guarini, Tasso) give the first speech of a scene no prefix. Counted by
   `code/case_studies/check_speech_prefixes.py` (read-only, about 110 s): 508 speeches are
   stored under a part that does not speak them, 511 are in no part; 461 of 6,466 clustered
   parts in 137 texts are concerned. Example: Mosca's soliloquy on the parasite is stored in
   Corvino's part.

Any correction changes part texts, vectors and clusters: it is a new run, not a patch.

### 4.3 Other open items of section 7 of the log

- Item 3 and item 8: older proposals, not approved (second masking round, metadata source
  fixes, consensus clustering, stage-07 pruning of stale pages).
- Item 12 (*Mortimer His Fall* and *The Sad Shepherd*): see section 5; the log still lists it
  as open and should be updated in the next log entry.
- Items 13 and 14: recorded, not corrected (4 texts with an unrelated catalogue entry, 4 with
  a role list that does not fit, 18 other texts without a record, 12 pairs of texts that
  print the same speeches, print year 1640 on 8 texts of Jonson's 1616 *Works*; gender and
  rank tags that the rules get wrong). Any correction needs his approval.
- Item 19 (reproduction to the last digit): the play-adjusted space is computed in 32-bit
  numbers and its seventh significant digit depends on the number of processor threads. A
  rounded value in a data file can flip in its last place between runs. His decision whether
  `common.load` should use one thread or 64-bit numbers. He has been told of this only in the
  log and in the body of PR 10.

## 5. Decisions already made (do not ask again)

- **PROVENANCE_LOG rules (binding, set 7 July 2026):** the project is for peer-reviewed
  publication; no unrecorded editing of any kind; **no metadata change without Heejin's
  explicit approval**; editorial decisions only with an explicit note; every data-affecting
  change is logged, in the same commit where possible. New entries go into
  `PROVENANCE_LOG.md` before the `---` above section 7.
- **Merging:** Heejin merged PR 1 himself and said "I merged it. From now on you do it." This
  is a standing go-ahead to merge one's own finished pull requests in this repository
  (with a merge commit, so that commit ids cited in the log stay in `main`), and then to tell
  him when the Pages deployment has succeeded. The log rules on data and metadata still apply.
- **Catalogue records of 23 texts** (16 with another work's record, 7 with none, in the
  volumes A72473, A04633, A16527): corrected on loading, approved, published in v1.8.0
  (Entry 022). List in `data/catalogue_record_corrections.json`, built by
  `code/build_record_corrections.py`, applied by `utils.apply_record_corrections`. Source
  files and the table file are unchanged. The approval covers these 23 texts only.
- **Jonson texts *Mortimer His Fall* (A72473.21) and *The Sad Shepherd* (A72473.24):** keep
  the DEEP file's rows (decided 8 December 2026). Nothing to change in the data; record the
  decision in the next log entry and close item 12.
- **23 plays with a number in `authors_display`** (Ford 4, Marston 5, Nabbes 5, Chapman 4,
  Shirley 2, Middleton 1, *Gorboduc* twice): **leave the metadata as it is** (Entry 019). Do
  not apply fills and do not ask again. Author studies say so with
  `common.author_gap_note()`.
- Site: "Case studies" link in the top menu; the site follows the system light or dark theme;
  version number shown in the top bar (`SITE_VERSION` in `code/07_generate_site.py`), raised
  with every published change and logged.
- Quotations from plays use the corpus text as it stands (with its errors); quotations from
  criticism are checked on the page of the source.
- Methods page sentence on canonical protagonists reworded as proposed (Entry 021).

## 6. Working rules and methods

### Each batch

1. Commit the rule headers of the new scripts **before** any test is run (rules fixed in
   advance). Analyses added after results are labelled as not fixed in advance, and the page
   says what had been seen.
2. Write one script per RQ in `code/case_studies/` (shared code in `common.py`; strand I code
   in `playorder.py` and `pieces.py`). Every fact on a page must be asserted in its script.
3. Add entries to `CASE_STUDIES` in `code/07_generate_site.py` (keys `strand`, `verdict`;
   strand keys I to M already exist in `STRANDS`).
4. Rebuild RQ26 last: it counts the studies and names every rating, so it changes with every
   batch. Note the change in the log.
5. Write a PROVENANCE_LOG entry, raise `SITE_VERSION` (minor), open a PR, merge it with a
   merge commit, check that the GitHub Actions run "pages build and deployment" succeeded,
   then tell Heejin in one short message.

### Tests

- Parts of one play are not independent: shuffle or resample whole plays (inside decades
  where date matters). For a shuffle inside strata, take the two-sided p on the distance from
  the null mean.
- A p between about 0.02 and 0.10 is near the line; say so. Any figure for one part, or a
  count that rests on random sets, shows a range over several draws.
- A bootstrap of plays with repeats inflates mutual-information measures: use half-samples
  without repeats.
- A result must not depend on the order in which Python reads a set: iterate `sorted()`, and
  check by running with two `PYTHONHASHSEED` values.
- After any rerun, screen every number on every page for crossings of 0.05 and 0.10 and for
  moves by a factor of two.

### Lessons about the measure

1. The unadjusted space has strong hubness: long parts are near everything.
2. The site's clusters make a small distinct group look narrower than it is; compare groups
   at equal numbers.
3. The play-adjusted space removes what the parts of a play share (genre, date, author).
4. The number of followers in the nearest-earlier graph measures how central a part is, not
   imitation.
5. Ranks are not symmetric.
6. Values for one named part are unstable.

### Building and checking

- Full rebuild (about 10 to 22 minutes): stage 07; every `code/case_studies/rq*.py` run from
  that folder; stage 06 (`plotly==6.8.0`, to keep plotly.js 3.6.0). Run RQ1 to RQ29 and RQ34
  to RQ37 two at a time with `OMP_NUM_THREADS=2`; run RQ30 to RQ33 one at a time without
  `OMP_NUM_THREADS`; RQ25 after the others it reads; RQ26 last. Use the same thread setting
  that made the committed data files; if only a last digit of a published csv flips (for
  example `rq23_lead_and_cast.csv`, -0.1023 against -0.1024), restore the published file and
  say so in the log.
- With pandas 3, set `pd.set_option("future.infer_string", False)` before running stage 07 or
  the case studies (needed by `utils.derive_display_columns`).
- Before merging: view every figure in light and dark theme at two widths; diff the text of
  every published page against `main` (expect no change except dated corrections); check
  links. Every study page has at least one figure (RQ26, a summary, has none). State a running
  time on a page only from a measured run.

### Data needed to run the case studies

- In the repository: `data/embeddings.npy` (stage 03 vectors, 9,638 rows), the catalogue
  files, `data/manual_metadata_fills.json`, `data/catalogue_record_corrections.json`.
- **Not in the repository** (in Heejin's local clone, `data/`):
  `data/cluster_xy_table__archetype.csv` (the site's table, read by `common.read_table`;
  written by stages 04 and 05) and `data/embeddings_wholedoc.npy` (whole-document vectors,
  9,638 rows; needed by RQ30 and RQ31). Ask him for both before a full rebuild.
- `code/case_studies/common.py` reproduces the stage-04 space exactly (k-means ARI 1.0 against
  the recorded clusters).

### Corpus facts worth knowing

- Drama of EEBO-TCP, not every surviving play. After de-duplication: 496 plays, 9,862 speaking
  parts = 6,466 clustered + 2,022 short + 1,374 briefest. Parts under 150 words are 34% of
  parts.
- Wiggins catalogue roles matched for 4,781 of 6,466 clustered parts; gender for 3,228.
- Seven First Folio texts have no roles, genre or company (3H6, R3, Troilus, R&J, Merry Wives,
  Hamlet, Othello); their year is an imputed year of first performance (log section 4e).
- Shakespeare: `"Shakespeare, William"` in `C.author_names(s)` gives 38 plays, 677 parts.
- Character pages show the text with names; the embedded text has names masked. About 23,500
  names survive masking (2.8 per 1,000 words); cause and examples in RQ32 and Entry 021.
- The Map's decade menu uses the catalogued (print) year; rosters and case studies use first
  performance.

## 7. Exact next steps

1. Read `PROVENANCE_LOG.md` (at least the standing rules, Entries 019 to 023 and section 7)
   and `code/README.md`.
2. Get from Heejin: his register file `RESEARCH_QUESTIONS.md` (RQ38 to RQ53), and the two
   local data files `cluster_xy_table__archetype.csv` and `embeddings_wholedoc.npy`.
3. Check whether he has answered the decision card on the stored text (section 4.2) and
   whether he has done the GPU runs (section 4.1). If the runs are done, finish RQ32 and
   RQ34 to RQ37 first (one entry, one version).
4. Start batch 7b (strand J, RQ38 to RQ43): commit the rule headers first, then scripts and
   pages, `CASE_STUDIES` entries, RQ26 rebuild, Entry 024 (record also the decision on
   *Mortimer His Fall* and *The Sad Shepherd* and close item 12), `SITE_VERSION` 1.10.0, PR,
   merge, confirm the Pages run, one short message to Heejin.
5. Then 7c (RQ44 to RQ48) and 7d (RQ49 to RQ53) in the same way.
6. When all 53 are done, give Heejin a list of the strong cases for his paper.
