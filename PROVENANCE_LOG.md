# PROVENANCE LOG — early-modern-drama-character-clustering

**Standing rules (set by Heejin, 2026-07-07 — binding on all future work):**

1. This project is for peer-reviewed publication. **No unrecorded editing of any kind.**
2. **No metadata change without Heejin's explicit approval.**
3. Editorial decisions (e.g. New Oxford Shakespeare canonical choices) may be adopted
   **only with an explicit note — never silently.**
4. Every data-affecting change is logged in this file, in the same commit as the change
   where possible.

---

## Entry 001 — retrospective record of assistant sessions, 2026-07-06 and 2026-07-07

Written 2026-07-07 by the assistant (Claude) at Heejin's request, covering everything
changed in the two working sessions after the June corpus update (`ce225d6`). One item
in §4e was made **without approval** and awaits a decision.

### 1. Session summary

Diagnosed and fixed a document-length confound in the character embeddings (whole-document
embeddings → 1,024-token chunked mean-pooled embeddings, re-embedded on the GPU server);
replaced the UMAP→HDBSCAN clustering (stage 04) with leave-one-out play centering +
spherical k-means; rebuilt stages 05–07 and the GitHub Pages site around the new typology;
added cast-confirmed edition deduplication applied at clustering time only; added
New Oxford Shakespeare canonical-edition overrides at Heejin's request.

### 2. Commit register (all pushed to `origin/main`)

Assistant commits unless marked [Heejin].

| commit | date | content |
|---|---|---|
| `73777bc` | 07-06 | Pipeline rewrite. 03: chunked embedding (1,024-token windows, token-weighted mean-pool; legacy whole-doc mode kept via `EMBED_CHUNK_TOKENS=None`; MPS fp16 + batch cap). 04: replaces UMAP→HDBSCAN presets with LOO play centering → linear length deflation → ≥150-word filter → spherical k-means (k=25) + k-sweep. 05–07: consume `config.CLUSTER_TABLES` instead of `PRESETS`. config: `PRESETS` removed; new knobs. |
| `2c9ac1d` | 07-06 | **Data:** `data/embeddings.npy` + `embeddings_metadata.json` replaced with the chunked re-embed (server GPU run, 15,734 chunks / 9,638 characters, 5 m 15 s). Whole-document originals preserved locally (untracked) as `data/embeddings_wholedoc.npy` + `embeddings_wholedoc_metadata.json`. |
| `6bde758…b48cf32` | 07-06 | Site regeneration #1 (7 commits): June HDBSCAN pages purged (36 cluster pages, 4,774 character pages, 3 preset maps), 25 new cluster pages + 7,339 character pages + archetype map; `utils.derive_display_columns()` introduced (§4a); landing page cards fixed. |
| `a4d113f…2a141f2` | 07-06 | Evidence pages v2 (7 commits): clean titles (§4a), curated archetype names (`data/cluster_names__archetype.json`), register keywords (§4c), chronological rosters with typicality, landmarks, per-cluster-trace map with working legend; fixed a long-standing bug that silently dropped all string metadata rows from character pages. |
| `66167e2` | 07-06 | Facet-split multi-valued filters: map dropdowns and cluster-page counts built from atomic facets of ';'-joined fields (§4a). |
| `a5c6fda` | 07-06 | Facet audit: "(?)" removed anywhere; ", trans./rev." author credits merged; pure-digit facets dropped; Company menu added. |
| `d1700d7` | 07-07 | Edition dedup **v1** (`work_id`/title grouping) in stages 02 + 04. Superseded — see §4b; the 02 half was later reverted (`7eae3f0`). |
| `3e6ae08…091aa09` | 07-07 | Re-cluster under dedup v1 + site regeneration (7,103 characters — the "(7,103 chars)" in this commit message is accurate **only for this chain**). |
| `e98674a` | 07-07 | Edition dedup **v2, cast-confirmed** after v1 was found to over-merge (§4b). |
| `80d5aa7…66fdea3` | 07-07 | Re-cluster under dedup v2 (6,453 characters) + site regeneration. ⚠ Commit message wrongly says "(7,103 chars)" — stale hard-coded message in the assistant's push script. |
| `7eae3f0` | 07-07 | Dedup made **clustering-time only** (stage-02 filter reverted — all editions now stay through table-building and embedding); `data/canonical_editions.json` added (§4d); stage 04 writes the inclusion/exclusion record `data/edition_dedup__<name>.csv`; **year imputation for undated canonical texts added — see §4e (unapproved)**. |
| `5e97fdc` | 07-07 | One-line dtype fix for the §4e year fill. |
| `5e5da07…f31dcfc` | 07-07 | [Heejin] Re-cluster with NOS overrides (6,467 characters) + cluster names re-curated by Heejin + site regeneration, pushed from her Mac using the assistant's push script. ⚠ Same stale "(7,103 chars)" message; actual run is 6,467. |

### 3. Data-file changes (beyond the commits above)

- **Replaced:** `data/embeddings.npy`, `data/embeddings_metadata.json` (chunked re-embed; `2c9ac1d`). Backup of the whole-document versions kept locally, untracked.
- **Regenerated repeatedly by pipeline stages:** `data/cluster_xy_table__archetype.csv` (git-ignored), `cluster_labels__`, `cluster_profiles__`, `cluster_summary__`, `cluster_k_sweep__archetype.*`.
- **Added:** `data/cluster_names__archetype.json` (curated names; current content by Heejin), `data/canonical_editions.json` (§4d), `data/edition_dedup__archetype.csv` (§4b record; regenerated by every stage-04 run).
- **Deleted (2026-07-06, obsolete HDBSCAN-era outputs, all regenerable):** `cluster_xy_table__{baseline,tuned_less_outliers,tuned_stricter}.csv`, `reduced_{2d,5d}__*.npy`, `clusters_hdbscan__*.npy`, `preset_summary.csv` (~495 MB), `code/__pycache__`, and the June site pages listed in the `b48cf32` chain.
- **Not modified at any point:** `data/character_documents.csv` (and .gz), `character_table_{original,modern}.csv`, `metadata.xlsx`, all raw JSON/XML corpora. The only source-adjacent change is the stage-02 code path (dedup filter added in `d1700d7`, **reverted** in `7eae3f0`; stage 02 was never actually re-run, so `character_documents.csv` on disk was never affected).

### 4. Editorial and metadata decisions

#### 4a. Display-layer transformations (presentation only — no stored data altered)

Applied at page/map build time by `utils.derive_display_columns()` / `utils.split_facets()`:

- **Play title:** use DEEP catalogue title (`item_title`, fallback `title.1`); else the raw title-page transcription with trailing TCP damage-glyph tokens stripped; else the TCP id. Raw transcription preserved in a `title_raw` column in memory; source columns untouched.
- **Author:** `authors_display` → `title_page_author` → `Author`; pure-digit junk values (e.g. "548") treated as missing; for *facet counts and filters only*: ";"-split, "(?)" markers removed, ", trans./rev./attrib." credits merged into the base author.
- **Genre / play type / company / theater facets:** ";"-split into atomic facets; "(?)" removed anywhere; "(on tour)"/"(in London)" qualifiers dropped; "(first)/(second)" identity qualifiers kept; pure-digit facets dropped.
- **Year (display):** bracketed catalogue dates ("[1544?]") parsed to their 4-digit year for sorting/display; `Date_Decade` derived from it.

#### 4b. Clustering-scope decisions (who is excluded from clustering; nothing deleted)

- `MIN_WORDS_CLUSTER = 150`: characters under 150 spoken words are not clustered (cluster = −1). Rationale: no stable stylistic signature; measured outlier rates were flat across length bands.
- **Edition dedup — v1 (`d1700d7`, superseded):** grouped by `work_id`, else title+author. **Found to over-merge:** the catalogue's `work_id` lumps distinct plays (four different Chapman comedies under one id; the "Antonio and Mellida ×5" group mixed part 1, its sequel, and reprints). Runs published under v1 (chain ending `091aa09`) therefore wrongly excluded some real plays; corrected in v2 the same day.
- **Edition dedup — v2/v3 (`e98674a`, `7eae3f0`, current):** every merge cast-confirmed by distinctive-name Jaccard (names in ≤15 plays): title+author equality (J ≥ 0.25); `work_id` only with same title or J ≥ 0.55; metadata-bare Folio/collection items by cast match (J ≥ 0.55; guarded fallbacks J ≥ 0.45 + margin, and sole-match ≥ 8 shared names for heavily divergent versions like Q1 Hamlet); near-identical casts under different titles (J ≥ 0.75 — catches catalogue mislabels: Jonson Works items with shifted titles, crossed item numbering in the two Alexander volumes). Verified: sequels (1H4/2H4, Promos 1/2), source plays (*Troublesome Reign* vs *King John*), and prequels (*1 Jeronimo*) all stay separate.
- **Recording:** since `7eae3f0`, every stage-04 run writes `data/edition_dedup__<name>.csv` — one row per edition of every multi-edition group: TCP, title, year, words, characters, included y/n, selection policy, kept edition. Current run: 59 works, 61 excluded editions, 872 excluded characters ≥150 words.
- **Default canonical choice:** earliest dated edition; ties by fullest transcription, then TCP id. Overridden per work by §4d.

#### 4c. Labeling pipeline (c-TF-IDF "distinguishing words")

Computed on the masked, spelling-modernized text (`speech_text_embedding` column — the same text the clustering uses), with: mask placeholders stopworded (someone / that place / foreign / the god); Latin and dialect function-word stoplists; a data-driven character-name blocklist (name tokens appearing in ≤4 plays' casts, plus 5-prefix i/j–u/v variant blocking). Some variant-spelled names still leak (e.g. "mephastophilis"); the systematic fix (stage-02 masking round 2 against cast lists) is proposed, not implemented.

#### 4d. Canonical editions — New Oxford Shakespeare (requested by Heejin 2026-07-07)

`data/canonical_editions.json` forces the kept edition per work, per Heejin's instruction
that NOS *Modern Critical Edition* choices are canonical for Shakespeare. Seeded by the
assistant as follows — **explicit note, per the standing rule**:

- Folio kept over a surviving "bad" quarto/octavo (the MCE base text or its nearest corpus witness): **Hamlet** (F over Q1 1603), **Romeo and Juliet** (F over Q1 1597), **Merry Wives** (F over Q 1602), **3 Henry VI** (F over O 1595).
- Two-text plays where the assistant's NOS reading should be **confirmed against the edition** (flagged `confirm: true` in the file): **King Lear** (F kept), **Othello** (F kept), **Richard III** (Q1 1597 kept), **Troilus and Cressida** (Q 1609 kept).

#### 4e. ⚠ UNAPPROVED — year imputation for undated canonical texts (`7eae3f0` + `5e97fdc`)

The Folio texts chosen in §4d carry no print year in the corpus metadata. To keep the
site's chronological rosters meaningful, the assistant added first-performance years from
`canonical_editions.json` into the `year` column **of the derived clustering table only**
(`cluster_xy_table__archetype.csv`) for those kept editions:

| TCP | work | imputed year |
|---|---|---|
| A11954.32 | Hamlet (F) | 1601 |
| A11954.28 | Romeo and Juliet (F) | 1595 |
| A11954.3 | Merry Wives (F) | 1597 |
| A11954.22 | 3 Henry VI (F) | 1591 |
| A11954.33 | King Lear (F) | 1606 |
| A11954.34 | Othello (F) | 1604 |

This conflates a print-year column with performance dating and was **not explicitly
approved** when introduced. `data/character_documents.csv` (the source) is untouched.

**RESOLVED 2026-07-07 — Heejin: "Keep, with explicit note."** The six imputed values
stay in the derived clustering table, documented here and in
`data/canonical_editions.json` as first-performance dating for undated Folio texts.
Optionally, site pages may mark these as "(perf.)" — not yet implemented; requires
separate approval.

### 5. Server actions (GPU server, khj container)

Chunked re-embed (07-06, GPU 1, 5 m 15 s; produced `2c9ac1d` data). Stage-04 runs on
07-07 producing the v1 (7,103), v2 (6,453) and NOS (6,467) tables, each pulled back by
SFTP with checksum verification. Residue on the server: `run04*.log`, `embed_chunked.log`,
`data/character_documents_audit.md.local` (renamed backup), regenerated stage-04 outputs.
No source data modified on the server.

### 6. Known record inaccuracies (cannot be fixed without history rewrite)

- Commit messages of `66fdea3` and `f31dcfc` say "7,103 chars"; the actual runs are
  6,453 and 6,467 respectively (stale hard-coded message in the assistant's batch-push
  script). The script should take the message as a parameter in future.
- The interpretive documents `Cluster_Analysis_2026-07-06.md` and
  `Archetype_Findings_2026-07-06.md` (project folder, outside the repo) describe the
  pre-dedup 7,339-character partition; both carry headers saying so.

---

## Entry 002 — 2026-07-07: canonical editions verified against the NOS Modern Critical Edition

Heejin placed her copy of *The New Oxford Shakespeare: Modern Critical Edition* (Taylor,
Bourus, Egan, Jowett eds.) in `References/`. The assistant extracted each play's "Text"
headnote and compared it with `data/canonical_editions.json`. Findings, with MCE quotes:

- **Verified correct (Folio-based per MCE):** Othello ("Based on the 1623 Folio… For the
  1622 text, see Alternative Versions"), Merry Wives ("The longer text edited here was
  first published in 1623"), 3 Henry VI ("Based on the 1623 Folio… the shorter,
  significantly different 1595 text" in Alternative Versions).
- **Corrected (previous assistant guesses were wrong):**
  - *King Lear* → **Q1 1608** kept (A11978): "based on the First Quarto of 1608, which
    gives the longest early text"; the Folio text is in Alternative Versions. The earlier
    Folio choice and its imputed year 1606 are withdrawn (Q1 is dated).
  - *Richard III* → **Folio** kept (A11954.23): "Based on the 1623 Folio"; Q 1597 is in
    Alternative Versions. Performance year 1592 imputed (NOS "Best guess 1592").
  - *Troilus and Cressida* → **Folio** kept (A11954.25): "based on the 1623 Folio"; the
    1609 edition is in Alternative Versions. Performance year 1602 imputed.
- **Nearest-witness inferences (MCE base absent from corpus), approved by Heejin:**
  Hamlet (MCE base Q2 1604–5; Q1 1603 and F both "Alternative Versions" — F kept as
  nearest witness) and Romeo and Juliet (MCE base Q2 1599; F kept, Q1 1597 short text).
- Consistent without overrides: Richard II, 1 Henry IV, 2 Henry IV (all Q-based per MCE;
  quartos already kept by the earliest-dated default).

Approvals (Heejin, 2026-07-07): apply all three corrections; keep Folio + explicit
inference note for Hamlet/Romeo; extend the approved performance-year convention to the
two newly kept Folio texts (R3 1592, Troilus 1602); re-run stages 04–07 now. Cluster ids
reshuffle on the re-run; Heejin's curated cluster names will be remapped by member
overlap and flagged for her review.

**Result (same day, commits `2ce3c7d` + `08a2b04`):** re-clustered with the verified
canon — 6,466 characters (59 works / 61 duplicate editions excluded; full record in
`data/edition_dedup__archetype.csv`, silhouette 0.021). The refit reorganized the
partition substantially; only 11 of Heejin's 25 cluster names could be transferred with
member-overlap ≥ 0.46 (transfer shares recorded in `cluster_names__archetype.json`).
The other 14 clusters (2, 3, 4, 9, 10, 11, 12, 14, 16, 18, 19, 21, 22, 23) carry
c-TF-IDF fallback labels on the site and **await Heejin's naming** against
`data/cluster_profiles__archetype.md`. No names were guessed. The batch-push script now
takes its commit message as a parameter (stale-message defect in §6 fixed).

---

## Entry 003 — 2026-07-07: full data verification (read-only; nothing changed)

Requested by Heejin after adding the original source files `data/DEEP_data.csv`,
`data/TCP.csv`, and `data/british_drama_matched_manual.xlsx` (collection volumes split
into per-play dotted TCPs manually by Heejin). Every check below was performed
read-only; **no data, metadata, or site file was modified**. This entry is the citable
verification record.

### Checks — all PASS

| # | check | result |
|---|---|---|
| 1 | Corpus coverage against `TCP.csv` (61,315 texts) | **PASS** — all 411 undotted corpus TCPs present; all 146 manually split dotted items have their parent volume present (33 collection volumes; largest: First Folio A11954 ×36, Jonson Works A72473 ×24 and A04632 ×21, Seneca *Tenne Tragedies* A11909 ×10) |
| 2 | Pipeline metadata against `DEEP_data.csv` (1,921 records) | **PASS** — 448/557 corpus plays carry a deep_id; all 448 resolve to a DEEP record (5 apparent misses were a float-formatting artifact, see F2); `item_title` and `year_int` are **100% identical** to DEEP on all matched plays |
| 3 | Manual match file coverage | **PASS** — 448/557 corpus plays present in `british_drama_matched_manual.xlsx`; the 109 absent plays are exactly the known metadata-bare set (mostly collection items) |
| 4 | `character_documents.csv` integrity | **PASS** — 9,638 rows; `character_id` unique; 557 plays; masked embedding text present for all rows; `n_words` > 0 everywhere; `mask_rate` ∈ [0,1] |
| 5 | `embeddings.npy` | **PASS** — shape (9,638 × 1,536) aligned with documents; no NaNs; all vectors L2-normalized; metadata records `mode: chunked`, 15,734 chunks |
| 6 | `cluster_xy_table__archetype.csv` | **PASS** — 9,638 rows in **identical order** to documents; clusters ∈ {−1…24}; 6,466 clustered / 3,172 not; x/y and `centroid_sim` present for exactly the clustered rows; `centroid_sim` ∈ [−1,1]; matches `cluster_summary__archetype.json` |
| 7 | Year imputations (approved, Entries 001–002) | **PASS** — imputed print-year values exist for **exactly** the seven kept Folio texts (3H6 1591, R3 1592, Wiv 1597, Romeo 1595, Hamlet 1601, Troilus 1602, Othello 1604; 181 character rows); no other undated row was touched; Lear correctly carries its real Q1 date 1608 |
| 8 | `edition_dedup__archetype.csv` record | **PASS** — 120 edition rows, 59 groups, exactly one included edition per group; all 61 excluded editions' 1,150 character rows have cluster = −1; the 8 canonical-override groups match `canonical_editions.json` |
| 9 | Labels / names / k-sweep | **PASS** — 26 label rows (−1…24); names json = 11 transferred names (Heejin's curation), 14 awaiting; k-sweep 9 rows |
| 10 | Site consistency | **PASS with finding F6** — 25 cluster pages; evidence lede says 6,466; but 7,339 character pages exist (see F6) |

### Findings (documented, NOT acted upon — each needs approval before any change)

- **F1.** `DEEP_data.csv` contains 69 ragged records (100 fields vs 99 in the header).
  Reference-file quality issue only; the pipeline's DEEP-derived values were verified
  100% identical to correctly parsed DEEP records.
- **F2.** `deep_id` is stored as a float in the pipeline metadata, so trailing zeros
  collapse ("5076.20" → "5076.2"; likewise 5081.10/.20/.30, 5124.20). All five such ids
  were verified to match the intended DEEP records (titles identical). Cosmetic;
  recommendation: store deep_id as a string at the next metadata rebuild.
- **F3.** **Alexander's two collection volumes (A16527 = *Monarchic Tragedies*;
  A16564 = *Recreations with the Muses*, 1637) have internally inconsistent item titles.**
  Cast evidence: A16527.1 (titled "The Alexandraean Tragedy", deep 5061.01) has a
  near-identical cast to A16564.1 (titled "Croesus", deep 5106.01), J = 0.91; the
  dedup's cast-based grouping merged them (and the .2/.3/.4 pairs) regardless of titles,
  so **clustering is unaffected**, but the title metadata of these 8 dotted TCPs is
  unreliable. DEEP's own export for 5061 lists two "Alexandraean Tragedy" items
  (Greg 260a(i)/(ii)) and no Croesus/Darius items, suggesting the source of confusion.
  → Flagged for Heejin's manual review of the A16527.x / A16564.x item assignments.
- **F4.** `british_drama_matched_manual.xlsx` has 467 rows but 455 unique TCPs
  (12 TCPs appear in multiple rows — presumably multi-work volumes). No action.
- **F5.** 109 corpus plays (19.6%) have no DEEP/manual-match metadata (titles fall back
  to TCP ids on the site) — the known metadata gap; enrichment would be a data change
  requiring approval.
- **F6.** `docs/characters/` contains **873 orphan pages** — stale pages generated for
  characters clustered in earlier, larger runs (7,339-character era) that are no longer
  clustered. They are not linked from any current page but remain reachable by direct
  URL with outdated cluster assignments. Deleting them is a site change awaiting
  approval. → **RESOLVED same day: Heejin approved deletion.** All 873 files removed;
  `docs/characters/` verified to contain exactly the 6,466 pages of the current
  partition (file set identical to the clustered character ids). The deleting commit's
  file list is the complete record of what was removed. Note: stage 07 does not prune
  stale pages automatically — adding that is a code change awaiting approval (§7).

---

## Entry 004 — 2026-07-10: names for the remaining 14 clusters (assistant-proposed at Heejin's request)

Heejin requested: "Give appropriate cluster names." The 14 clusters left unnamed after
the Entry-002 re-clustering (fallback c-TF-IDF labels) were named by the assistant from
recorded evidence — top and distinctive speaker names, c-TF-IDF register keywords, and
highest-typicality members — with the evidence stored per entry in
`data/cluster_names__archetype.json` (field `proposed`). Two names adapt Heejin's earlier
curation where the reading clearly matched ("Allegory, Nature & pageant voices";
"Law & judgment"). The 11 previously transferred names are unchanged. Stages 05–07
regenerated; site pushed (commit `7d2f33b`). These 14 names remain open to Heejin's
revision like any curation.

| id | name (proposed) | id | name (proposed) |
|---|---|---|---|
| 2 | Allegory, Nature & pageant voices | 14 | Law & judgment |
| 3 | Citizens, tradesfolk & neighbors | 16 | Errand servants & brief parts |
| 4 | Constant hearts & virtuous ladies | 18 | Chronicle statesmen & prelates |
| 9 | Boon companions & bluff banter | 19 | Grieving nobles & tragicomic sufferers |
| 10 | Mourners, mothers & doleful voices | 21 | Old fathers & plain counsel |
| 11 | Tosspots & tavern railers | 22 | Ghosts, curses & horror voices |
| 12 | Wooers, gallants & courtly love-talk | 23 | Gulls, fops & laughing-stocks |

---

## Entry 005 — 2026-07-10: manual metadata fills for TCP-titled plays + F3 resolution

Heejin: "I am seeing plays whose titles are TCP numbers. Can we fix them? … Let us figure
out here one by one." Of the 109 metadata-bare plays (F5), 58 are visible on the site.
All 58 received titles, with evidence, reviewed and **approved by Heejin as a batch
(Groups A–D)**; stored in `data/manual_metadata_fills.json` (evidence per entry) and
applied at page/map build time by `utils.derive_display_columns` — **display layer only;
no source file was modified**.

- **Group A (29):** undotted plays titled from their own title pages in `TCP.csv`
  (modern short titles proposed by the assistant; raw transcription kept as evidence).
  Includes *Ane Satyre of the Thrie Estaitis*, *The Antipodes*, *The Broken Heart*,
  *Aglaura*, *Everyman*, *The Cid*, Heywood interludes, and Caroline plays by
  Glapthorne, Nabbes, Lower, Berkeley, Freeman, Harding, Suckling, Shirley.
- **Group B (7):** the NOS-verified canonical Folio texts (Hamlet, Romeo, Wiv, 3H6, R3,
  Troilus, Othello) titled from their dedup groups.
- **Group C (22):** collection items identified by cast (unambiguous character sets):
  Jonson 1616/1631/1641 Works items (Every Man In (F), The Devil Is an Ass, The Magnetic
  Lady, eight masques/entertainments), Seneca *Medea* and *Hercules Oetaeus* (Tenne
  Tragedies), Alexander's *Julius Caesar*, *2 Troublesome Reign*, Medwall's *Nature*,
  *Of Gentleness and Nobility* 1–2. Years = parent-volume print years.
- **Group D (3) — F3 RESOLVED:** cast evidence + the 1607 title-page order
  ("Crœsus, Darius, The Alexandræan, Iulius Cæsar") establish that A16527.1 is
  **Croesus** (was mislabeled "Alexandraean") and A16527.3 is **The Alexandraean
  Tragedy** (was "Julius Caesar"; cast = Eumenes, Seleucus, Ghost of Alexander); and in
  Jonson's 1631 volume A04633.3 is **The Staple of News** (was "The Devil Is an Ass";
  cast = Pennyboy, Lickfinger). Corrections applied in the fills file (display layer);
  the underlying `item_title` columns remain as-is in source files.
- Also noted: A04632.10 / A04637.1 are the same work (the 1604 King's Entertainment) in
  two printings — too few distinctive names for the cast-dedup to merge automatically;
  left as two entries, flagged for a possible future dedup decision.
- Remaining bare plays: 51, none visible on the site (excluded duplicates or
  below-threshold only).

Site regenerated (map + all pages); pushed with the fills file and this entry.

---

## Entry 006 — 2026-07-10: Tier-1 evidence-page update (approved)

Heejin approved implementation of Tier 1 (items 1.1–1.7) of
`Evidence_Pages_Update_Proposal_2026-07-10.md` (project root): "I approve Tier 1 in one
05/07 pass (1.1–1.7)." Implemented by the assistant the same day. **Only
`code/07_generate_site.py` needed changes** (05 required none — curated fields are read
directly from the names JSON at page-build time). No source data file was modified; the
names JSON gained one documentation key (below). Character pages are untouched by any of
this (their template did not change); a `--no-characters` flag was added to stage 07 so a
cluster-page-only regeneration is possible without rewriting 6,466 unchanged files.

What the regenerated cluster pages + master index now show:

1. **Reading-guidance banner (1.1)** on all 25 cluster pages + index: partition identity
   ("2026-07-07 NOS-verified run", k/seed/n and silhouette read from
   `cluster_summary__archetype.json`) and the continuum framing (RQ1/RQ30). Seed-to-seed
   ARI 0.29 (0.26–0.35) is quoted from Clustering_Results_Report_2026-07-08 (it is not in
   any data file) — noted in a code comment; re-measure after any re-cluster.
2. **Name-status badges (1.2)**: the 14 assistant-proposed names (Entry 004) render
   "name proposed — pending curation" (tooltip = the recorded evidence); the index carries
   a matching marker + legend. Removing/replacing the `proposed` field clears the badge.
3. **Historical profile (1.3)**, promoted out of `<details>`: paired 5-year-bin share
   bars (cluster vs corpus), median / pre-1590 / post-1625 with ×lift vs corpus.
   **Year basis**: the performance year as catalogued (numeric parse + 4-digit
   extraction), EXCLUDING the Entry-005 display-layer fill years (parent-volume print
   years, late-skewed) — this reproduces the report's dated base exactly
   (n=6,040, median 1611, pre-1590 8.6%, post-1625 31.8%). Roster/landmark Year columns
   keep the display year; the page says so.
   **Badge rules** (≥20 dated members): early-rooted = pre-1590 share ≥1.40× corpus;
   late register = post-1625 share ≥1.15× corpus AND median > corpus median. On this
   partition: early-rooted → cl2 (×2.01), cl15 (×1.59), cl22 (×1.59), cl11 (×1.49) —
   the report's list — plus cl23 (×1.43), which qualifies under the rule though the
   report quoted only the top four; late register → cl20/cl19/cl4, matching the report.
4. **Signature panels (1.4)**: authors / genres / companies / theaters / play types as
   ×lift vs the clustered corpus (share-of-members basis, facets atomized by
   `utils.split_facets`; authors need n≥4, other facets n≥5, lift ≥1.2, top 5).
   Verified against the report: cl19 Massinger ×3.00, Field ×3.51, Tragicomedy ×2.09;
   cl24 Masque ×3.09 (report: 3.0 / 3.5 / 2.1 / 3.1). Raw counts remain in the
   collapsed details.
5. **Curated interpretation fields (1.5)**: optional per-cluster `historical_types`,
   `note`, `criticism` and top-level `families`, `attested_types` in
   `cluster_names__archetype.json` render when present (nothing curated yet, so nothing
   renders); a `_schema` key documenting them was added to the JSON — the only change to
   that file; all 25 entries untouched.
6. **Excerpt provenance (1.6)**: each representative excerpt now carries
   typical/early/familiar chips explaining why it was sampled; the distinguishing-
   vocabulary lede carries a caveat that name-like tokens are masking residue (until the
   §7.3 masking round 2); optional curated `display_keywords` per cluster replace the
   lede list when present (the algorithmic list then moves to the collapsed details and
   still drives excerpt highlighting).
7. **Index upgrades (1.7)**: median year + decade sparkline per card; family-description
   and attested-type-coverage sections render once curated.

Verification (cloud re-run against published outputs, pandas 2.2.3): corpus baselines
and all quoted lifts match the 2026-07-08 report to rounding, as listed above. Scope of
regeneration: `docs/cluster_00.html`–`cluster_24.html` + `docs/cluster_evidence.html`
(26 files); `docs/index.html`, the map, and `docs/characters/` untouched. The open
"(perf.)" year-marker item (§7.3) was NOT implemented — it remains awaiting its own
approval.

---

## Entry 007 — 2026-07-10: emergence + prototype labels replace the "early" badges; performance-first roster dating; methods page (approved)

Heejin asked what "the earliest members (early)" are, noted they were counted
"regardless of typicality scores," and requested a more optimal method — identify when
each cluster meaningfully emerged, then identify archetype/prototype members — plus a
page explaining how the labels are computed. Four decisions were put to her and
approved the same day: (1) emergence + typicality-gate method; (2) performance-first
year basis for the genealogical elements; (3) roster re-dated to performance-first;
(4) concise one-page methods page. Implemented in `code/07_generate_site.py` only.

**Defect in the old rule (measured on this partition).** "early" = the first 5 dated
roster rows in display-year order, typicality ignored; the page called them "the
candidate prototypes of this voice." Those five sat at the **35th typicality percentile**
of their cluster on average; in 16/25 clusters at most one reached the cluster median
(in 5 clusters none); ties at the 5-boundary were broken arbitrarily by word count; and
Entry-005 display fill years counted as dates.

**New dating columns (display/derived layer only; no source file modified).**
- `year_perf` = parsed `date_first_performance` (numeric, else first 4-digit run;
  values outside 1400–1700 treated as missing). Covers 5,911 of 6,466 clustered
  characters (91.4%). Performance years run a median of 3 years earlier than the print
  year (mean ≈ 6.8; e.g. *The Spanish Tragedy* 1592 → 1587); 0.3% parse later.
- `year_gen` = `year_perf` else the catalogued year (`year_analysis`): the ANALYSIS
  basis for emergence/prototypes, 6,040 dated members; Entry-005 fill years never enter.
- `year_roster` = `year_gen` else the display fill year: what rosters display/sort by.
The performance datings are the DEEP catalogue's editorial datings, adopted here with
this explicit note (standing rule 3). The published report keeps the print-year basis;
each page element now states its basis, and the historical-profile strip + its
early-rooted/late-register badges are **unchanged** (catalogued basis, still reproducing
the report: dated n=6,040, median 1611, pre-1590 8.6%, post-1625 31.8%).

**Emergence + prototype rules (constants `EMERGE_*`, `PROTO_*` in 07).** Per cluster
with ≥20 `year_gen`-dated members: *first recorded* = earliest dated member;
*established by* = the year the first tenth (⌈10%⌉) of dated members had appeared;
*formative era* = members dated up to that year (tinted rows); *prototype* = formative
member with `centroid_sim` ≥ the cluster median, top 5 by typicality — badged in the
roster, shown first among landmarks and excerpts (chips now read prototype/typical/
familiar). Simple sustained-window rules ("first decade with ≥3 members, recurring")
were tested and **rejected**: they collapse to the corpus onset (1544–84) for nearly
every cluster — they track playbook survival, not the type's take-off. Prototype badges
assert kinship and corpus priority, not proven indebtedness (the temporal kNN genealogy
remains the planned lineage instrument, proposal Tier 3.1).

**Also switched to performance-first on cluster pages/index:** roster Year column +
sort, header date range, landmark/excerpt/exemplar years, index card ranges + medians +
new "est. by YYYY", decade sparklines, collapsed decade bars (labeled). Character pages
are untouched this pass (still catalogued year; noted on the methods page) — their
template did not change and they were not regenerated.

**New `docs/methods.html`** (concise one-pager): pipeline summary and how every on-page
number/badge is computed (typicality, the three year bases, emergence, prototype,
early-rooted/late register, ×lift signatures, c-TF-IDF vocabulary + masking-residue
caveat, name curation/proposed badges), plus a "what these pages do not claim" section
(survival ≠ production; priority ≠ influence; membership ≠ essence). Linked from the
reading banner, roster ledes, strip axis note, index lede, and page footers.

**Emergence values published by this run (performance-first; first / established by,
dated n):** cl00 1550/1589 (307) · cl01 1528/1589 (284) · cl02 1528/1565 (273) ·
cl03 1528/1581 (266) · cl04 1538/1590 (264) · cl05 1553/1589 (267) · cl06 1538/1588
(259) · cl07 1537/1583 (247) · cl08 1538/1588 (255) · cl09 1538/1590 (256) ·
cl10 1537/1575 (256) · cl11 1537/1577 (242) · cl12 1528/1589 (245) · cl13 1553/1590
(241) · cl14 1538/1578 (221) · cl15 1528/1567 (227) · cl16 1528/1576 (224) ·
cl17 1550/1588 (223) · cl18 1537/1590 (225) · cl19 1550/1587 (228) · cl20 1528/1584
(227) · cl21 1528/1584 (214) · cl22 1537/1577 (213) · cl23 1537/1578 (204) ·
cl24 1560/1585 (172). Like cluster names, these are partition-bound and stale after any
re-cluster.

**Verification (cloud re-run against the published table, pandas 2.2.3).** Prototype
lists match the calibration run — cl5 Romantic leads: Pythias (*Damon and Pithias*,
perf 1564), Tellus (*Endymion*, 1588), Alvida (*A Looking Glass*, 1588), Cornelia
(*Wounds of Civil War*, 1588), Margaret (*Friar Bacon*, 1589); cl22 Ghosts/horror:
God's Vengeance (Bale, *Three Laws*), Conscience (*Appius and Virginia*), Nature
(*Interlude of Vice*), Horror (*Conflict of Conscience*), Damnation (*All for Money*).
Historical-profile numbers unchanged in basis (cl5: 267 dated of 281, median 1609 vs
corpus 1611). No stale "early" badges remain; `docs/characters/` untouched.

**Scope of this commit:** `code/07_generate_site.py`, `docs/cluster_00–24.html` (25),
`docs/cluster_evidence.html`, `docs/methods.html` (new), this log. No data file changed.

---

## Entry 008 — 2026-07-10: site redesign ("clean modern academic"), shared stylesheet, generated landing page (approved; presentation-only)

Heejin: "The design of the web page is not really organized. Make it more pleasing as
well as organized design wise." Two recorded choices: direction = **clean modern
academic** (over a serif "scholarly print edition" and a bolder editorial option);
scope = **full site including the 6,466 character pages, via a shared stylesheet**.

- All styling moved out of per-page inline `<style>` blocks into **`docs/site.css`**,
  written by stage 07 (single source of truth — future redesigns touch one file, not
  6,500). Every page gains a sticky masthead (Map · Clusters · Methods · GitHub), a
  typographic scale, and one unified badge/chip palette (prototype violet · typical
  blue · familiar gray · time amber · proposed orange — previously four ad-hoc schemes).
  Rosters get sticky column headers under the masthead; formative-era rows keep their
  tint plus an accent edge; layout is responsive.
- Cluster-page header reorganized (presentation only): title → vocabulary lede → fact
  strip (characters / plays / authors / year span / **est. YYYY**) → reading banner →
  curated block. The establishment year is thereby surfaced as a headline figure. No
  displayed value, rule, or computation changed.
- **`docs/index.html` is now generated** by 07 (`render_landing_page`); it was a
  hand-maintained static file. Prose refreshed with approval-consistent semantics: the
  stale pre-Entry-007 sentence ("the earliest members are the candidate prototypes of
  that voice") is retired in favor of the emergence/prototype wording; a Methods entry
  card and dynamic corpus numbers (from the published table at build time) added.
- **Character pages regenerated** (all 6,466): masthead + stylesheet link; the metadata
  table's "Year" row is relabeled "Year (catalogued)" and a "**First performance**" row
  (parsed `year_perf`, where the catalogue records one) is added — the Entry-007 dating
  extended to character pages at their promised "next regeneration"; the cluster label
  no longer doubles its id prefix ("Cluster 22 — 22: …" → "Cluster 22 — …"). The
  methods-page sentence about character-page dating updated to match.
- Verification: full rebuild reproduces Entry-007 values exactly (emergence table
  identical; cl5 prototypes Pythias/Tellus/Alvida/Cornelia/Margaret; historical-profile
  stats unchanged). Pages rendered and visually inspected (landing, index, cluster,
  roster mid-scroll, character, methods) before shipping.
- **Scope of this commit:** `code/07_generate_site.py`, `docs/site.css` (new),
  `docs/index.html`, `docs/methods.html`, `docs/cluster_00–24.html`,
  `docs/cluster_evidence.html`, `docs/characters/*.html` (6,466), this log.
  No data file changed. The interactive map file is untouched.

---

## Entry 009 — 2026-07-10: the fourteen assistant-proposed cluster names approved by Heejin (Entry 004 closed)

Heejin approved all fourteen assistant-proposed names (Entry 004: clusters 2, 3, 4, 9,
10, 11, 12, 14, 16, 18, 19, 21, 22, 23) — approval executed in a **parallel working
session** on 2026-07-10 and confirmed by Heejin in this session ("I think I approve
those names in another session"). All 25 cluster names are now Heejin's curation.

What the parallel session changed in `data/cluster_names__archetype.json` (verified
here against the committed version before adoption): names and families of all 25
clusters **byte-identical**; the 14 `proposed` flags removed; each cluster's drafting
evidence preserved verbatim in a new `name_provenance` field with "; approved by
Heejin 2026-07-10 (…)" appended; an update note added to `_note`. File reformatted
(indent width) by that session's JSON writer.

**Numbering reconciliation.** The parallel session's update note cited "PROVENANCE_LOG
Entry 008", and its own log entry — if it wrote one — was overwritten by this session's
concurrent Entry-008 (site redesign) commit `7eecf77`, which bridged the log file
without a staleness guard. This entry reconstructs the approval record; the only edit
made to the approved json here is correcting that one citation to Entry 009 (recorded
in the `_note` itself). Lesson noted: cross-session commits to this log must re-stage
the current on-disk log first.

**Site effect:** the "name proposed — pending curation" badges and the index legend
clear (they render from the `proposed` field). Cluster pages + master index
regenerated; character pages and all computed values untouched. §7 item 5 (names
awaiting Heejin) is closed.

**Scope of this commit:** `data/cluster_names__archetype.json`,
`docs/cluster_00–24.html`, `docs/cluster_evidence.html`, this log.

---

## Entry 010 — 2026-07-10: "proposed" badge mechanism removed from the site (Heejin's direction; presentation-only)

Heejin: "I don't want to have 'proposed' label at all." Beyond Entry 009 (which had
already cleared the badges by data, since no cluster carries a `proposed` field), the
rendering mechanism itself is now removed from `code/07_generate_site.py`: the name
badge on cluster-page titles, the index card marker and its legend, and the
`prop-mark`/`badge-prop` styles are gone; the methods page's names paragraph now states
that drafting provenance is recorded in the names file and this log, never displayed.
The `_schema` doc-string in `data/cluster_names__archetype.json` updated to match (its
only change). Should future assistant-proposed names ever exist again, they are to be
recorded in `name_provenance` + this log — not surfaced on pages.

Provenance records themselves are untouched: Entries 004/009 and the per-cluster
`name_provenance` fields remain the citable record of how each name was drafted and
approved. No displayed data value or computation changed.

**Scope of this commit:** `code/07_generate_site.py`,
`data/cluster_names__archetype.json` (doc-string), `docs/site.css`,
`docs/methods.html`, this log (plus any pages whose bytes change from the CSS/template
cleanup).

---

## Entry 011 — 2026-12-07: case study 1 (RQ6, "Where do landmark characters come from?") added (awaiting Heejin's review; read-only analysis)

Heejin asked for research case studies for this site, written for researchers, with RQ6 as
the first. This entry adds one new script and one new page; **no data file, metadata value,
cluster assignment, name, or existing page is changed.**

- `code/case_studies/rq06_landmark_origins.py` — rebuilds the stage-04 space from
  `data/embeddings.npy` with the stage-04 functions (LOO play centering + 3 length-deflation
  rounds), checks it against the recorded `centroid_sim` values (max difference 0.0001),
  then ranks, for selected later characters, every earlier clustered character from other
  plays by cosine similarity, in that "play-adjusted" space and in the unadjusted L2
  embeddings. Dating is the site's performance-first `year_gen` rule.
- `docs/case-studies/rq06-landmark-origins.html` — the case study page (ten parts: question,
  route through the site, selection rule, results, characters, criticism, evidence at four
  levels, other explanations, strength checklist, reproduction).
- `docs/case-studies/rq06_ancestor_ranks.csv` — the ranks shown on the page.

Selection rule: the hand-built lineages listed as validation sets in
Related_Studies_Bibliography §3 (2026-07-08) plus the RQ6 proof-of-concept pair, fixed before
any rank was computed. Three further pairs found while reading the ranks (Gerontus→Shylock,
Macilente→Malevole, Tamburlaine→Goffe's Selimus) are reported separately as found by the data.

Result worth recording against RESEARCH_QUESTIONS.md RQ6: the 2026-07-06 proof-of-concept
claim "Hamlet's #1 ancestor = Hieronimo in both spaces" does **not** reproduce on the
2026-07-07 partition data (Hieronimo ranks 22 of 2,111 unadjusted, 115 play-adjusted).
RESEARCH_QUESTIONS.md is not edited here; that update is Heejin's call.

The "Case studies" masthead link was approved by Heejin on 2026-12-07 and is recorded in
Entry 012. Heejin also decided that play quotations in case studies follow the corpus text.

## Entry 012 — 2026-12-07: "Case studies" menu link, case-study index, shared design, system light/dark theme (approved; presentation-only)

Heejin: "Add a 'Case studies' link to the site's top menu. The corpus text. General design
changes in accordance with new case studies. Also following system light or dark theme."

- `code/07_generate_site.py`: masthead gains "Case studies"; new `CASE_STUDIES` list and
  `render_case_index()` write `docs/case-studies/index.html`; the landing page gains a
  "Case studies" card. `SITE_CSS`: every hard-coded colour moved into CSS variables, a
  `prefers-color-scheme: dark` palette added, and shared case-study components (finding box,
  status labels, quotation pairs, figure frames) moved into the one stylesheet.
- `code/case_studies/rq06_landmark_origins.py`: uses the shared styles (no page-local CSS),
  figures take their colours from the theme, and the quotation note now states the policy:
  play quotations follow the corpus text.
- Regenerated with stage 07. Checked by diff: on the 6,466 character pages the only change
  is the masthead line; on cluster pages the masthead line plus one legend swatch colour
  (now a variable); `cluster_evidence.html` also loses one blank line, which a regeneration
  of the unchanged code produced as well. No data, value, name or computation changed.
- Not changed: the interactive map (`docs/interactive_clusters__archetype.html`) is written
  by stage 06 with Plotly; it stays light and has no masthead.

## Entry 013 — 2026-12-07: interactive map brought into the site shell, with light/dark theme (approved; presentation-only)

Heejin: "Bring it in line. Build it." (the interactive map, after Entry 012).

- `code/06_visualize.py`: the figure is now written inside the site shell (`wrap_page`):
  shared stylesheet, top menu with "Map" active, breadcrumb, title and a short how-to-read
  note (hover, highlight menus, legend clicks; UMAP positions are for browsing only).
  Plotly backgrounds are transparent and a small script sets text, legend, menu and hover
  colours from the site's theme variables, following the reader's light/dark setting live.
  The figure is now full-width and responsive instead of a fixed 1400 px.
- Regenerated with plotly 6.8.0 (the version that writes plotly.js 3.6.0, as in the
  previous file). Checked by parsing both files: the 25 traces have identical names,
  colours, hover texts and x/y positions, and all highlight-menu buttons are identical.
- No data, value or computation changed.

---

## Entry 014 — 2026-12-07: site version number shown on every page (Heejin's direction; presentation-only)

Heejin: "I don't see any changes. Show version number on the site."

- `code/07_generate_site.py`: new `SITE_VERSION = "1.1.0"` and `SITE_VERSION_DATE`, with a
  short version history in a comment (1.0.0 = site as of Entry 010; 1.1.0 = Entries 011-014).
  The top bar of every page now shows "v1.1.0" next to the site name; hovering shows the date.
  Raise the version with each published change to the site and record it in this log.
- All pages regenerated (stages 07 and 06, and the RQ6 case study script). Checked by diff:
  each page changes only in its top-bar line, plus the new style rule in `site.css`; the map's
  traces, colours, hover texts and positions are unchanged.
- Why the earlier changes were not visible: GitHub Pages publishes the site from `main`, and
  Entries 011-014 are on the pull-request branch until it is merged.
- No data, value or computation changed.

---

## Entry 015 — 2026-12-08: case studies RQ1–RQ5 (strand A); site v1.2.0 (Heejin's request; presentation and new analysis only)

Heejin: "Make case studies for all of research questions." Delivered in batches by register
strand; this is batch 1 (strand A). He also said, after merging PR 1, "From now on you do
it": the assistant merges its own finished site pull requests.

- New shared module `code/case_studies/common.py`: loads the recorded run and rebuilds the
  play-adjusted space with the stage-04 functions (reproduction check, max centroid_sim
  difference 0.0001); finds each character's own line in the Wiggins Roles list already
  joined to the table (`role_entry`), and codes gender from that line (`gender_of`). The
  matching and gender rules were checked on random samples of 60 lines; three versions were
  corrected after checks (run-on lines, "her" referring to another person, namesakes), and
  same-surname lines are left unmatched. Final coverage among the 6,466 clustered characters:
  line matched 4,655, gender coded 3,156. These are derived values used only inside the case
  studies; nothing is written back to `data/`.
- New scripts and pages (each writes only to `docs/case-studies/`):
  RQ1 `rq01_types_or_continuum.py` (rating strong): margins, nearest neighbours, five k-means
  refits (seeds 1–5) with per-cluster stability, `rq01_cluster_stability.csv`.
  RQ2 `rq02_stage_types.py` (strong): period type words from the Wiggins lines tested for
  cohesion against 1,000 random sets, `rq02_type_labels.csv`.
  RQ3 `rq03_stockness_canonicity.py` (promising): length-adjusted typicality by leading part,
  editions and author, `rq03_author_typicality.csv`.
  RQ4 `rq04_organizing_axes.py` (promising): facets ranked by neighbour agreement and
  Cramér's V, `rq04_facets.csv`.
  RQ5 `rq05_prototype_model.py` (framing).
- Criticism quoted from the readings verified for the 2026-12-06 document "Research questions
  from the References folder" (Doran, Bradbrook, Johnson, Bloom, Campbell); page numbers as
  printed in the files in References.
- `code/07_generate_site.py`: case-study list grouped by register strand with each study's
  rating; chart and rating styles added to `site.css`; SITE_VERSION 1.2.0.
- Regenerated all pages (stages 07 and 06, RQ6 script): other pages change only in the
  version in the top bar.
- No data, value or computation of the recorded run changed.

---

## Entry 016 — 2026-12-08: case studies RQ7–RQ11 (strand B); site v1.3.0 (Heejin's request; presentation and new analysis only)

Batch 2 of "Make case studies for all of research questions".

- `code/case_studies/common.py`: new `ancestor_graph()`: for every dated clustered
  character, its 10 nearest earlier characters from other plays, with descendant counts
  and the counts expected if every later character chose at random among its eligible
  earlier characters.
- New scripts and pages (each writes only to `docs/case-studies/`):
  RQ7 `rq07_prototypes_dead_ends.py` (promising): prototype score = descendants / expected;
  hubness check shows the unadjusted space's "prototypes" are the longest parts;
  `rq07_prototype_scores.csv`.
  RQ8 `rq08_style_vs_function.py` (promising): speech lineages against lineages by the
  Wiggins description (TF-IDF of the character's Roles line); `rq08_facet_overlap.csv`.
  Notes that the register's Falstaff observation (from the 2026-07-06 proof of concept)
  does not reproduce in the current run.
  RQ9 `rq09_tempo_of_imitation.py` (weak): lags against date-based expectation by Wiggins
  type word; `rq09_lags_by_type.csv`.
  RQ10 `rq10_transmission_signatures.py` (weak): star, chain and burst measures per cluster
  against a random graph; Vice descendants by cluster; `rq10_cluster_shapes.csv`.
  RQ11 `rq11_what_an_edge_measures.py` (promising): same author, company, genre and decade
  controls for top edges in both spaces; `rq11_edge_controls.csv`.
- Criticism quoted: Weimann 1978 pp. 224, 230; Lunney p. 75; Bloom p. 281; Deutermann
  p. 394; Stoll p. 56; Wiggins Vol. I p. xxx (all as verified for the 2026-12-06 document).
- `code/07_generate_site.py`: five entries added to the case-study list; SITE_VERSION 1.3.0.
- All pages regenerated; other pages change only in the version in the top bar.
- No data, value or computation of the recorded run changed.

---

## Entry 017 — 2026-12-08: case studies RQ12–RQ16 (strand C); site v1.4.0 (Heejin's request; presentation and new analysis only)

Batch 3 of "Make case studies for all of research questions".

- New scripts and pages (each writes only to `docs/case-studies/`):
  RQ12 `rq12_birthdates_and_extinctions.py` (promising): cluster by period under two dating
  rules (performance-first and catalogued), decade shares, entropy in equal samples;
  `rq12_cluster_periods.csv`. Notes that the register's late medians came from catalogued
  dates.
  RQ13 `rq13_inflection_near_1600.py` (promising): single-break search with bootstrap
  intervals for novelty and atypicality; `rq13_change_points.csv`.
  RQ14 `rq14_interiority_over_time.py` (weak): first-person and inward-word rates per 1,000
  words by decade and by gender; soliloquy share cannot be computed from the corpus text;
  `rq14_interiority_by_decade.csv`.
  RQ15 `rq15_kemp_to_armin.py` (weak): five Kemp parts and five Armin parts as listed by
  van Es, against clown and fool parts of other companies found by a word rule in the
  Wiggins line; difference in differences and an exact split test; `rq15_clown_parts.csv`.
  RQ16 `rq16_late_institutions.py` (promising): boy companies, indoor adult playhouses,
  tragicomedy and Fletcher; distance from pre-1600 drama with decade and length removed,
  by character and by play; cluster lifts; `rq16_marker_lifts.csv`. Two follow-up checks on
  the boy companies (against adult playing companies only; within author) were added after
  the first results and are marked on the page as not fixed in advance.
- Criticism quoted: Lunney p. 67 and Weimann and Bruster p. 179 (as verified for the
  2026-12-06 document); Nordlund pp. 11, 162–64 (same); van Es, *Shakespeare in Company*,
  pp. 163, 167, 205 (read in the References folder on 2026-12-08; printed page = PDF page
  minus 15).
- Chart helpers in `code/case_studies/common.py`, changed because labels overlapped or were
  cut off in the new figures: `bars_svg` now draws values below zero to the left of a zero
  line; `line_svg` uses round axis values, keeps the axis titles clear of the tick labels,
  and moves line names apart when they would collide; `hist_svg` chooses the side and row of
  each marker label so that labels do not run over each other. Labels are now plain text
  (not in the line colour) with a background outline. These changes redraw the figures on the
  RQ1–RQ11 pages; no number on those pages changes.
- RQ3 page: the author chart now shows the true values on both sides of zero (it was shifted
  by +0.05 before, with a note); the note is removed. RQ12 line chart uses the full cluster
  names.
- `code/07_generate_site.py`: five entries added to the case-study list; two CSS rules for
  the figure labels; SITE_VERSION 1.4.0.
- All pages regenerated; pages outside `docs/case-studies/` change only in the version in the
  top bar (and `site.css`).
- No data, value or computation of the recorded run changed.

---

## Entry 018 — 2026-12-08: RQ16 author count corrected; site v1.4.1 (presentation only)

- RQ16 page, part 8: the number of boy-company plays by Jonson, Marston, Chapman or
  Middleton was given as 20 of 52. The count used the site's author field, which is empty
  for 8 of these plays (five by Marston, three by Chapman) because `authors_display` holds a
  number for them (open item 3 in section 7). The page now gives 28 of 52 and says that for
  8 plays the name is read from the catalogue `Author` column of the same table.
- `code/case_studies/common.py`: `load()` also returns the table's `Author` column (read
  only). No metadata value is changed; `authors_display` and the fills file are untouched.
- Observation for item 3 of section 7: 23 dated plays have a number in `authors_display`
  (Ford 4, Marston 5, Nabbes 5, Chapman 4, Shirley 2, Middleton 1, Norton and Sackville's
  Gorboduc in 2 editions). Their catalogue `Author` column names the author in every case.
  A proposal to add these as display-layer fills has been put to Heejin; nothing is applied
  without his approval.
- `code/07_generate_site.py`: SITE_VERSION 1.4.1. All pages regenerated; other pages change
  only in the version in the top bar.

---

## Entry 019 — 2026-12-08: case studies RQ17–RQ24 (strands D and E); site v1.5.0 (Heejin's request; presentation and new analysis only)

Batch 4 of "Make case studies for all of research questions".

- New scripts and pages (each writes only to `docs/case-studies/`):
  RQ17 `rq17_author_portfolios.py` (promising): the 19 authors with 60 or more credited
  clustered characters; association of author and cluster with whole plays shuffled between
  authors; the author-by-cluster lift table with correction over 475 cells; the signatures
  recorded in the register; breadth in equal samples; a check that uses no clusters;
  `rq17_author_cluster_lifts.csv`. A check with plays shuffled inside decades was added
  after the first results and is marked on the page.
  RQ18 `rq18_shakespeare_range.py` (promising): range (distance between an author's
  characters in different plays, as it stands and in matched cells of genre and part size)
  and isolation (distance to the nearest characters of other authors, with length, genre
  and decade removed); `rq18_author_range.csv`. The comparison by matched cells replaced a
  first least-squares version, as the script header records; a backward-looking novelty
  check was added after the first results and is marked.
  RQ19 `rq19_actor_lines.py` (weak): Kemp, Armin and Burbage parts as listed by van Es,
  against controls matched for size and date and against the same kind of part written for
  other companies; `rq19_actor_parts.csv`. Three checks were added after the first results
  and are marked; the test on four Armin parts by other writers was fixed before those parts
  were looked at.
  RQ20 `rq20_rival_repertories.py` (promising): nearest-earlier links between company
  families (volume, direction, plays with three or more editions, lag), and the named case
  of *1 Sir John Oldcastle*; `rq20_company_edges.csv`. One check and one list were added
  afterwards and are marked.
  RQ21 `rq21_genre_from_cast.py` (strong): genre class predicted from one character's
  cluster, from the cast's shares of the 25 clusters, and from 25 components of the play as
  a whole, by cross-validation against shuffled labels; `rq21_genre_profiles.csv`. A check
  with other numbers of clusters was added afterwards and is marked.
  RQ22 `rq22_tragicomic_blends.py` (promising): a comedy–tragedy axis built without the
  tragicomedies (1600 to 1642), the position and the within-play spread of tragicomedy
  characters, tests for a third element, and the register's signal on cluster 19;
  `rq22_tragicomedy_scores.csv`. A part on the two ends of the axis and four checks were
  added after the first results and are marked; the scoring was changed to an average over
  ten divisions of the plays, as the script header records.
  RQ23 `rq23_lead_and_cast.py` (promising): the largest part against the rest of its cast
  in typicality and in margin between clusters, as recorded and with part length allowed
  for; `rq23_lead_and_cast.csv`. Three checks were added afterwards and are marked.
  RQ24 `rq24_small_parts.py` (promising): parts under 150 words, counted for the 496 plays
  that remain when duplicate editions are removed; number and share by date, genre class,
  venue and company, with labels shuffled among plays of the same decade; names of the
  parts; `rq24_small_parts.csv` and `rq24_small_parts_by_play.csv`. Three checks and one
  description were added afterwards and are marked.
- Files read for RQ24, read only: `data/corpus_master.xlsx` (sheet `characters`, the build
  record of every speaker) and `data/edition_dedup__archetype.csv`. Nothing is written to
  `data/`.
- Criticism quoted or cited, read at the stated pages in the References folder during this
  batch; every quoted passage was found again at its page by a text search of the files on
  2026-12-08: Bloom, *Shakespeare: The Invention of the Human*, p. 5; Johnson, Preface, in
  Raleigh's *Johnson on Shakespeare* (1908), p. 12; Bovilsky, "Poor Painted Shadows," pp.
  179–80 and p. 204 note 8; van Es, *Shakespeare in Company*, pp. 83, 89, 103, 115, 135–36,
  167, 172, 176, 178, 197, 234, 237–38; Doran, *Endeavors of Art*, pp. 107, 207, 209, 216;
  Bradbrook, *Themes and Conventions of Elizabethan Tragedy*, pp. 58–59. Printed page
  against PDF page: van Es minus 15, Doran minus 19, Bradbrook minus 10, Bloom minus 24,
  Johnson minus 32, Bovilsky plus 176.
  The Doran and Bradbrook files have a poor text layer and were read from page images.
- Play quotations (RQ22, RQ24) follow the corpus text, and each script stops if a quotation
  is not found in it.
- `code/case_studies/common.py`: new shared rules `author_names()` (named authors from the
  site's author field), `genre_class()` (one genre class per play), `company_family()` and
  `is_boy_company()` (a company and its continuation under a new patron count as one); new
  display helpers `sim_table()` (shaded similarity table) and `interval_svg()` (a dot with
  its interval for each row; a value label is moved clear of the reference line when the two
  would meet); `SLASH_NOTE`. `name_of()` now writes "Jailer's Daughter", not "Jailer'S
  Daughter". These read the metadata as it stands and change no stored value.
- Changes to pages already published. RQ6, and the new RQ22 and RQ24: a sentence says that
  a slash in a quotation marks the start of a new line of verse. RQ12 and RQ13, part 2: a
  sentence says that the decade strip of the cluster pages and the Map's decade menu go by
  the catalogued year, while these studies date a play by first performance where the
  catalogue records one. No number on these pages changes.
- `code/07_generate_site.py`: eight entries added to the case-study list; CSS for the
  interval chart, the similarity table and figure captions; SITE_VERSION 1.5.0.
- All pages regenerated; pages outside `docs/case-studies/` change only in the version in
  the top bar (and `site.css`).
- Heejin's decision, 2026-12-08, on the proposal recorded in Entry 018 (display fills for
  the 23 plays whose `authors_display` holds a number): **leave the metadata as it is.**
  Nothing was applied, and item 3 of section 7 is marked accordingly. The studies that group
  plays by author keep the site's author field as it stands: RQ3, RQ4, RQ11, RQ17 and RQ18
  count these plays for no author, and RQ16 and the same-author check of RQ22 read the
  catalogue `Author` column where the field is empty. Each of these pages now says so; the
  sentence is new on the published pages of RQ3, RQ4 and RQ11, and the wording "an open
  metadata item" on the RQ16 page is replaced by a reference to this entry. The helper
  `author_gap_note()` in `common.py` writes the sentence from the count in the table (22
  plays with clustered characters; the 23rd is the duplicate edition of *Gorboduc*).
- Observations, no action taken:
  (1) Seven Shakespeare Folio texts have no genre and no company in the metadata, so they
  fall out of the genre and company tests of this batch.
  (2) The Map's decade menu (`Date_Decade`, which `utils.derive_display_columns` takes from
  `year`) and the decade strip of the cluster pages use the catalogued year; the rosters use
  first performance (Methods page, "Three year bases"). A reader who compares the Map with
  RQ12 or RQ13 will see small differences for that reason.
  (3) Speakers with under 200 characters of speech were dropped at stage 01
  (`MIN_SPEECH_CHARS`), so the corpus holds no part that small. After duplicate editions
  are removed there are 9,862 speaking parts: 6,466 of 150 words or more, 2,022 short parts
  in the corpus, and 1,374 that only the build record lists. The register's figure of 2,299
  for parts under 150 words counts the short parts of every edition (2,022 and 277 in
  duplicate editions).
  (4) The corpus text of some parts has transcription errors (for example "Actium" for
  "action" in *Coriolanus*). Quotations on the pages follow the corpus text as it stands.
- No data, value or computation of the recorded run changed.

---

## Entry 020 — 2026-12-08: case studies RQ25–RQ29 (strands F and G); RQ3, RQ7, RQ10 and RQ20 corrected; site v1.6.0 (Heejin's request; presentation and new analysis only)

Batch 5 of "Make case studies for all of research questions".

- New scripts and pages (each writes only to `docs/case-studies/`). The header of each
  script says what had been seen before its rules were written, and the page repeats it.
  RQ25 `rq25_claims_of_the_criticism.py` (promising): a scorecard of the 33 propositions in
  section 3 of the project's survey of the criticism
  (`Character_Criticism_Survey_2026-07-09.md`), each set beside the published study that
  tested it. Nothing is computed for the scorecard, and the script stops if a cited page no
  longer says what the scorecard reports. Four propositions that no study had tested are
  tested on the page: 29 (Deutermann), 33 (Pearlman), 21 (Clemen) and 30 (Lunney). The
  register asks that the choices be fixed before running. The header with the rules was
  committed before any of the four tests was run (commit `bd199c9ee`) and has not been
  changed since. Outcomes: supported 5, supported in part 7, not supported 7, not decided
  2, not tested 4, cannot be tested yet 7, a statement of limits 1. Tables:
  `rq25_scorecard.csv`, `rq25_named_characters.csv`, `rq25_play_differentiation.csv`.
  RQ26 `rq26_new_character_criticism.py` (framing): no test. What the three sources named
  in the register say, from pages that were read; the 29 ratings counted by strand, and the
  scorecard counted by outcome; nine statements of the register, of the site or of earlier
  case studies that later tests corrected, each checked by the script against the page that
  reports it; the seven propositions that need more than one vector for a part; Hamlet's
  similarity to the 25 cluster centres as an example of what one vector holds.
  RQ27 `rq27_female_roles.py` (promising): a gender axis cross-fitted by play; likeness and
  number of kinds for women's and men's parts, with the tags shuffled inside plays; change
  by decade; boy against adult companies; genre classes; margin between clusters;
  `rq27_female_roles.csv`. The first measures give the larger group an advantage. Six
  checks that treat the two groups alike (a to f in the script header) were added after the
  first results and are marked on the page.
  RQ28 `rq28_service_and_genre.py` (strong): servants against other ranks, comedy against
  tragedy, and early against late plays, by the quality of an axis at equal numbers and by
  a distance measure, in both spaces; the agreement of each direction across the other
  groupings; 280 servants set beside their own masters; the ladder of ranks;
  `rq28_service_pairs.csv`. A new servant rule reads the first clause of the catalogue line
  only, and replaces the servant class of RQ4 in this study. Three checks on how far the
  service direction and the genre direction are one were added after the first results and
  are marked.
  RQ29 `rq29_disguised_heroines.py` (promising): 32 heroines in male disguise, found by a
  rule on the wording of the catalogue line, each compared with matched women: gender axis,
  neighbours, cohesion, clusters, refits, service axis; `rq29_disguised_heroines.csv`. The
  cluster numbers of the candidates were on the screen while the rule was written, and the
  page says so.
- RQ25: code changed after the rules were committed. The rules themselves are unchanged.
  (1) The flag for Shakespeare's plays looked for the name "Shakespeare", where the shared
  rule returns "Shakespeare, William", so it marked no play. It was corrected before any
  result was read, and the script now checks that it marks 38 plays and neither *Edward
  III* nor *Arden of Faversham*. (2) In the rank of one part among the parts nearest to
  another, both sides of the comparison now come from one matrix product, so that rounding
  cannot place a part ahead of itself. (3) The median length and the dates of the clown and
  Vice groups are reported. Two additions were made after the first results and are marked
  on the page as not fixed in advance: a count of followers that runs backward in time
  (`common.backward_counts`), and a list of the twelve parts nearest to the Falstaff of *1
  Henry IV*.
- Checks by hand, on catalogue lines in the project table. RQ27: a random sample of 200
  gender tags (3 wrong) and two samples of 100 untagged parts (4 and 20 are women's parts).
  RQ28, before any test was run: 150 parts marked as servants (4 wrong; 3 servants only in
  a wide sense) and 150 parts of other ranks (no household servant; about 19 placed in the
  wrong one of the four other ranks). `--sample` prints these samples. RQ29: all 34 marked
  lines were read; three were joined to their speakers by hand where the scanned catalogue
  has garbled the name (Julia, Mellida, Susan), and one was removed (Speed's entry runs on
  into Julia's). The lists are in the script (`HAND`, `RUN_ON`).
- Corrections to pages already published. Each is marked on its page with the date. No
  number published before is changed on any of the four pages.
  RQ7: RQ25 tested what the prototype score measures. It follows typicality (Spearman
  +0.71 over 3,623 parts), and a count that runs backward in time, which cannot record
  imitation, ranks the parts nearly as the forward count does (+0.75 over 1,196 parts). The
  finding no longer calls the highest-scoring parts "strongly generative". A correction
  box, two columns in the table of the fifteen highest scores (typicality for length; the
  backward count found and expected) and a section "What the score measures" are added.
  The rating is lowered from promising to weak.
  RQ10: one note in part 8. The concentration of descendants on a few characters is what a
  region with a centre produces, and is not a sign of imitation.
  RQ20: the finding ended "The play's Falstaff figure is not close to Falstaff." That was
  too strong for the numbers, which are unchanged: the two Falstaffs are 24th and 48th of
  the priest's 1,785 earlier characters. Seen from the other side, the priest is the 10th
  nearest of the 4,350 later characters of other plays to the Falstaff of *1 Henry IV*
  (new). The finding, one paragraph of part 5, the criticism paragraph and one line of part
  8 are reworded, with a correction box.
  RQ3: the author table matches a surname anywhere in the author field, so it also counts
  credits that the field marks with a question mark: 33 of Shakespeare's 710 characters
  (*Arden of Faversham*, *Edward III*), 14 of Middleton's 296 and 77 of Heywood's 358. A
  paragraph under the table says so and gives the means without them (+0.011, −0.005,
  0.000; no mean moves by more than 0.003). RQ18, RQ25 and RQ26 leave such credits out,
  and so count 677 characters in 38 plays for Shakespeare.
- Errors caught before publication (none reached the site). The Shakespeare flag of RQ25
  (above). The RQ25 page gave "the text of 1597" for four Folio texts, because `year` holds
  the imputed year of first performance for these texts (§4e); the page now says "First
  Folio (1623)", and the script checks the edition. A draft of the RQ26 page called Hamlet
  the longest part in the corpus. Three parts of *The Spanish Bawd* are longer; the page
  now says "the longest of Shakespeare's parts", and the script checks both statements.
- Criticism quoted or cited, read at the stated pages in the References folder during this
  batch: Deutermann, "The Persons of the Play," *PMLA* 140.3 (2025), pp. 394, 399;
  Pearlman, "Shakespeare's Projected Persons," *Style* 28.1 (1994), p. 31; Clemen, *The
  Development of Shakespeare's Imagery* (Hill and Wang reprint), pp. 119, 120; Lunney,
  "Rewriting the Narrative of Dramatic Character," *Medieval & Renaissance Drama in
  England* 14 (2001), pp. 67, 68, 79;
  Newman, "Introduction: Character Beyond Shakespeare," *JEMCS* 21.2 (2021), pp. 1–3 and
  p. 18 n. 16; Nordlund, *The Shakespearean Inside* (2017), pp. 1–2; Bradbrook, *Themes and
  Conventions of Elizabethan Tragedy*, p. 58; Belsey, *The Subject of Tragedy*, pp. 89–90,
  149, 162; Musgrave, "When Rhetoric Is a Lady" (MA thesis, 2006), p. 7; Doran, *Endeavors
  of Art*, pp. 77, 78, 220, 328; Melchiori, "The Rhetoric of Character Construction:
  *Othello*," *Shakespeare Survey* 34 (1981), p. 68; Sinfield, *Faultlines*, p. 67.
  Where a file has a poor text layer or none, the page images were read (Doran, Bradbrook,
  Clemen, Lunney, Newman, Nordlund).
  Printed page against PDF page: Clemen minus 16, Nordlund minus 14, Belsey minus 14,
  Sinfield minus 14, Musgrave minus 11, *Shakespeare Survey* 34 minus 14, Newman minus 1,
  Pearlman plus 29, Lunney plus 64, Deutermann plus 390. Doran is not constant: minus 17
  at pp. 77 to 80 and minus 19 from p. 117 on (Entry 019 gave minus 19, which holds for the
  pages cited there).
- The register and its sources (RQ26). The register says that Newman "explicitly calls
  for" a quantitative wing of the new character criticism. His introduction asks for
  character criticism beyond Shakespeare and for more varied aims and methods (p. 2),
  names the digital humanities among the fields the issue draws on (p. 2), and lists "the
  value of scientific methodologies and data for the analysis of literature" as one debate
  carried on through character (p. 3; the note cites work on cognitive science). It makes
  no call for quantitative study. The page reports this. `RESEARCH_QUESTIONS.md` is
  Heejin's file and is not changed.
- `code/case_studies/common.py`: new shared helpers `axis_scores()` (a direction between
  two groups, cross-fitted by play), `auc()`, `two_sided_p()`, `refits()` (the five refits
  of RQ1), `adjusted_unnormalised()` (the play-adjusted vectors before the last
  normalisation; the function checks that normalising them gives the site's space) and
  `backward_counts()`. Presentation only: `table()` marks the header of a number column, and
  `site.css` sets such a header to the right, above its numbers (all case-study pages).
  `bars_svg()` moves a value label that would stand on the dashed reference line to the far
  side of the line, and takes a width for the row labels; `fit()` cuts a long label at the
  end of a word. In figures already published, some value labels move for this reason and
  no value changes: RQ1 (first figure, 6 labels), RQ2 (2), RQ4 (second figure, 1), RQ7 (9),
  RQ15 (1) and RQ18 (second figure, 3). The changed figures were viewed in the light and
  the dark theme.
- `code/07_generate_site.py`: five entries added to the case-study list; RQ7 entry: rating
  weak and a new summary; RQ20 entry: summary extended; one CSS rule; SITE_VERSION 1.6.0.
- All pages regenerated; pages outside `docs/case-studies/` change only in the version in
  the top bar (and `site.css`). Of the 24 pages published before, 20 have the same text as
  before; RQ3, RQ7, RQ10 and RQ20 differ only by the corrections above. In the rebuild one
  value of `rq23_lead_and_cast.csv` came out as -0.1023 where the published file has
  -0.1024 (the last place of a rounded number, from the order of floating-point sums); the
  published file is kept.
- Files read on Heejin's computer for this batch, read only: the PDFs named above, in
  `References`; `Reports and Findings/RESEARCH_QUESTIONS.md`; `Bibliography and
  Criticism/Character_Criticism_Survey_2026-07-09.md`. Nothing was written into his
  folders. `data/character_documents.csv` was read for the quotations, as before. Nothing
  is written to `data/`.
- Observations, no action taken:
  (1) The speech text of a part can hold stage directions that stand inside a speech in
  the transcription. The word "exeunt" occurs in the text of 690 of the 6,466 clustered
  parts (1,017 times) and "exit" in 1,037 (2,024 times, some of them spoken). The part of
  Sir John of Wrotham (*1 Sir John Oldcastle*, A08469; 2,214 words) also holds two stage
  directions about the Irishman and one speech of his, 58 words in all. Such words are in
  the vectors. They are few: the two words together occur about 3,000 times in the 7.3
  million words of the clustered parts. The RQ25 page notes the case.
  (2) Methods page, label "Typicality": "canonical protagonists are often low-typicality
  blends." RQ3 (Entry 015) does not support this. Leading parts are as typical as other
  parts of the same length, and of the nine canonical characters named in the register
  five stand below the middle of their cluster and four above it. The sentence is left as
  it is; a rewording is listed as item 9 of section 7.
  (3) *The Spanish Bawd* (A18331; 1631), Mabbe's translation of Rojas's *Celestina*, which
  the catalogue classes as a literary tragicomedy, holds the three longest parts in the
  corpus (Celestina, 30,206 words) and five of the six parts over 10,000 words.
  (4) Values for one named character are not stable enough to carry a claim: the Falstaffs
  of the two *Henry IV* plays stand at 28% and 89% for typicality among parts of their
  length, with 1 and 68 followers (RQ25).
- No data, value or computation of the recorded run changed.

---

### 7. Open items requiring explicit approval before any action

1. ~~§4e year imputation~~ — **resolved 2026-07-07: keep, with explicit note** (recorded
   in §4e and `canonical_editions.json`).
2. ~~§4d `confirm: true` NOS entries~~ — **resolved 2026-07-07 (Entry 002)**: verified
   against Heejin's MCE copy; Lear/R3/Troilus corrected with approval.
3. Proposed but NOT implemented: stage-02 masking round 2 (fuzzy cast-list matching);
   metadata source fixes (digit junk in `authors_display`, deep_id float→string (F2),
   ~20% missing DEEP titles (F5)); consensus clustering; fixed-budget chunk pooling
   experiment; "(perf.)" year marker on site pages for the §4e values.
   *2026-12-08 (Entry 019): a display fill for the 23 plays with a number in
   `authors_display` was put to Heejin, who decided to leave the metadata as it is. Not to
   be applied.*
4. ~~Committing and pushing this log file~~ — **approved 2026-07-07**.
5. ~~Cluster names for ids 2, 3, 4, 9, 10, 11, 12, 14, 16, 18, 19, 21, 22, 23~~ —
   **resolved 2026-07-10 (Entry 009): all fourteen approved by Heejin.**
6. ~~A16527.x / A16564.x item-title assignments~~ — **resolved 2026-07-10 (Entry 005,
   Group D)**: cast + title-page evidence; corrections applied at display layer.
7. ~~873 orphan character pages in `docs/characters/`~~ — **resolved 2026-07-07:
   deletion approved and executed** (F6; file list in the deleting commit).
8. Stage 07 auto-pruning of stale character pages on each run — code change awaiting
   approval.
9. Methods page, label "Typicality": the sentence "canonical protagonists are often
   low-typicality blends" is not supported by case study RQ3 (Entry 020, observation 2).
   Proposed rewording, not applied: "canonical protagonists are found at both ends of the
   scale (case study RQ3)". Awaiting approval.
