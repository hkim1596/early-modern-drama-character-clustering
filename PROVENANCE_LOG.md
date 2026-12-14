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

## Entry 021 — 2026-12-08: case studies RQ30–RQ33 (strand H); Methods sentence on canonical protagonists reworded (approved); RQ26 updated; site v1.7.0 (Heejin's request; presentation and new analysis only)

Batch 6 of "Make case studies for all of research questions".

- New scripts and pages (each writes only to `docs/case-studies/`). The rules of all four
  studies were committed before any test was run (commit `0d2ab4dbc`). The header of each
  script says what had been seen before its rules were written, what was changed afterwards
  and why, and what was added after the results. The page repeats it.
  RQ30 `rq30_typology_weak_structure.py` (weak): a test of the method that the project's
  notes of July 2026 call consensus cores. The clustering is fitted 50 times (k-means, k =
  25, seeds 1 to 50). Two parts are tied if they share a cluster in at least 90% of the
  fits, and a core is a connected group of at least 10 tied parts. The method is tested
  against made-up spaces that have the overall shape of the real space and no types in
  them, against two outside labels (gender and rank), against typicality, at k = 15 and k =
  40, and in a second representation of the same text. Fits of the real space agree with
  one another at 0.29 (adjusted Rand index), fits of the made-up spaces at 0.18 to 0.21.
  The real space has 21 cores with 1,222 parts (19%); the made-up spaces have one to four
  cores with under 1% of their parts. Cores tell a part's rank better than the other parts
  do. For gender the interval of the difference reaches zero, and in the second
  representation 47% of the pairs of one core stay together in at least half of the fits,
  where the rule asked for more than half. Tables: `rq30_cores.csv`,
  `rq30_null_worlds.csv`.
  RQ31 `rq31_representing_character.py` (strong): three representations of the same
  speeches (the site's vectors; one vector for the whole part; the frequencies of the 200
  most frequent word forms), each unadjusted and play-adjusted, set against five facts that
  none of them was built from (gender, rank, author, genre class, decade of first
  performance). The site's vectors and the whole-part vectors share 4.8 of a part's ten
  nearest parts after the play adjustment and 1.6 before it. A neighbour that only the
  site's vectors find has more often the same gender, rank and genre as the part. A
  neighbour that only the word frequencies find has more often the same author (18%
  against 9% without the play adjustment). For decade the same holds with the word list
  used and not with the list as first fixed. Table: `rq31_representations.csv`.
  RQ32 `rq32_canon_leakage.py` (not yet testable): what the masking of stage 02 leaves in
  the embedded text (test 1, counts); whether the parts of one play are each other's
  nearest parts more often than their shared words explain, and whether that excess is
  larger for Shakespeare's plays (test 2); whether plays with more names left have a
  larger excess (test 3); and a control that embeds every part twice, with the names masked
  and with the names left in (test 4). Test 4 is written and has not been run, because it
  needs the embedding model (see "Could not be done" below). `rq32_control_embed.py` makes
  that run. The rating rule, fixed in advance, gives "not yet testable" until the control
  has been run. Tables: `rq32_name_residue.csv`, `rq32_play_signal.csv`,
  `rq32_sample_read.csv`, `rq32_control_texts.csv`.
  RQ33 `rq33_survival_and_lost_plays.py` (promising): the loss that Wiggins's catalogue
  records, by period, kind of first production, company and genre; the corpus as a share of
  what survives; the removal of whole plays at the catalogue's rates (200 removals for each
  of four scenarios, in both spaces); what stands in for a removed predecessor; and dates
  drawn inside their limits. The catalogue lists 2,560 works for 1533 to 1636. A text
  survives for 45% of the 2,522 entries that could be read. The corpus holds 39% of the
  works with a surviving text and 18% of all the works listed. With plays removed at the
  catalogue's rates a part keeps its nearest earlier part 42% of the time, and the earliest
  member of a cluster appears 13 years later on average. Tables: `rq33_further_loss.csv`,
  `rq33_parse_check.csv`, and the counts `rq33_catalogue_counts.csv` and
  `rq33_catalogue_tables.csv`.
- The catalogue count (RQ33). `rq33_wiggins_parse.py` makes the two files of counts from
  the text layer of the nine PDF volumes of Wiggins, *British Drama 1533–1642: A
  Catalogue*, volumes I to IX (1533 to 1636), which are in `References/British Drama
  Catalogue` on Heejin's computer and not in the repository. Volume X (1637 to 1642) is not
  in the folder, so the count stops at 1636. An entry is counted by its first field: TEXT
  (a text survives), EVIDENCE (lost) or EVIDENCE/TEXT (part survives). 2,560 entries:
  1,137 TEXT, 1,380 EVIDENCE, 5 EVIDENCE/TEXT, and 38 whose heading could not be read. The
  count was made a second time from the PDFs in an empty folder, by the one script, and
  both files came out with the same checksums (sha256 `2cc245c9…bf1e2c` and
  `e27c6fc4…9db879`, which the RQ33 script checks). The text layer is poor in places, and
  entry numbers from the count are not exact everywhere, so the page publishes counts only
  and makes no statement about a single entry without an image of the page. An entry
  without the field ORIGINAL PRODUCTION is counted under "none read" even if its evidence
  names Henslowe (volumes III and IV: 66 lost entries without the field, 21 of them naming
  Henslowe).
- Rules changed after they were committed. Each change is said on the page.
  RQ30, the interval of tests 3 and 4(b). The rule says "an interval from resampling
  plays" and does not say how. The first run resampled plays with repeats and cut the
  larger group down inside each resample. With this measure that is wrong: a part that is
  drawn twice raises the measure. The fault showed in the output (for rank the interval of
  the figure for core parts, 0.209 to 0.275, did not contain the figure itself, 0.199). The
  intervals now come from 1,000 half-samples of the plays, drawn without repeats. With the
  first method the interval of the difference excluded zero for both labels; with the
  second it reaches zero for gender. The first method is kept in the script.
  RQ30, the rating. The rule had no line for the case that arose (test 1 holds and neither
  of the two other conditions is met). The lower rating was given. That decision had been
  made before the tests were run but was not in the committed header, and the page says so.
  RQ31, the word list, changed before any test was run. The rule as fixed would have left
  out ten common words that the text prints with a capital (I, I'll, lord, like, oh, king,
  god, master, lady, gods) and no name. The list used is the 200 most frequent forms with
  none left out. Tests 2, 4 and 5 were also run with the list as first fixed, and the page
  gives those results and the rating they lead to.
  RQ32, the control (test 4), amended before any control vector existed and before tests 2
  and 3 were run (commits `57c62e8d2` and `f8c3a1976`). Every part is embedded and no
  sample is drawn. The text with the names left in is built with stage 02's own repairs and
  its removal of stage directions, so that the two versions differ only where a name was
  masked; the script checks this word by word (131,691 places: 131,682 hold a placeholder,
  8 differ only in a capital letter, and 1 is a masked place that the comparison could not
  pair). The measures were restated for the new design.
- Additions made after results were seen are listed in each header (RQ30 a to i; RQ31 a to
  f; RQ32 a to m; RQ33 six additions) and are marked on the pages as not fixed in advance.
- Checks by hand. RQ33: 50 catalogue entries drawn at random (seed 2026) were read against
  the text of the page, and 19 of them against an image of the page. Lost or surviving: 50
  of 50 agree. Year: 50 of 50 agree. Kind of first production: 25 right; 6 not read
  although the page names a production; 6 put under "other" although the page names a
  college, a town or a company of players; 13 read as none, with none in the text of the
  page and no image looked at. The page reports the kind of production with that caution.
  RQ32: 200 of the occurrences left under rule 1b were drawn at random (seed 327) and each
  was read with the words around it: 104 names, 57 ordinary words, 18 titles, 9 errors of
  the modern-spelling text, 9 broken words, 2 stage directions, 1 sacred word. The reading
  is in the script (`SAMPLE_READ`) and in `rq32_sample_read.csv`, and the script checks
  that the sample drawn is the sample that was read.
- RQ32, results of the three tests that could be run. Stage 02 made 136,499 masks. Of the
  capitalised occurrences of the names of a play's own speakers, 99.75% are removed
  (81,504 before, 206 left). Other name-like words are left at 5.3 per 1,000 words (9.7 in
  the cleaned text before the masking), and by the reading of 200 about half of those left
  are names (about 23,500 places, 2.8 per 1,000 words). The nearest part of a part is a
  part of its own play for 40% of the clustered parts in the unadjusted vectors, 35% in the
  whole-part vectors, 29% in a baseline of word counts, and 15% in the site's play-adjusted
  space. The excess over the baseline is 0.194 for Shakespeare's 38 plays and 0.092 for
  the other 386 plays (p = 0.005); in the whole-part vectors the difference is half as
  large (p = 0.20). Plays by Lyly, Dekker, Fletcher and Jonson have an excess of about the
  same size, and *Hamlet* and *The Merchant of Venice* are two of Shakespeare's three plays
  with the smallest excess, so the result does not show recognition of famous plays. Plays
  with more names left do not have a larger excess (rank correlation −0.07, p = 0.17).
- RQ32, a fault found by the script's own check, before publication. The first run of the
  finished script from start to end stopped at an assertion on one pair of spellings. The
  count of speaker names left in another spelling took, of two name words that fit a form
  equally well, whichever Python read first from a set, and that order changes from run to
  run. The name words are now read in alphabetical order. No total was affected, only
  which of two names a place was counted under. The whole computation was then run twice
  with different hash seeds and the 84 items of the result were compared: all are the
  same.
- RQ32, the code of test 4 was tried on made-up vectors, in a case that passes its check
  and a case that fails it. The trial pages say that the vectors are made up and were
  written outside the site (`RQ32_CONTROL`, `RQ32_TRIAL_OUT`). `rq32_control_embed.py
  --check-only` was run here: it builds both texts for the 9,638 parts and both agree with
  the checksums in `rq32_control_texts.csv`.
- Check of the catalogue records (`check_records.py`, read-only; it writes
  `docs/case-studies/record_check.csv` and asserts every count below). Found while RQ31 was
  tested. `data/british_drama_matched_manual.xlsx` names the wrong item of a collected
  volume for 17 entries: 13 in A72473 and 2 in A04633 one item too high, and 2 in A16527
  too low. `data/deep_tcp_british_drama.xlsx` names the right item, and the speakers
  of each text agree with it. As a result 16 texts carry the record (first performance,
  genre, company, roles, plot) of another work of the same volume: 13 in A72473, A04633.3
  (*The Staple of News* with the record of *The Devil Is an Ass*, 1616 for 1626), A16527.1
  and A16527.3. They hold 117 clustered parts, 67 of them under a wrong title. 7 texts of
  the same volumes have no record (57 clustered parts). In a trial made in memory, with the
  right role lists 128 of the 174 parts match a line of the role list (2 now) and 73 have a
  gender (1 now). Also recorded: 4 texts with the roles and plot of an unrelated entry
  (A01052, A07970, A12130, A12151), 4 with a role list that is a fragment or belongs to
  another entry (A04638, A07240, A12143, A13345), 12 pairs of clustered texts that print
  the same speeches (20 texts, 81 parts), and 18 other clustered texts without a record
  although the DEEP file names an entry that the match file holds for another printing (7
  of them First Folio texts; 182 parts). The vectors do not use the catalogue. The step of
  stage 04 that removes duplicate editions reads the titles, so a correction of the titles
  at the source would change which texts are clustered; a correction applied when the
  table is loaded (as in Entry 005) would not. Labels on published pages that are wrong for
  this reason: RQ23 "Turf (The Magnetic Lady…, 1632)"; RQ7 "Townshead (News from the New
  World, 1620)" and three parts "(The Staple of News, 1616)". **Nothing was changed.** A
  report and a question were put to Heejin on 8 December 2026 (correct the records of the
  23 texts by a logged list applied on loading; correct the titles only; or record only).
  His answer is awaited (section 7, item 10). RQ31 and RQ32 say on their pages what the
  wrong records can and cannot affect in their tests. RQ31 repeats its tests with texts
  that print the same speeches counted as one play, and RQ32 repeats test 2 without the
  one such pair that is in its comparison (the two texts of *Every Man in His Humour*).
- Methods page reworded (approved). Section 7, item 9 proposed to replace "canonical
  protagonists are often *low*-typicality blends" (label "Typicality") by "canonical
  protagonists are found at both ends of the scale (case study RQ3)". The proposal was put
  to Heejin on 8 December 2026 and he chose "Reword as proposed". The sentence is changed
  in `code/07_generate_site.py`; "case study RQ3" is a link to that page. Item 9 is closed.
- RQ26 page updated (first published in v1.6.0). (1) The fifth row of its table of
  statements that later tests corrected, and the paragraph under the table, now say that
  the Methods sentence was reworded on 8 December 2026. The script checks that the Methods
  page has the new sentence and not the old one. (2) The page counts the published case
  studies, so its counts change with this batch: 33 studies in place of 29, a row for
  strand H, and a column for the rating "not yet testable". The page now names every rating
  that occurs, gives the meaning of each rating in the words of the index page (the script
  checks them against that page), and says that its counts are those of the site version
  shown. (3) "Three results
  of the last two strands" now reads "Three results of strands F and G", which is what was
  meant.
- `code/case_studies/common.py`: new shared helpers `kmeans_fits()` (k-means fits kept on
  disk in `code/case_studies/.cache`, under a name made from a hash of the matrix and the
  settings; the folder is in `.gitignore`) and `site_adjust()` (the play adjustment of
  stage 04 applied to any matrix with one row for each part).
- `code/07_generate_site.py`: four entries added to the case-study list (strand H); the
  Methods sentence; SITE_VERSION 1.7.0.
- All pages regenerated in one run: stage 07, the record check, the 33 case-study scripts
  (each from start to end) and stage 06. Every script ended without error. Pages outside
  `docs/case-studies/` change only in the version in the top bar, except the Methods page
  (the sentence above), the landing page ("Read 33 case studies") and the Map (an element
  id that the plotting library draws at random, as in every run). Of the 29 case-study
  pages published before, 28 have the same text as before and differ only in the version
  in the top bar; RQ26 differs by the changes above. The four new pages have the same text
  as when each was first built, and all their data files came out the same byte for byte.
  In the rebuild one value of `rq23_lead_and_cast.csv` came out as -0.1023 where the
  published file has -0.1024 (the last place of a rounded number, as in Entry 020); the
  published file is kept. The 2,086 links of the case-study pages were checked. The
  changed part of the RQ26 page, the new group of the index and the Methods sentence were
  viewed in the light and the dark theme, and the figures of the four new pages when each
  page was built.
- Data read that is not in the repository. `data/embeddings_wholedoc.npy`: one vector for
  the whole of each part, from the same embedded text, model and instruction as the site's
  vectors (9,638 rows; the control run of July 2026). It is in the project's data folder
  on Heejin's computer. RQ30, RQ31 and RQ32 read it and stop if it is absent. The nine PDF
  volumes of the catalogue (above).
- Files read on Heejin's computer for this batch, read only: the nine volumes of the
  catalogue; `Reports and Findings/RESEARCH_QUESTIONS.md`; `data/embeddings_wholedoc.npy`
  in his copy of the repository; and the copy of the repository in `Backups` that holds the
  run of May 2026, of which only the part ids and word counts were compared with the
  current table (1,516 of its 12,630 part ids exist in the current table; it kept the names
  but used the original spelling and an earlier assignment of speeches to speakers, so it
  cannot serve as a control for RQ32). Nothing was written into his folders. Work files
  were kept in a scratch folder of the session. Nothing is written to `data/`.
- Sources read on the web on 8 December 2026 (none is in the References folder): Monti,
  Tamayo, Mesirov and Golub, "Consensus Clustering", *Machine Learning* 52 (2003), 91–118;
  Şenbabaoğlu, Michailidis and Li, "Critical Limitations of Consensus Clustering in Class
  Discovery", *Scientific Reports* 4 (2014), article 6207 (the sentence quoted is in the
  abstract); Burrows, "'Delta': a Measure of Stylistic Difference and a Guide to Likely
  Authorship", *Literary and Linguistic Computing* 17.3 (2002), 267–287, with the
  description of the measure taken from Hoover, "Testing Burrows's Delta", *LLC* 19.4
  (2004), from p. 453; Chang, Cramer, Soni and Bamman, "Speak, Memory: An Archaeology of
  Books Known to ChatGPT/GPT-4", *Proceedings of EMNLP 2023*, pp. 7312–7327
  (https://aclanthology.org/2023.emnlp-main.453; the sentence quoted is in section 3.1).
  Criticism read at the stated pages in the References folder: Bradbrook, *Themes and
  Conventions of Elizabethan Tragedy*, p. 61; Doran, *Endeavors of Art*, pp. 219, 230;
  Clemen, *The Development of Shakespeare's Imagery*, p. 120 (checked for RQ25); Wiggins,
  *British Drama 1533–1642*, vol. I, pp. ix, xxi, xxiii, xxiv (printed roman page = PDF
  page + 2).
- Could not be done. The embedding model (`Alibaba-NLP/gte-Qwen2-1.5B-instruct`) could not
  be run for RQ32. The host that serves the model is blocked from the environment in which
  this work is done, and the virtual machine on Heejin's computer has 3 GB of memory. The
  control therefore needs one run on the project's GPU server: `python
  case_studies/rq32_control_embed.py` from `code/`. It embeds every part twice as stage 03
  does and writes `data/rq32_control_embeddings.npz` (about 55 MB, 16-bit numbers). The run
  of July 2026 embedded all parts in 5 m 15 s, so this run should take about eleven
  minutes. When the file exists, `rq32_canon_leakage.py` runs test 4 and sets the rating.
  Whether the file goes into the repository is Heejin's decision.
- Observations, no action taken:
  (1) Why names are left after the masking (RQ32). The step of stage 02 that looks for
  further names (`Pipeline.ner_mask`) leaves a single word alone if the word is in the
  corpus word list, which holds every lower-case form found five times or more. Frequent
  names such as John, Harry and Thomas are in that list. Of the 4,293 name-like forms, 483
  are in stage 02's own lists (33,158 occurrences in the cleaned text, 305 left after the
  masking) and 3,709 are only in the word list (47,484 occurrences, 43,864 left).
  (2) Speaker names in another spelling are not masked (RQ32): 8,992 places in 2,816 parts
  of 434 of the 557 texts (Iohn and John 132, Antony and Anthony 116, Bourbon and Burbon
  100, Antonio and Anthonio 100); 1,005 of them differ only in i and j, u and v or the
  long s. 817 of the 22,835 name words that stage 02 collects contain the long s, which the
  modern-spelling text does not use. The pattern for name words matches capitalised forms
  only. "Jew" is masked as a nation while "Christian" is kept. This is what the second
  masking round of section 7, item 3 would have to cover; it remains not implemented.
  (3) Errors of the modern-spelling text (RQ32). The modern-spelling text that stage 02
  reads (`speech_text` in `data/character_documents.csv.gz`) was set beside the
  original-spelling text (`data/character_table_original.csv`) word by word, in the 4,244
  parts where the two have the same number of words. The modern-spelling text has words
  that are not in the plays. "Wertenberg" occurs 741 times, is left in the embedded text of
  297 texts, and stands where the original has "wert" in 134 of 137 paired places.
  "Actium" occurs 797 times and stands where the original has "action" in 186 of 190
  paired places; stage 02 then masks it as a place, so that Hamlet's "Sute the Action to
  the Word, the Word to the Action" is embedded as "Suit the that place to the Word, the
  Word to the that place". "Beatrice" stands for "beat" in 87 of 101 paired places,
  "Kenned" for "Kent" in 33 of 34, "Due" for "dew" in 56 of 56, "Flaviam" for "Flavia" in
  29 of 29 and "Victoriam" for "Victoria" in 35 of 35. A further count, by
  `code/case_studies/check_modern_spelling.py` (new, read-only, not used by any page),
  found more cases of the same kind: "endue" where the original has "due" (184 of 189
  paired places), "and" where it has "an" (2,847 of 37,230), "God" where it has "got" (338
  of 1,963), "Hope's" where it has "hopes" (334 of 337) and "Fortune's" where it has
  "fortunes" (362 of 365). These words are in the embedded text and so in the vectors. The
  list is what was seen, not a full audit of the modern-spelling text. Nothing was changed.
  (4) The register says that the "consensus-core decision" is "already adopted for the
  typology". This log lists consensus clustering under "Proposed but NOT implemented"
  (section 7, item 3). The RQ30 page reports both. `RESEARCH_QUESTIONS.md` is Heejin's file
  and is not changed.
  (5) The whole-part vectors keep more of the length of a part than the site's vectors
  after the same adjustment: the first five principal components give the length with R²
  0.49 against 0.15 (RQ30, RQ31).
  (6) 102 of the 557 texts have no year of any kind, because they were not matched to a
  record of the Database of Early English Playbooks. They hold 1,468 parts, 426 of them
  clustered parts in 51 texts, which are on the Map and in the clusters and in no count
  that uses time. 51 of the 102 have no title in the table (RQ33).
  (7) Step 3 of the top-level `README.md` says "No chunking — every word of the speech
  contributes". That describes the earlier whole-document run; the current run cuts a part
  into pieces of 1,024 tokens and averages their vectors.
- No data, value or computation of the recorded run changed.

## Entry 022 — 2026-12-08: catalogue records of 23 texts corrected on loading (approved by Heejin); every case study computed again; site v1.8.0

A release of its own, made after batch 6 and before batch 7 of "Make case studies for all of
research questions". It closes item 10 of section 7.

- Approval. Entry 021 recorded that 23 texts in three collected volumes are joined to the
  wrong catalogue entry, and three courses were put to Heejin. On 2026-12-08 (12:25 UTC) he
  chose "Correct the records after batch 6". The option read: "Each text takes the record
  your DEEP file names, as a logged list applied on loading; clusters stay; I rerun every
  study and report any reading or rating that changes." The approval covers these 23 texts
  and nothing else (see "Not corrected" below).
- What was wrong. `data/british_drama_matched_manual.xlsx` (the match file) joins each
  catalogue entry to one text id. For 17 entries the id names the wrong item of a volume:
  13 in A72473 and 2 in A04633 (two volumes of Jonson's *Works*) one item too high, and 2 in
  A16527 (Alexander's *Monarchic Tragedies*) one item too low. So 16 texts carried the
  title, date, genre, company, role list and plot of another work of the same volume, and 7
  texts had no record, because theirs was joined to another text.
  `data/deep_tcp_british_drama.xlsx` (the DEEP file) names the right entry for each text,
  and the speakers of each text agree with it (`code/case_studies/check_records.py`, check
  1; the evidence for each text is in `docs/case-studies/record_check.csv`).
- The rule. Each of the 23 texts takes its own row of the DEEP file. (1) Every column of the
  table that is a column of the DEEP file takes the value of that row: 119 of the table's
  143 columns. (2) The catalogue title takes the row's `bd_title`. (3) The plot is written
  with single spaces, as stage 02 writes every plot. (4) The marker "not in BritDrama"
  counts as empty. (5) Three columns that record the earlier join of the entry
  (`brit_drama_number_deep`, `deep_match_count`, `deep_match_status`) take the values of
  the entry's row in `data/metadata.xlsx`, and three others (`stc_deep`, `TCP_deep`,
  `EEBO`) are empty, as they are for the other items of these volumes. No value is typed by
  hand: every value is read from the three files. `code/build_record_corrections.py` (new)
  builds the list and stops if a check fails: the 23 texts are those of check 1; the DEEP
  file has exactly one row for each; for the 21 texts with an entry the title, roles, plot
  and stage directions of the DEEP row are those of the match file's entry with the same
  number; and the same rule, applied to the texts that are joined to the right entry, gives
  back the values that the table has.
- The list. `data/catalogue_record_corrections.json` (new). For each text it holds the
  title, the catalogue number, what was wrong ("carried the record of another work", 16
  texts; "had no record", 7 texts), the record that was carried, the evidence, the source
  row, the columns that changed and the whole record. Nothing else was written to `data/`,
  and no source file was changed.
- Where it is applied. `utils.apply_record_corrections` (new) is called after each reading
  of the table: in stage 06 (`06_visualize.py`), in stage 07 (`07_generate_site.py`) and in
  the case studies (`case_studies/common.py`: `read_table` and `load`, which can also read
  the table without the correction, and two scripts that read the table themselves, RQ6 and
  RQ33). The titles approved in Entry 005 (`data/manual_metadata_fills.json`) still take
  precedence on the site.
- Choices made within the approval. They are recorded so that Heejin can change them.
  (1) *Mortimer His Fall* (A72473.21) and *The Sad Shepherd* (A72473.24) are not in the
  catalogue file. Their DEEP rows carry the marker "not in BritDrama". The two texts take
  those rows: the title, Jonson as author, 1637 as the date of first production (the rows
  read "1637 [1595-1637]" and "1637 [c.1612-1637]"), the genres History and Comic Pastoral,
  the company entry "Unacted", no catalogue number, no role list and no plot. Before, they
  carried the records of the entertainment at Bolsover (1634) and of *A Tale of a Tub*
  (1633). The other course would be to leave the two texts without a record and so without
  a date. This is item 12 of section 7.
  (2) Ten of the 23 texts have a title from Entry 005, and those titles stay. The titles
  shown on the site change for the other 13 texts (67 clustered parts stood under a wrong
  title).
  (3) The print year follows the DEEP row as every other column does. It changes for three
  texts: *Croesus* (A16527.1) 1604 for 1607, *Mortimer His Fall* 1640 for 1641 and *The Sad
  Shepherd* 1641 for 1640. The studies date a text by its first performance where one is
  given, as these three are.
  (4) For *Pan's Anniversary* (A72473.14) the DEEP column of first performance reads "1620
  [Jun 19(?)] [incorrect]" and the catalogue's own column reads 1621 [Jan 6]. The studies
  read the DEEP column, as for every text, so the text is dated 1620.
- The 23 texts (text id; catalogue number; title on the site before, if it changed, and
  now; year of first performance before and now; clustered parts).
  A04633.2; 1810; The Devil Is an Ass; none, now 1616; 17.
  A04633.3; 2174; The Staple of News; 1616, now 1626; 22.
  A16527.1; 1425; Croesus; 1607, now 1604; 12.
  A16527.3; 1552; The Alexandraean Tragedy; 1607 both; 16.
  A16527.4; 1553; Julius Caesar; none, now 1607; 11.
  A72473.4; 1813; Christmas His Masque; none, now 1616; 2.
  A72473.5; 1822; Christmas His Masque, now Lovers Made Men; 1616, now 1617; 2.
  A72473.6; 1814; The Vision of Delight; none, now 1617; 3.
  A72473.7; 1854; The Vision of Delight, now Pleasure Reconciled to Virtue; 1617, now 1618; 2.
  A72473.8; 1865; Pleasure Reconciled to Virtue, now For the Honor of Wales; 1618 both; 5.
  A72473.9; 1921; For the Honor of Wales, now News from the New World Discovered in the
  Moon; 1618, now 1620; 5.
  A72473.10; 1987; News from the New World, now The Gypsies Metamorphosed; 1620, now 1621; 10.
  A72473.11; 2004; The Gypsies Metamorphosed, now The Masque of Augurs; 1621, now 1622; 6.
  A72473.12; 2034; The Masque of Augurs, now Time Vindicated to Himself and to His Honors;
  1622, now 1623; 0.
  A72473.14; 1971; Pan's Anniversary; none, now 1620; 3.
  A72473.15; 2132; Pan's Anniversary, now The Masque of Owls; 1620, now 1624; 1.
  A72473.16; 2156; The Masque of Owls, now The Fortunate Isles and Their Union; 1624, now
  1625; 0.
  A72473.19; 2404; Love's Welcome at Welbeck; none, now 1633; 3.
  A72473.20; 2439; The King's Royal Entertainment at Welbeck, now at Bolsover; 1633, now
  1634; 4.
  A72473.21; no entry; The King's Royal Entertainment at Bolsover, now Mortimer His Fall;
  1634, now 1637; 1.
  A72473.22; 2385; The Magnetic Lady; none, now 1632; 18.
  A72473.23; 2403; The Magnetic Lady, now A Tale of a Tub; 1632, now 1633; 17.
  A72473.24; no entry; A Tale of a Tub, now The Sad Shepherd; 1633, now 1637; 14.
  Together 236 parts, of which 174 are clustered. Seven texts have a year of first
  performance for the first time, and two stand in another decade (A04633.3 and A72473.9).
  `docs/case-studies/record_check.csv` gives the same list with a column "status" and with
  the record that each text carried.
- What did not change (checked on the table with and without the correction). The 24
  columns of the table that describe a part and not its text (among them the cluster, the
  typicality, the two Map coordinates and the text of the speeches) are the same in all
  9,638 rows. No row outside the 23 texts differs in any column. The vectors do not use the
  catalogue. The set of 6,466 clustered parts, the cluster of every part and the two spaces
  that the case studies build from the vectors are identical. Stages 01 to 05 were not run.
- What changed in the table. Clustered parts with a role line: 4,781 (4,655 before). With a
  gender tag: 3,228 (3,156; women 993 for 969, men 2,235 for 2,187). With a rank tag: 2,676
  by the rule of RQ4 (2,620) and 2,664 as RQ30 and RQ31 count them (2,610). With a genre:
  5,968 (5,911), under 39 labels for 38. With a company: 4,238 (4,202). With a year: 6,097
  (6,040). Of all speaking parts, 83.6% belong to a text with a date of first performance
  (82.9%). Texts without any year: 95 (102). Texts with a catalogue number: 453 (448), with
  448 different numbers (447).
- The new tags were read by hand. The gender and rank tags are made by rules from the role
  lines, so the corrected role lists give new tags. Gender: 73 new tags; 70 are right and 3
  are wrong (a chorus tagged as a man, A16527.1; a captain and an apothecary tagged as
  women, A16527.3 Lysimachus and A72473.22 Item). In each the scanned role list runs on into
  the next line. Rank, rule of RQ4: 57 new tags; 35 are right, 13 are wrong and 9 are
  doubtful. In 8 of the 13 the rule takes a title in a possessive or a nickname for the
  part's own ("Lady Tailbush's gentleman usher" is read as a noble); in 5 the line runs on.
  Rank, rule of RQ28: 54 new tags; of the 10 servant tags none is wrong and one is doubtful;
  of the 44 tags of other ranks 9 are wrong and 8 are doubtful. The tags are left as the
  rules give them. A hand correction of single tags is not part of the approval, and the
  same rules are applied to every text. The pages of RQ4, RQ27, RQ28 and RQ29 say so.
- The site (stages 06 and 07 run again; presentation only). The pages of the 174 clustered
  parts show the corrected title, catalogued year, year of first performance, genre, play
  type, company, catalogue number and plot summary. (A character page does not show the
  role line; the case studies read it from the table.) The rosters and the lists of typical
  members on the cluster pages show the corrected titles and years; for example Wittipol of
  *The Devil Is an Ass* stands at 1616 where he stood at 1631, the print year of the
  volume. On the cluster pages no badge, no year of establishment and no prototype changed.
  The count of dated members rose by 0 to 5 in each cluster, 57 in all. The range of years
  of 15 clusters ends at 1640 where it ended at 1641: 29 parts of the five texts of A72473
  that had no record were shown at the print year of the volume, 1641 (a display date of
  Entry 005), and now stand at their year of first performance. The median of the
  historical profile of clusters 3, 9 and 20 moved by one year. The strips of each cluster
  page that compare its dates, genres, companies, playhouses and play types with the
  corpus were computed again, and their figures moved by small amounts. The corpus share
  of dated members before 1590, which those strips print, is 8% where it was 9% (8.5%
  against 8.6%: the same 518 members among more dated members), and the share after 1625
  is 32.3% (31.8%). The Methods page counts 6,097 dated members (6,040) and 369 characters
  that carry a parent-volume print year as a display date (426). It says in that sentence
  that the published report counted 6,040 before this correction, and it has a new
  paragraph, "Corrected catalogue records". The interactive Map carries the corrected
  titles and years. `SITE_VERSION` is 1.8.0.
- The case studies. All 33 scripts were run again. RQ1 and RQ15 use nothing that the
  correction changes, and their pages and tables came out the same but for the version
  number in the top bar. Each of the other 31 pages carries a note dated 8 December 2026,
  placed after the Finding, which says what changed on that page; `common.records_note`
  writes it, and the page fails to build if a phrase that the note says the page now prints
  is not on the page. Many of the earlier scripts stated results in typed sentences that no
  check protected. For each such sentence a check was added to the script (RQ2 to RQ12,
  RQ14, RQ17 to RQ21, RQ23, RQ24, RQ28, RQ29), so that the page cannot be built if the
  sentence stops being true. After the run, the Finding of every page was compared word by
  word with the published one, and every figure of a Finding that differs is named in the
  page's note with the figure it replaces. The summaries of RQ27 and RQ28 on the index of
  the case studies were changed to match their pages. No rating changed.
- Two full runs. The whole rebuild (stage 07, the record check, the 33 scripts, stage 06)
  was made twice, the second time with another hash seed of Python (`PYTHONHASHSEED=7`).
  Every step ended without error. Of the 6,573 files of `docs/`, 6,560 are the same byte
  for byte in the two runs; 12 pages differ only in their dated note, which was edited
  between the runs; and the interactive Map differs only in the element id that Plotly
  generates anew on each run. Afterwards stage 07, RQ17 and RQ27 were run once more for the
  changes named under "Checks added". Last, RQ2, RQ17 and RQ27 were run a third time into a
  scratch folder, with a hash seed that Python chose at random and with the change to
  `common.py` named under "One change to the shared code"; the three pages and the three
  tables came out the same byte for byte as the committed ones. The record check was run
  again after two of its comments were corrected, and its table came out the same. One
  value of `rq23_lead_and_cast.csv` in a row that
  the correction does not touch (King John of *The Troublesome Reign*) is written as
  −0.1023 where the published file has −0.1024. It is the last place of a rounded number,
  and it came out as −0.1023 in the rebuilds of Entries 020 and 021 too, where the
  published file was kept. Eight other rows of that file change with the corrected
  records, so the file is committed as the run wrote it.
- Readings and statements that changed. Everything else moved in a late decimal or not at
  all; the notes on the pages give the figures.
  RQ31 (strong). In test 5, without the play adjustment, adding the two measures no longer
  helps on gender: the interval of the lead runs from −0.001 to 0.012, where it ran from
  0.0003 to 0.013 and was marked as on the line. It helps on author and decade as before,
  and after the play adjustment the reading is the same as before.
  RQ30 (weak). The interval of the difference for gender runs from −0.012 to 0.144 (−0.002
  to 0.157), and 95.9% of the half-samples give a difference above zero (97.6%). The words
  "both narrowly" are taken out of the finding and the verdict.
  RQ27 (promising). Two results on widening moved. One test fixed in advance crossed the 5%
  line: the fall in the likeness among men's parts across the decades has p = 0.043
  (0.069). One count added after the first results came near that line: in clusters drawn
  from equal numbers of women's and men's parts, the kinds of women's parts rise by +0.61
  per decade, p = 0.064 (+0.37, p = 0.270). The same count rises for men's parts (+0.53, p
  = 0.009), and the difference between the two does not change (p = 0.75). The finding said
  "Nothing widens between the 1580s and the 1630s". It now says that the two tests fixed in
  advance show no widening, and that the added count rises a little for women's and for
  men's parts alike and is near the 5% line for women's parts. The verdict on that claim
  reads "not supported by the tests fixed in advance", and the count is recorded as a lead.
  The readings of the other three claims and the rating are the same. This row of the table
  was found by a screen of every changed number on every page (see "Checks added").
  RQ16 (promising). The follow-up test within authors gives p = 0.055 (0.023); seven of the
  eight authors still go the same way. The verdict no longer says that the boy-company
  difference holds in three comparisons.
  RQ22. A count added after the results, the tragicomedies with a part in both the lowest
  and the highest tenth, is 21 of 27 (22), p = 0.062 (0.036); the page says that it is no
  longer below 0.05. The planned comparison has p = 0.019 (0.006).
  RQ32 (not yet testable). With other baselines of word counts the page said that p was
  below 0.05 in every row; in two of the five rows it is now 0.055 and 0.051 (0.047 and
  0.048). The p of the test as fixed is 0.0025 (0.005).
  RQ13. The interval of the atypicality break ends at 1605 (1619). The two breaks explain
  1.1% and 0.4% of the variation (1.0% and 0.3%). Five of the six names in the list of the
  most novel characters are new. The break years and their p are the same.
  RQ9. The interval for clowns now reaches zero (−1.8 to +0.005 years; it was −1.9 to −0.1),
  so the finding names clowns beside revengers and messengers.
  RQ25. The page said that the Falstaff of *1 Henry IV* is novel for his date (83%). The
  same rule now gives 53%, and the page no longer calls him novel (see the next item).
  RQ18. Shylock's novelty percentile is 43% where the page had 60%, though his record and
  the parts earlier than his did not change (see the next item). No reading rested on it.
  RQ5. The cluster whose dates differ most from those of the corpus is 20 Conjurers, witches
  & physicians, median year 1610 (it was cluster 19, 1608). As before, no cluster differs at
  the corrected level.
  RQ24. The share of parts that are small falls with date at −0.09, p = 0.060 (−0.10, p =
  0.048). The page said before, and says now, that this share falls less clearly than the
  number of small parts.
  RQ33 (promising). 83.6% of the parts have a date of first performance (82.9%), and 95
  texts have no year (102). *The Devil Is an Ass* is no longer named among the well-known
  plays without a year; *Every Man in His Humour* is named in its place. The first tenth of
  a cluster's members moves by 7 years at the catalogue's rates (6; 6.5 against 6.2).
  Smaller changes of a printed figure: RQ28, the servant scores higher than the master in
  89% of 284 pairs (88% of 280; to one decimal 88.7% against 88.2%), the early third of the
  plays runs up to 1601 (1600) and the period axis is right 75% of the time (77%); RQ12, V
  prints 0.10 (0.11); RQ14, p = 0.66 (0.42); RQ17, Shirley within decades p = 0.041
  (0.057), same reading, and Chapman's first cluster within decades p = 0.048 (0.051), on
  which no statement rests; RQ21, the area under the curve 0.83 (0.82); RQ23, p < 0.001 (p
  = 0.001); RQ20 and RQ26, Sir John is the 10th nearest of 4,407 later characters (4,350).
  Labels that were wrong and are right: RQ7, three parts of *The Staple of News* stand at
  1626 (1616), and Townshead is a part of *The Gypsies Metamorphosed*, 1621 (shown under
  *News from the New World*, 1620); RQ23, Turf is the largest part of *A Tale of a Tub*,
  1633 (shown under *The Magnetic Lady*, 1632).
- Why a p near 0.05 fell on the other side of the line. There are two causes.
  (1) The data of the test changed a little, and the test has no random part. RQ16: the
  signed-rank test is over eight authors. Jonson, whose texts were corrected, has ten dated
  plays for adult companies where he had nine: *The Devil Is an Ass* and *The Magnetic
  Lady* are added, and *The Sad Shepherd*, which had stood under the record of *A Tale of a
  Tub*, is taken out as unacted. His difference is −0.34 for −0.27, and he is the one
  author who goes the other way. RQ24: the correlation is over 410 dated plays for 403.
  (2) The random draws changed. Several studies draw all their random numbers from one
  stream, and several use sets that depend on dates (shuffles within decades, samples of
  earlier parts). When seven texts get a date and two another decade, every later draw of
  the stream is another one. RQ32 and the checks within decades of RQ17: the tested
  differences are identical, and only the shuffles differ. A figure for one part that rests
  on a few random samples can move a long way (RQ13, RQ18, RQ25).
  In RQ22 and RQ27 both causes act: the sets changed (one more comedy and one more tragedy;
  72 more parts with a gender tag), and the draws are other ones. The same holds for the
  two intervals that now reach zero (RQ9, RQ31). A p between about 0.02 and 0.10 on these
  pages is near the line, on whichever side it prints.
- Checks added on this day. None was fixed in advance, and each is marked so on its page.
  RQ9: a second interval that resamples the earlier characters with all their links, where
  the first resamples links. With it the intervals of all six types overlap.
  RQ13: the list of the most novel characters under four other random samples. The list
  depends on the sample; the break years do not.
  RQ18: the table of eight famous parts gives the lowest and the highest novelty percentile
  of five draws (for Shylock 43% to 63%). The comparison of Shakespeare's plays with the
  others gives the same answer in all five.
  RQ25: novelty, as that page fixed it, rests on one random sample of 100 earlier parts for
  each part. The table of the three Falstaff texts now also gives the lowest and the highest
  place in twenty other samples and the place when the value is averaged exactly over all
  samples. For the Falstaff of *1 Henry IV* these are 37% to 82% and 68%; for the Falstaff
  of *2 Henry IV* 5% to 50% and 11%. The same calculation on the table without the
  correction gives 68% and 11% as well, and 41% to 87% for the first: the published 83% was
  one sample among many. Over all parts one sample is enough: test 29a gives −0.61 with the
  sample and −0.71 with the averaged value.
  RQ27: the two counts of kinds in clusters drawn from equal numbers rest on 20 random sets
  of clusters. The widening test is run again with ten other draws of the sets (seeds 1 to
  10, each draw with a generator of its own, so that no other figure of the page depends on
  the check). Women's parts: the rise runs from +0.43 to +0.73 per decade and p from 0.032
  to 0.177, below 0.05 in 2 of the 10. Men's parts: +0.32 to +0.56, p from 0.010 to 0.139,
  below 0.05 in 8. Women's minus men's: p from 0.397 to 0.938. The same test on the table
  without the correction (`rq27_female_roles.py --as-first-joined`, a new switch that
  prints the tests and writes nothing) gives for women's parts +0.27 to +0.55, p from 0.099
  to 0.398, below 0.05 in none of the 10, and for men's parts +0.35 to +0.55, p from 0.011
  to 0.114, below 0.05 in 6. So the corrected records, which add 24 women's parts in plays
  of 1604 to 1633, raised the count for women's parts a little, and the draw of the sets
  matters about as much. The page reads the count as a lead and not as a result.
  A screen of every number. After the two full runs, every number of every case-study page
  that differs from the published page was listed if it moved across 0.05 or 0.10, or by a
  factor of two or more with one of the two values at or below 0.2. Forty-one such places
  were read. Two had not been named in a note: the RQ27 count above, and one p of RQ17
  (Chapman's first cluster within decades, 0.048 for 0.051). Both are named now.
- One change to the shared code, on which no published figure depends.
  `common._role_index` keeps the role list of each text, once read, for the next use. It
  was kept by text id alone. A process that read the table first without and then with the
  corrected records would so have used the earlier role lists of the 23 texts a second
  time. Only `check_records.py` reads both tables in one process, and it empties the store
  between the two readings (it still does). The fault was found in a check made by hand,
  which counted 36 new gender tags in the 23 texts where there are 73. The lists are now
  kept by text id and by the role list itself. With the change, both tables read in one
  process give 4,655 role lines, 969 women's and 2,187 men's parts without the correction
  and 4,781, 993 and 2,235 with it, the counts given above. Every text has one role list
  in each table, so the change cannot alter a script that reads one table; the third run
  of RQ2, RQ17 and RQ27 named above was made with it.
- Links and appearance. All 2,122 local links and file references on the pages of
  `docs/case-studies/` were checked; none is broken. The new table and the note of RQ27 and
  the new paragraph of the Methods page were looked at in the light and the dark theme, and
  the pages of Mortimer (*Mortimer His Fall*) and of Turf (*A Tale of a Tub*) in the light
  theme.
- One statement that was inexact when first published, found in this work and corrected.
  RQ9 said that the intervals of the six types overlap. The Vice's interval lay below those
  of clowns, lovers, messengers and kings then, and it lies below those of clowns and kings
  now. The finding says so, and gives the second interval beside it. The conclusion (the
  data do not establish a tempo of imitation for each type) and the rating are the same.
- Not corrected, because the approval does not cover it. All of it is recorded in Entry 021
  and in `record_check.csv`. Four texts whose roles and plot are those of an unrelated entry
  (A01052, A07970, A12130, A12151). Four texts whose role list is a fragment or belongs to
  another entry (A04638, A07240, A12143, A13345). Eighteen other clustered texts that have
  no record although the catalogue has an entry for the work, joined to another printing;
  seven of them are First Folio texts. Twelve pairs of clustered texts that print the same
  speeches. The author's name for the 23 plays of Entry 019: those are plays by Ford,
  Marston, Nabbes, Chapman, Shirley, Middleton and *Gorboduc*, a different set from the 23
  texts of this entry, and Heejin decided to leave them as they are.
- Observations, no action taken.
  (1) Eight texts of Jonson's *Works* of 1616 (A04632.3, .5, .6, .12, .14, .20, .26 and .27;
  97 parts, 69 of them clustered) carry the print year 1640 in the table. Each has a date of
  first performance, so no study dates them by 1640; the catalogued year of RQ12 and the
  Map's decades do use it.
  (2) The four texts with an unrelated entry (A01052, A07970, A12130, A12151) are four of
  the 23 plays of Entry 019 that have a number in place of the author's name. Their date of
  first performance is equal to their print year (1639, 1640, 1640, 1640). A reading that
  was not checked against the catalogue: the whole row of each in the DEEP file is shifted,
  so that the author and the date are wrong as well as the roles and the plot.
  (3) Four of the corrected texts now share their catalogue number with another printing of
  the same work in the corpus: *Croesus* (A16527.1 and A16564.1), *Lovers Made Men* (A72473.5
  and B14287), *Time Vindicated* (A72473.12 and B00230) and *The Fortunate Isles* (A72473.16
  and A04652). That is right for two printings of one work. With the two printings of
  *Gorboduc* there are five such pairs.
  (4) The rules that tag gender and rank fail in two ways that the new tags show: a line of
  a scanned role list that runs on into the next line, and a title that stands in a
  possessive or in a nickname. The samples read for RQ27 and RQ28 measured the rate of such
  errors in the whole corpus before this correction.
  (5) A figure for a single part that rests on random samples of earlier parts is not
  stable (RQ13, RQ18, RQ25). The pages now show the range or an exact average. The novelty
  measure of RQ13 itself is unchanged.
- Also on the branch that is merged with this release: two earlier commits of batch 7.
  Commit `9bbaeac32` holds the rules of RQ34 to RQ37, fixed before any test, with the
  play-order module, the module of pieces, the server script for the piece vectors and the
  table `docs/case-studies/play_order.csv`. Commit `04541247d` holds unfinished page code
  of RQ34. Together they add seven scripts and one table. No page of the site uses or
  links them, and none of the scripts was run for this release. They belong to the entry
  of that batch, which will record them.
- Files read: the three source spreadsheets named above and the table. Nothing was written
  to Heejin's folders. `RESEARCH_QUESTIONS.md`, which states the share of parts with a date
  of first performance as 82.9%, is his file and is not changed.
- No vector, no cluster and no value of the recorded run changed. The metadata of 23 texts
  changed as approved, on loading.

## Entry 023 — 2026-12-08: case studies RQ34–RQ37 (strand I), all "not yet testable"; three findings about the stored text of the parts recorded (nothing changed); site v1.9.0 (Heejin's request; presentation and new analysis only)

First part of batch 7 of "Make case studies for all of research questions": strand I of the
register, "Change within a play" (RQ34 to RQ37). The register text of RQ34 to RQ53 is in
Heejin's file `RESEARCH_QUESTIONS.md` (added there at his request on 2026-12-07). The file
is not in the repository and was not changed.

- State of the four studies. All four questions are about pieces of a part, and the site
  has one vector for each part. Vectors for pieces have to be made with the embedding
  model. The model could not be run where the studies were made, because the site from
  which it is downloaded cannot be reached from there. So all four pages are rated "not yet
  testable", by a rule that each script fixed in advance. Each page reports beside the
  rating what could be measured without the model: the frequencies of the 200 commonest
  word forms (the list of RQ31) in pieces of 200 words, and for RQ37 the site's own vectors
  of whole parts. Those figures do not rate the questions.
- The run that is needed. `code/case_studies/rq34_piece_embed.py` makes the piece vectors on
  the machine that made the site's embeddings. From `code/`:
  `python case_studies/rq34_piece_embed.py`. It should take about ten minutes after the model
  is loaded. It writes one file, `data/rq34_piece_embeddings.npz` (about 200 MB; a local file
  like the embeddings, too large for the repository), and changes no other file. Before it
  loads the model it puts every part in the order of the play and compares a checksum of
  each text with `docs/case-studies/play_order.csv`; if one differs it stops. After the run
  it checks itself: for the parts whose stored text is already in the order of the play, the
  mean of the new windows must give the site's vector again (cosine of at least 0.99 for at
  least 95% of them). The four studies make the same check when they read the file, and do
  not use a file that fails it. Its option `--check-only` makes the comparison of the texts
  without the model; that was run and passed. The rest of the script was tried with a
  stand-in for the model. With the file in the data folder each of the four scripts makes
  its tests in the site's space, sets its rating by its rule and rebuilds its page. No rule
  and no line of the analysis changes for that. The one file serves all four studies. See
  item 15 of section 7.
- Rules fixed before the tests. Commit `9bbaeac32` (2026-12-08; in `main` since the merge
  of Entry 022) holds the headers of the four scripts: the pieces, the measures, the tests,
  the checks, the named characters with the pages of the critics who name them, and the
  rating rules. It also holds `playorder.py`, `pieces.py`, the server script and
  `docs/case-studies/play_order.csv`. It was made before any test had been run on the real
  texts in any representation. Commit `04541247d` (also in `main` since Entry 022) holds
  unfinished page code of RQ34 and page helpers. Before the rules were fixed the code had
  been tried on made-up vectors only: when the environment variable `RQ34_PIECES` names a
  file of such vectors, the word frequencies are made up as well, so that no real result
  can be seen, and the pages go to a scratch folder. What had been seen before the rules
  were fixed is stated in each header and on each page.
- What the trials on made-up vectors changed before the rules were fixed. (1) A measure of
  movement "against what the other parts of the play say at the same points" needs its
  floor from random orders made in every part of the play at once; with a floor made in one
  part only, parts moved where nothing but chance was in the vectors. (2) A rating rule
  must not give "promising" to a null result that is stable when the measure has not been
  shown to tell the named characters apart; the rule of RQ34 gives "weak" there. (3) A
  score that depends on the length of a part where nothing but chance is in the vectors
  makes a test of two named lists unfair when the lists differ in length (the test of RQ35
  came out below 0.05 in 8% of such trials). RQ35 therefore uses the step share: the share
  of 1,000 random orders of a part's own pieces that give a smaller score. (4) In the
  site's space the pieces of a part spread wider the nearer the part lies to the rest of
  its play, whatever the part says (in the trial, rank correlation -0.44 between the spread
  and the length of the play mean that is subtracted). RQ36 and RQ37 therefore have a check
  that holds the distance from the play equal, and read the spread without clusters from
  the unadjusted vectors. (5) Pieces of twice the size must be exact pairs of neighbouring
  pieces, with an odd last piece left out. The test that compares labelled parts with the
  other parts of their own plays (`pieces.within_play_test`) came out below 0.05 in 4 to 6%
  of 300 trials in which short parts were noisier than long ones.
- **Finding 1: the stored text of a part is not in the order of the play.** Stage 01 builds
  the text of a part from the speeches printed under each form of its speech prefix: first
  all the speeches under one form, then all those under the next, in the order of the column
  `raw_names`. Inside one form the speeches follow the play; across forms they do not. The
  stored text is in the order of the play for 3,566 of the 9,638 parts, for 301 of the 2,867
  parts of 1,000 words or more, and for 229 of the 2,407 parts measured in RQ34. Hamlet's
  speeches are printed under six forms of his prefix; his stored text runs to "The rest is
  silence." and then goes on with the speeches printed under the other forms, and its last
  words are "Mother, mother, mother.", which he says at 0.61 of the way through the play.
  `code/case_studies/playorder.py` reads the place of every speech from the TEI files and
  puts each part in the order of the play. Joined again prefix by prefix, the speeches it
  reads give the output of stage 01 exactly, for all 557 texts. The order of every part is
  in `docs/case-studies/play_order.csv`. Two things on the site use the stored order: the
  "Full speech" on a character page, and the windows of 1,024 tokens that stage 03 cut for
  the embedding, so that a window can hold speeches from different points of a play. The
  vector of a part is a mean over all its windows, so the effect on it is expected to be
  small; the server run will measure it (the pages will then give the cosine between the
  mean of the new windows and the site's vector for the parts whose words had to be moved).
  The four studies cut every piece from the text in the order of the play. Nothing in the
  data, the vectors or the character pages was changed. See item 16 of section 7.
- RQ34 (do characters change in the course of a play, and is change rare outside
  Shakespeare?). Measured with word frequencies, 2,407 clustered parts of six pieces or
  more. Test 1: 24.5% of the parts differ between their first and their last third by more
  than random orders of their pieces give (5% by chance), and 13.5% when what the other
  parts of the play say at the same points is taken out. Test 2: parts in Shakespeare's
  plays do not move more than parts in other plays (p = 0.90 and 0.88): "not supported".
  Test 3: parts in tragedies move more than parts in comedies (p = 0.0015 in the plain
  measure, 0.043 in the local one; 0.042 with 100,000 shuffles): "supported" by the rule,
  with the local value near the line. Test 4: the eight characters that Bradbrook, Doran
  and Bloom name as changing lie higher than the fourteen named as unchanged, not clear of
  chance (p = 0.10): not borne out. Test 5 (the largest part of each play): "not
  supported".
- RQ35 (when a part changes, is the change gradual or sudden?). With word frequencies, 844
  clustered parts of twelve pieces or more, of which 324 move by the test of RQ34. Test 1:
  44 are read as sudden, 58 as gradual and 222 cannot be read either way; among the 102
  that can be read 43.1% are sudden (95% interval 33.3% to 52.8%): "no prevailing shape".
  Test 2: the characters that Bradbrook and Doran name as reversed and those that
  Richardson, Bradbrook and Doran name as developing are not told apart (mean step share
  0.54 against 0.53, p = 0.48). Four of the ten named as reversed and one of the six named
  as developing are too short to be measured.
- RQ36 (are female roles built from a sequence of conventional positions?). The register's
  measures need clusters for pieces and cannot be made yet. With word frequencies, inside
  the 220 plays that have measured women's and men's parts (348 and 692 parts): the pieces
  of a woman's part differ from one another a little more than those of a man's part of
  the same length (difference in the spread V +14.8, which is 3.5% of the mean; 95%
  interval +6.3 to +24.0; p = 0.0025). Whether neighbouring pieces are more alike than
  distant ones does not differ (p = 0.17). Three of the four parts that Sinfield names
  (Desdemona, Cressida, Othello) are in First Folio texts without a catalogue record, so
  they have no gender by the rule; they are described and do not count in the comparison.
- RQ37 (do characters who imitate others resist classification?). The list: clustered parts
  whose line in the catalogue's roles has one of the phrases of RQ29's pattern for a pose,
  a disguise or an alias (268 parts), or the word "parasite" (16; one part has both): 283
  parts in 157 plays. Test W, with the site's vectors of whole parts, inside plays and at
  equal length: the margin between the nearest and the second nearest cluster centre
  differs by +0.0020 (95% interval -0.005 to +0.009; p = 0.56), the fit to the part's own
  cluster by -0.0011 (p = 0.84), the steadiness over the 50 refits of RQ30 by -0.0010
  (p = 0.91): "no difference found". The intervals exclude a difference of more than 12% of
  the mean margin, 4% of the mean fit and 6% of the mean steadiness. In word frequencies
  the pieces of a listed part differ from one another as much as those of the other parts
  of its play (p = 0.60). The register's hand list (Mosca, Face, Brainworm, Vindice) is
  described: four parts are not a test.
- The first runs and the corrected catalogue records. The tests were first run on
  2026-12-08, directly after commit `9bbaeac32`, on the table as it then was. Later the same
  day the catalogue records of 23 texts were corrected (Entry 022). The pages report the
  tests on the corrected records, and no rule was changed between the two. So that the two
  can be compared, each script makes its tests once more on the table as first joined
  (`pieces.first_joined`), and each page says where the two differ. Run again in that way,
  the first runs are reproduced: every figure of RQ34, RQ35 and RQ36 is the same, and so is
  every figure of RQ37 as shown. The margin and the fit of RQ37 differ from the first run in
  the seventh significant digit, because the two runs were made with different numbers of
  processor threads (see "A limit of reproduction" below); every p is identical. One reading
  differs between the two tables. RQ34, test 3: on the table as first joined the local
  measure gave p = 0.052 and the reading by the rule was "in part"; on the corrected records
  it gives p = 0.043 and the reading is "supported"; with 100,000 shuffles the two values
  are 0.048 and 0.042. On both tables the difference in the local measure stands near the
  line, and the page says so. RQ35 reads no catalogue record. In RQ36 the correction gives a
  gender to more parts (376 women's and 994 men's parts for 368 and 975; +14.8 for +14.6,
  p = 0.0025 on both). In RQ37 it gives four more parts a line that the list rule takes (283
  listed parts in 157 plays for 279 in 155; the difference in margin +0.0020, p = 0.56, for
  +0.0025, p = 0.48).
- **Finding 2: two texts of the clustered set are not wholly in English.** The three moving
  parts with the largest step in RQ35 were read after the tests had been run. All three are
  in *Hercules Furens* (A11911, 1561), which prints Seneca's Latin together with the English
  translation; the table holds both as the speeches of one part, the Latin before the
  English, and the step is the change of language. A rule made after that reading
  (`pieces.other_language`): of the word forms of a piece of 200 words, the share that is
  among the 200 commonest forms of the corpus is above 0.42 for 99.5% of the 42,321 pieces;
  a piece counts as not English under 0.30, and a text as not wholly in English with five
  such pieces or more. Two texts meet it: *Pedantius* (A09214), a Latin comedy (all 103
  pieces; 11 clustered parts), and *Hercules Furens* (36 of 110 pieces; 6 clustered parts).
  Elsewhere 14 pieces in eight texts are under the line (Latin verses in civic
  entertainments, the French of Catherine in *Henry the Fifth*). The tests of the rules
  keep these parts, because they are clustered parts of the site. Each page gives its test
  again without the two texts; no reading changes. In RQ34 the six measured parts of
  *Hercules Furens* all lie in the highest quarter of their band in the plain measure, and
  six of the 26 parts in the row of Seneca in its table of dramatists are parts of this
  text (mean +39.7 with them, +23.8 without; highest either way). Nothing was changed. See
  item 17 of section 7.
- **Finding 3: speeches without a speech prefix are stored under the wrong part, or under
  none.** Found while RQ37 was written: the speech in which Mosca praises the parasite
  (*Volpone*, 3.1) was looked for in the stored text of his part, to quote it, and was
  found in the part of Corvino. Cause: `extract_speeches` in `code/01_build_corpus.py` reads
  the speech elements of a text file in order and gives a speech without a prefix to the
  last prefix read. In a text printed in the classical way (Jonson's folios; translations
  of Terence, Seneca, Guarini and Tasso) a scene is headed by the names of the persons in
  it, and the first speech has no prefix, because the first person named speaks it. Stage
  01 gives that speech to whoever spoke last in the scene before. It also drops a speech
  that stands before the first prefix of a file, and it does not read lines that stand
  outside a speech element.
  `code/case_studies/check_speech_prefixes.py` (new; read-only; about two minutes) counts
  the three kinds for every text and writes `docs/case-studies/speech_prefix_check.csv`
  (one row for each text) and `speech_prefix_speeches.csv` (one row for each speech
  concerned). Every figure below is asserted in the script.
  (a) Speech elements without a prefix, given to the last prefix read: 880 speeches, 77,012
  words, 147 texts. Of them 593 open a division of the file and 36 follow a list of names
  inside a division. For these 629 the heading is compared with the part that received the
  speech: the heading names another part for 508 (37,278 words, 46 texts), the same part
  for 37, no part or two equally for 77, and for 7 the last prefix has no part in the
  table. The other 251 follow another stage direction or another speech, and nothing is
  concluded about them.
  (b) Speech elements before the first prefix of a file, dropped: 73 speeches, 14,397
  words, 56 texts. The first speech of *Volpone* is one (229 words).
  (c) Lines outside any speech element, in a division of the file that has speeches: 1,326
  blocks, 162,646 words, 281 texts; 905 blocks (95,287 words) are in scenes, acts or plays
  without divisions. In masques much of this is description. In some files the first
  speech of a scene is transcribed so (the quarto of *The Alchemist*, *Supposes*, the Seneca
  translations).
  By this estimate 508 speeches (37,278 words, 46 texts) are stored under a part that does
  not speak them, and 511 speeches (64,936 words, 119 texts) that a heading gives to a part
  are in no part: 29 of kind (b), 475 of kind (c), and the 7 of kind (a) whose last prefix
  has no part. Among the speeches in no part are the soliloquy that opens *Richard the
  Third* in the Folio text (A11954.23; 309 words) and the first speech of *Volpone*. 165
  clustered parts hold a speech of another part (56 of them for a tenth of their words or
  more) and 400 lack a speech of their own (158); 461 of the 6,466 clustered parts are of
  one kind or the other. 137 texts have such a speech, 113 of them with clustered parts.
  370 of the 508 speeches are in texts of Jonson. Mosca's stored part holds 299 words of
  other persons and lacks 494 of his own; Brainworm's holds 633 (561 are a soliloquy of
  Knowell), which is 19.7% of it, and lacks 342; Face's lacks 129.
  How far the estimate can be trusted. It is a rule of thumb and not an edition; the header
  of the script gives the rule in full. Three checks. The 72 speeches that open a scene of
  *Volpone* (39) or of the folio *Every Man in His Humour* (33) were read one by one, the
  heading beside the first words of the speech: in each, the part that the rule names
  speaks the speech (no edition was collated). *Every Man Out of His Humour* is in the
  corpus in the folio text and in a quarto that prints a prefix before every speech: of the
  30 speeches that the folio headings give to a part, 2 are too short to look up, 1 is
  found in two parts of the quarto, and each of the other 27 is found in the quarto in the
  part that the rule names. Rows of about twenty other texts were read in samples. That
  reading changed the rule three times before the figures were fixed. (1) A speech without
  a prefix that follows a stage direction in the middle of a scene (an entrance, a song, a
  letter that is read) was at first judged by that direction; the speaker differs from case
  to case, so these speeches are now counted and nothing is concluded about them. (2) The
  first name of a heading is read up to the first comma, semicolon or colon, or up to the
  first full stop that ends a word of four letters or more (headings such as "MOSCA.
  VOLPONE." divide the names by full stops); and a list of names inside a division counts
  only in a text that has three or more of them, because a single name before a speech can
  be the name signed under a letter that has just been read (*The Devil's Charter*).
  (3) Lines outside a speech element were added as a third kind, and a heading that names a
  group ("THE SENATE") or begins with a word such as "Song" or "Exeunt" is left unmatched.
  Two counts were corrected after that. Seven speeches whose last prefix has no part in the
  table had been counted as stored under another part; they are in no part (508 and 511,
  where the progress list of the work had first said 515 and 504). And the rows of
  *Volpone* and *Every Man in His Humour* that were read number 72, not 71 as first
  counted. Known errors: where a text prints its title or a long direction before the first
  speech of a division, the part named may not be the speaker; a name can be matched to a
  part with a like name. The counts are too low rather than too high: where a heading fits
  no part nothing is concluded, and a speech that follows an entrance in the middle of a
  scene is not counted (Hieronimo's "Vindicta mihi" in *The Spanish Tragedy*, 330 words
  outside any speech element, is in no part and is not among the 511).
  What it means for the site. Some character pages show speeches of another person under
  "Full speech", and some lack speeches that are among the best known of the part. The
  vectors of the parts concerned were made from those texts. Nothing was changed: to give
  such speeches to the part that the heading names would change the texts of parts, their
  vectors and the clusters, which is a new run and Heejin's decision. See item 18 of
  section 7.
- The four studies and the speeches without a prefix. Each page has a note and gives its
  tests again without the parts that hold or lack such a speech, and again without every
  text that has one (with the means of the bands of length taken again). RQ35, RQ36 and
  RQ37: no reading changes (RQ35: 43.7% and 39.5% sudden among the decided, "no prevailing
  shape" both times; RQ36: V +16.3, p = 0.0005, and +17.5, p = 0.0015; RQ37: every p above
  0.48). RQ34: test 2 reads "not supported" each time. Test 3 reads "supported" without the
  282 measured parts concerned (p = 0.0025 and 0.036). Without the 113 texts concerned (634
  of the 2,407 measured parts) it reads "not supported" (p = 0.095 in the plain measure,
  0.085 with 100,000 shuffles; 0.45 in the local one). That step is severe: it removes 26%
  of the measured parts, and in 33 of the 113 texts the speeches concerned hold less than
  1% of the words. In the texts that have such a speech the difference between tragedy and
  comedy is larger (+21.8) than in the others (+7.8). Whether that comes from the speeches
  in the wrong place or from the kind of text these are, the check cannot say. The finding
  of the page says that the reading rests in part on those texts. Four of the fourteen
  characters named as unchanged in test 4 hold or lack such a speech (Mosca, Volpone, Face,
  Mammon); without them the lists are not borne out either (p = 0.21).
- Additions that were not fixed in advance. Each is marked "not fixed in advance" on its
  page and listed in the header of its script. RQ34: for a p between 0.02 and 0.10, the
  shuffle made again 100,000 times with another seed, given beside the p of the rule; a
  table of the word forms that change most in the named parts that move; tests 2 and 3
  without the eight texts whose catalogue record is still wrong (item 13 of section 7),
  without the two texts not wholly in English, and without the parts and texts of finding
  3. RQ35: two courses drawn (Lear and Edward II, chosen after the tests by a stated rule);
  test 1 without the two texts and without the parts and texts of finding 3; a note that
  the reading of a course and the step share are two measures and differ for one named
  part (the Duchess of Malfi). RQ36: how much of the spread comes from counting words in
  pieces of 200 (the words of every part dealt at random among its pieces, three seeds):
  most of the difference between women's and men's parts is there when the words are dealt
  at random (+8.9 to +9.6 of the +14.8), so it comes from which words women's parts use;
  what the order of the words adds is larger for women's parts by +5.3 to +5.9, with p
  from 0.063 to 0.096 in the three runs, near the line and above it. Also the parts that
  Sinfield names in word frequencies, and the comparison without the two texts and without
  the parts and texts of finding 3. RQ37: the list read by hand (the 16 lines with
  "parasite", every eleventh of the 268 lines of the first rule, and the four lines that
  the correction of the records added): in 2 of 16, 1 of 25 and 1 of 4 the words belong to
  the next person on the scanned list. The list was not corrected by hand. Also test W
  without the two texts, a look at the eight texts whose role list is known to be wrong,
  and the checks of finding 3.
- Statements of the fixed headers that proved wrong in part. They are corrected in notes
  under the rules, and the rules stand as fixed. RQ35: of the daughters of Theophilus in
  *The Virgin Martyr*, one is a clustered part (373 words) and one is not (124 words); both
  are far too short to be measured. RQ37: "Face and Brainworm have no line in the
  catalogue's roles". The catalogue does have a line for Face; in the scanned list the
  project's matching does not find it, so the table gives him none, and the line would not
  meet the list rule either. Brainworm has no line because the folio text of *Every Man in
  His Humour* (A04632.1) has no catalogue record in the table. RQ36 and RQ37: the numbers
  of parts given in the headers are those of the table as first joined.
- The state after the server run, tried before the run. The lines of each script that
  make the page when the piece vectors exist had run only with made-up word frequencies.
  They were run once more with the real results of everything else joined to the results
  that made-up vectors gave for the model's pieces, into a scratch folder, and the four
  pages of that state were read. Three faults were found and corrected: a page with more
  than sixteen tables stopped the script of RQ34; a sentence of RQ34 compared two
  differences by their sign and read wrongly when both were negative; and the section of
  RQ35 on the two texts named the parts with the largest step in the site's space where it
  meant those in word frequencies. No figure of the present pages was touched by this.
- Quotations. The 24 block quotations from criticism on the four pages (Bradbrook, pp. 58,
  61, 62; Doran, pp. 253, 256, 257; Bloom, p. 281; Sinfield, pp. 53, 54, 56; Fallon,
  "Formal Men", *JEMCS* 21.2 (2021), pp. 30, 39, 43; Richardson, *Essays*, fifth edition
  (1797), pp. 35-36, 68; Montagu, *Essay* (edition of 1772), p. 112) were compared with the
  text of the PDF files in the References folder, and with a new reading of the page image
  where the file has a poor text layer or none (Bradbrook, Doran, Montagu). Every
  difference is a fault of the character recognition. Quotations from the plays are
  asserted against the corpus text by the scripts; where the passage is stored under
  another part (Mosca's in Corvino's, Brainworm's in Kitely's) the page says so.
- Figures. RQ34: one bar chart. RQ35: one bar chart and two courses. RQ36 and RQ37: one
  chart each of the differences with their 95% intervals (RQ37: the three differences of
  test W as a percentage of the mean of each measure, so that they stand on one scale).
  `common.line_svg` has a new argument `xstep` (which places of the horizontal axis are
  numbered); the default keeps every earlier figure as it was.
- Other changes to code. `code/case_studies/pieces.py`: `other_language()`,
  `first_joined()`, `first_runs_note()`, `prefix_check()` and `prefix_note()`.
  `code/07_generate_site.py`: four entries in the list of case studies (strand I);
  SITE_VERSION 1.9.0. RQ27 and RQ29 each named RQ36 (RQ34 to RQ37) as "not yet testable";
  those numbers are now links to the new pages, and no word of either page changed. RQ26
  counts the published case studies, so its counts change: 37 studies in place of 33, a
  row for strand I, and five studies rated "not yet testable" in place of one.
- RQ25 and RQ26 otherwise stand as they are. Four of the seven propositions that RQ25 counts
  as "cannot be tested yet" (3, 6, 20 and 32) need a vector for each scene of a part. The
  piece vectors of item 15 are for pieces of 256 tokens, not for scenes, and they do not
  exist yet.
- All pages regenerated in one run: stage 07, the record check, the check of the speech
  prefixes, the 37 case-study scripts (each from start to end) and stage 06. All 41 steps
  ended without error. Of the 6,529 pages published before, 6,525 have the same text as
  before and differ only in the version in the top bar (RQ27 also in the link named above;
  the Map also in an element id that the plotting library draws at random, as in every run).
  Four differ otherwise: the landing page ("Read 37 case studies"), the index of the case
  studies (the count of the ratings and the new group), RQ26 (the counts above) and RQ29
  (the two links). No published data file changed. After the run the running times stated in
  part 10 of RQ34, RQ36 and RQ37 were corrected to those measured in it, and the three
  scripts were run again: nothing else on the pages changed, and the data files of RQ34 and
  RQ36 came out the same byte for byte (for RQ37 see the next paragraph). The 2,328 links of
  the case-study pages were checked. The new group of the index and the changed table of
  RQ26 were viewed in the light and the dark theme, and the figures of the four new pages
  when each page was built.
- A limit of reproduction, found in the rebuild (nothing changed). The table
  `rq37_parts.csv` came out with seven rounded values different in the fourth decimal place
  (four margins and three fits, in 6,466 rows) between the run with four processor threads
  and the run with two. The page was the same byte for byte. The cause is not in RQ37. Every
  case study takes the play-adjusted space from `common.load`, which computes it with the
  functions of stage 04 in 32-bit numbers, and the linear-algebra library sums in another
  order when the number of threads differs. Checked directly: with one, two and four threads
  the unit vectors are the same, and the adjusted space differs in all 9,638 rows, by less
  than 0.0000002 in any coordinate. Test W of RQ37 on the table as first joined gives a
  difference in margin of 0.002541975 with two threads and 0.002541976 with four, which are
  the two values of the first run and of the later runs; every p is the same. So a figure
  that rests on the adjusted space can differ in the seventh significant digit from one run
  or machine to another, and a rounded value in a data file can differ in its last place. It
  is also the cause of the value of `rq23_lead_and_cast.csv` that was noted in Entries 020
  to 022: RQ23 writes −0.1023 with two threads and −0.1024 with four (run both ways to
  confirm; the published file was put back). No reading rests on a digit of that size. The
  committed table of RQ37 is that of the run with two threads, which is the run that built
  the page. A trial that made the last product of RQ37 in 64-bit numbers still left one such
  value, because the space itself differs; the trial was not kept. See item 19 of section 7.
- Files read: the TEI files of the corpus, the table and the embeddings; for the
  quotations, the PDF files of the References folder. Nothing was written to Heejin's
  folders.
- No vector, no cluster, no value of the recorded run and no metadata changed. The two
  checks are read-only, and the case-study scripts write only to `docs/case-studies/`.

## Entry 024 — 2026-12-09 · Catalogue evidence for RQ38–43, site v1.10.0

Six case studies added at Heejin's request. The conditions for inclusion, comparisons, exclusions and ratings were committed in `a0d0ff51b4fb` before measurement. Each generator writes a page and a downloadable table. The shared classifications are in `code/case_studies/role_evidence.py`. The source corpus, metadata and partitions are unchanged.

| Study | Rating | Evidence and limits |
|---|---|---|
| RQ38 | strong | Rank, occupation, age and gender each carried more information about the 25 clusters than labels shuffled among speakers of the same play. The primary normalized mutual information ranged from .032 to .100. All four Holm-adjusted p values were .008. These are overlapping associations. |
| RQ39 | strong | Clown pairs from different plays shared a cluster 40.7% of the time against 4.3% in shuffled assignments. For servants the rates were 6.3% and 4.1%. The individual tests for Vice, fool and parasite did not pass the multiple-test cutoff. Eight early Vices most often occupy cluster 11. Its 169 later matched parts include 29 servants. The study does not identify an act of borrowing. |
| RQ40 | weak | In 94 plays with both prefix kinds, generic parts exceeded named parts in adjusted typicality by .007 (p = .542). The change by decade is sensitive to excluding whole texts with affected speech prefixes. |
| RQ41 | not yet testable | 31 early and 159 later plays supplied a within-play comparison across rank. The estimated decline in the gap in tagged lines is .045 (95% interval −.079 to .174). A rhyming passage printed as paragraphs shows why this is not yet a measure of the true prose share. |
| RQ42 | weak | 75 pairs in 38 plays are closer by .206 on average, against the direction proposed in the register. The two-sided p is .002 in the main test and .060 without affected texts. |
| RQ43 | weak | Thirteen printed allegorical identifications in 12 plays could be linked to corpus parts. Eleven plays had matched human controls. The mean .083 falls inside the .069–.117 control range. The printed entries and their coverage are identified on the page. |

After inspecting classifications, the generators excluded uncertain or run-together descriptions of age and occupation, Vice-Admirals and mentions of someone else's role, the ambiguous prefix “Nun.” used by a messenger, and apparent human controls whose names identify a supernatural role. The pages identify these checks. No rating changed. Each page repeats the test omitting affected parts, affected plays and the partly non-English texts. The six pages and six tables were byte-identical at Python hash seeds 18 and 713.

RQ26, the index and the landing page now count 43 studies. Each new page quotes a corpus passage and identifies the printed page of the criticism. All six figures were checked in both themes at widths of 390 and 1280 pixels. Verification of the reading routes exposed a wrong relative path from the character pages to their clusters. The stage-07 template now points both links to the parent directory. At narrow widths the shared navigation wraps so each menu item remains reachable. All local links were checked. Existing cluster pages keep the previously published order of tied rows, which the local pandas build ordered differently during a trial rebuild. Their text and values are unchanged.

**Catalogue decision.** Heejin confirmed that *Mortimer His Fall* (A72473.21) and *The Sad Shepherd* (A72473.24) keep their DEEP entries. This closes item 12. No record was edited.

## Entry 025 — 2026-12-09 · Comic types and stage position, RQ44–48, site v1.11.0

The fixed rules for these five studies are in commit `83cdcbb43fd9`. Each generator writes its own page and data table, using `comedy_and_stage.py` for shared work. The corpus, catalogue and existing cluster assignments are unchanged.

| Study | Rating | Evidence and limits |
|---|---|---|
| RQ44 | weak | The mean length-adjusted difference in typicality is +.017 for the chosen humour characters relative to the Plautine comparators. The difference changes sign when a play is omitted. |
| RQ45 | weak | Comic casts of equal size show no robust rise in diversity around 1597, 1608 or 1614. The page also compares the 15 printed sketches of 16 people in *Every Man Out of His Humour* with their speeches. |
| RQ46 | weak | The coefficient for exact repetition is −.0014 (95% play-bootstrap interval −.0043 to +.0010). The interval for variation also includes zero. |
| RQ47 | promising | For 18 identified roles, mean cross-play cosine is .115 against .009 in matched sets (p = .001). The scene-ending comparison gives p = .893. The page labels the extended selection from Weimann and the test omitting Falstaff as additional checks. |
| RQ48 | weak | The literal measures of self-explanation rise by .007 statements per 1,000 words per decade (95% interval .001 to .014). The identity-only result is near zero, and an exclusion interval includes zero. |

The five pages and tables reproduced byte-for-byte with Python hash seeds 71 and 91. Source quotations were checked on the printed pages. All local reading routes and the figures in light and dark themes at widths 390 and 1280 were checked. RQ26, the index and the landing page now count 48 studies. Previously published case-study findings are unchanged.

## Entry 026 — 2026-12-09 · Authorship, sequels and the play, RQ49–53, site v1.12.0

The five rule headers were committed at `843df08724b9` before the tests. Each generator produces a page and a downloadable table. `authorship_cases.py` supplies their shared display and exclusion rules.

| Study | Rating | Evidence and limits |
|---|---|---|
| RQ49 | weak | Eight parts in *Henry VIII* have enough speech under both attributed hands. At the 150-word cutoff the same speaker is in the top half in 62.5% of the directional comparisons. The result misses the thresholds across both directions and cutoffs. |
| RQ50 | promising | All four selected sequel series exceed the chance top-quarter retrieval rate in the raw and adjusted spaces. The selection does not establish a difference between authors. |
| RQ51 | promising | Across 247 eligible plays, mean excess similarity among cast members is +.027 in raw vectors and −.051 after play adjustment. Shared language can reflect a topic, setting or dramatic exchange. |
| RQ52 | promising | In 352 measurable plays the mean within-play rank correlation between distinctive speech and mentions in the catalogue plot is −.132. It is −.073 after accounting for words spoken. |
| RQ53 | promising | Cluster 10 has the highest proportion of high-rate parts in all eight checks. In the main test the proportion is 39.8%. The group includes 34 female and 29 male roles with catalogue tags. The word list cannot establish where the rhetoric was learned. |

All five pages and data tables were identical at Python hash seeds 11 and 17 with BLAS and OpenMP limited to one thread. All local destinations were checked, alongside the five figures in both themes at widths 390 and 1280. RQ26, the index and the landing page now count all 53 registered questions. Source metadata and cluster assignments are unchanged.

## Entry 027 — 2026-12-09 · GPU tests for RQ32 and RQ34–37, site v1.13.0

Heejin authorized both GPU runs. They used the project’s cached gte-Qwen2-1.5B-instruct model, CUDA in bfloat16, PyTorch 2.11.0+cu130 and Transformers 4.49.0. The container's default Transformers 5.13 could not run this model’s cache interface. Both analyses were rerun with the repository's supported Transformers series in an isolated environment. The input documents and existing vectors matched the local copies by SHA-256. The approved tests used the 9,638 original part IDs and verified checksums for every input text.

| Artifact in the private project data folder and on the project server | SHA-256 | Check against the stored run |
|---|---|---|
| `rq32_control_embeddings.npz` | `27c44971175e35c42c811b8d22dd3cd4f55e7e672a48b07ff440cc58df08e4ac` | All 9,638 masked vectors had cosine ≥ .99 to their July counterparts. The run embedded 15,734 masked windows and 15,850 with names. |
| `rq34_piece_embeddings.npz` | `fff4f4ff3db81991b1e000b10ec6599123362594b2df6a6dae80507f40a73cdd` | All 308 eligible unchanged-order parts passed .99 (lowest .99950). The run embedded 9,000 windows and 43,285 shorter pieces. |

| Study | Previous rating | New rating | Result under the published rule |
|---|---|---|---|
| RQ32 · names | not yet testable | promising | Restoring names raises the share whose nearest neighbour is in the same play from 39.6% to 59.4% in the raw space, and from 15.1% to 27.8% after play adjustment. The difference in the size of this effect for Shakespeare relative to other plays is uncertain in the decade-stratified test (p = .196). Recognition of the canon cannot be established from this control. |
| RQ34 · movement | not yet testable | weak | Of 2,441 parts, 40.6% move more than shuffled pieces predict. The share falls to 15.9% after accounting for movement in the rest of the cast. The main Shakespeare comparison gives p = .173 and the local comparison p = .182. |
| RQ35 · shape of change | not yet testable | weak | Among 869 eligible parts, 536 move, 109 meet the sudden-change rule and 128 the gradual rule. The other 299 moving parts meet neither. Among classified movers 46.0% are sudden (95% interval 39.6–52.6%). |
| RQ36 · sequence of positions | not yet testable | weak | In 226 plays the female-minus-male switching difference is +.0120 (p = .25). Both groups show recurring directions of movement. Neither fixed check supports a gender difference. |
| RQ37 · imitators | not yet testable | weak | 188 listed parts are compared with 646 roles in the same 126 plays. The estimated excess spread is .01694 (95% interval −.00041 to .03423, p = .0815). Neither doubling the piece length nor adjusting for local cast movement crosses .05. |

RQ26, the study index and the landing page were regenerated. Earlier references on RQ27 and RQ29 now point readers to the completed piece analyses. Whether a heroine is speaking under a disguise still requires annotations. The two embedding files remain local; the site publishes the aggregate findings, data tables, scripts and checks. The GPU container was returned to its prior stopped state after both jobs finished and the output copies were verified.

The source files and corresponding pages for RQ25 and RQ26 distinguish a whole-part vector on the map from the new 256-token pieces. Those pieces can cross a scene boundary and carry no annotation for addressee, soliloquy or disguise. RQ25’s scorecard includes the same qualification. These cross-references do not change the earlier ratings.

The older RQ32 word-count comparison has equally frequent words at its vocabulary cutoffs. Default sorting on the local ARM processor selected different words from the earlier Linux build and changed six nearest neighbours at 5,000 words. The selected tied forms for the 1,000-, 5,000- and 20,000-word vocabularies are now frozen in `code/case_studies/rq32_tfidf_ties.json`. This reproduces all 494 published play rows and their 18 original columns and retains the published 20,000-word sensitivity p of .051. The GPU tests keep their original cutoffs. The RQ32 play table includes the new masked and named results for each space. The decade-stratified test and the separate group bootstrap answer different questions; the page gives both.

The RQ34 and RQ35 analyses and exported rows reproduced at Python hash seeds 11 and 17. Their word-frequency rows remain as published. For RQ37, excluding all texts affected by a misassigned prefix changes the nominal p to .0445. Removing only affected parts gives .0775, and excluding partly non-English texts gives .0655. The rating follows the fixed primary test and both prespecified checks.

At phone widths long generator paths now wrap, and wide study tables scroll inside the article. Desktop tables retain their existing layout.

The 50 whole-part refits for RQ37 place 10.8% of parts below Mosca in steadiness; the previously published refits placed 9.7% below him. Both put him below the median. The generator reports the two values and checks the descriptive comparison it makes. Across all 6,466 parts, the old and new steadiness estimates correlate at .9891. This refit difference does not affect the prespecified test of piece spread.

RQ36 and RQ37 each reproduced under two Python hash seeds, including two complete sets of 50 refits for RQ37. The ancillary whole-part steadiness comparison changes from −.0010 (p = .91) in the prior release to +.0009 (p = .92). Omitting affected texts changes it from −.0017 (p = .87) to +.0004 (p = .97). These small changes in sign do not alter the inference. This comparison is distinct from the piece-spread sensitivity above.

## Entry 028 — 2026-12-09 · Presenting findings from the plays, site v1.13.1

At Heejin’s request, readers now enter the collection through findings from the plays. All 53 entries have headlines that name a result, an interpretation or a limit of the available material. An expandable note explains the evidence labels. Each study retains its existing address, with its identifier and analysis script available in the reading notes.

The evidence labels describe how far the comparison supports the proposed pattern. The 8 findings previously rated strong are labelled “Well supported”, the 23 promising ones “Tentative”, and the 19 weak ones “Limited support”. One study needs more data and two offer interpretations. This release changes the presentation. The analyses, their underlying data and the earlier decisions remain as recorded above.

## Entry 029 — 2026-12-09 · Hamlet conference presentation, site v1.14.0

At Heejin’s request, the website hosts an English and Korean conference presentation on clustering, genealogy and Hamlet. Readers can enter through the homepage, the site navigation or the Hamlet section of the earlier-characters study. The talk connects the corpus and site walkthrough to Hieronimo, Planet and the later revengers. Its manuscript and slides draw on the same text. The numerical comparisons come from the published studies, and the deck identifies proposed experiments as future work.

## Entry 030 — 2026-12-10 · Landing page, menu and footer, site v1.15.0

At Heejin’s request, the landing page, the menu and the footer of the site were changed. This release changes presentation only. No number, table, figure or text of a cluster, character or case study page changed.

- **Landing page.** The block that linked to the presentation is removed; the presentation is reached from the Case studies page. The four main pages (Map, Clusters, Case studies, Methods) are shown as four filled cards, each with a picture of the page, its number and name, the description it had before, and a button. A contact block names Heejin Kim alone, with his university address and academic page as printed on the Center’s causal inference site, and a button to the homepage of the Digital Humanities Engineering Center. The cards and the contact block follow the “Inside the site” and “Contact” sections of that site. The paragraph “Data & method in brief” moved to the Methods page.
- **Menu.** The GitHub item is removed from the menu on every page.
- **Footer.** Every page now ends with the same footer: the name of the site, Heejin Kim and his posts, the Center, and links to the contact block and to the sources. It replaces the earlier footers, which differed by page type and named the generating script.
- **Methods page.** A section “Sources and code” holds the source paragraph from the landing page (EEBO-TCP, Wiggins and Richardson, DEEP, the embedding model), the list of software from the old landing footer, and buttons to the repository and to this log. The paragraph’s last sentence, which pointed to the Methods page and to this log, was dropped because the section stands on that page. No other text of the Methods page changed.
- **Stylesheet.** Every page now links `site.css?v=<site version>`, so a browser that holds an older copy fetches the new one after each release. The styles of the presentation block on the Case studies page, which were copied into that page on 2026-12-10 for this reason, are back in the stylesheet.
- **How the pages were written.** The data table is not in the repository, so stage 07 was not run. `code/refresh_site_shell.py` (new) wrote the stylesheet address, menu and footer into the 6,549 published pages from the functions of `code/07_generate_site.py`, and wrote the landing page, the Case studies index and the new Methods section. Checked by comparison with the previous release: with the stylesheet address, menu and footer set aside, 6,546 pages are identical; the three others are the landing page, the Case studies index and the Methods page, with the changes listed here. Stages 06 and 07 and the case study scripts carry the same changes for the next full run. The pictures on the cards are taken by `code/capture_home_pictures.js`. The screenshots of the site in the presentation were taken again; its figures and maps did not change.

Three earlier changes of 2026-12-10 had no entry and are recorded here: a new presentation, “The Distribution and Genealogy of Character Types in Early Modern English Drama”, was added at `docs/talks/character-types/`; the Talk item was removed from the menu; and the Hamlet presentation of Entry 029 was removed from the site with its files. The site version stayed at 1.14.0 through those changes.

## Entry 031 — 2026-12-10 · The quarto of Hamlet (1603) shown as its own play, site v1.16.0

At Heejin’s request the quarto of *Hamlet* printed in 1603 (EEBO-TCP A11959) is shown on the site as a play in its own right. The groups were not formed again. No group, centre, typicality or Map position of a clustered part changed; the count of 6,466 clustered parts and the figures of the case studies are unchanged.

- **Placement.** `code/add_hamlet_quarto.py` (new) puts each quarto part of 150 words or more (16 of 21) in the play-adjusted space, with play centring within the quarto, and gives it the group whose centre it is nearest to. Its typicality is its cosine to that centre. Its Map position is the weighted mean position of the five members of that group nearest to it. As a check of the rule, the nearest centre is the assigned group for 96.2% of the 6,466 clustered parts and for all 19 clustered parts of the Folio *Hamlet*. The table is `data/hamlet_quarto_placement.csv`.
- **Pages.** The Map has one more trace (red diamonds) with a note; the menus above the Map do not filter it. Each of the 16 parts has a character page that says it was placed afterwards and links to the Folio part that answers to it; 14 Folio pages link back. Fifteen cluster pages have a section “Placed afterwards: the quarto of Hamlet (1603)”. The Methods page has a paragraph on the quarto. No date of first performance is printed for the quarto, because its date is disputed.
- **Case study RQ06.** A section sets the quarto beside the Folio: the rank of Hieronimo for eight parts in both texts, the ranks among characters earlier than 1589, the groups each Hamlet leans toward, four other short early texts as a control, and a dating test that fails. The figures are read from `docs/talks/character-types/data/hamlet_two_texts.csv` by `code/hamlet_quarto_section.py`; the case study script calls the same function.
- **Wording.** The Hamlet note in `data/canonical_editions.json` called the quarto “the short memorial version”. That is one side of a dispute (Bourus 2014 and Taylor argue that it is Shakespeare’s early version). The note now describes the quarto as the shorter text whose origin is disputed. The choice of the Folio as the clustered text is unchanged.
- **Limits.** A full treatment of the quarto as a clustered play would need stages 04 to 07 and all case studies to be run again with the edition rule changed, which would move other parts. That was not done. The quarto’s parts are therefore not in the filters of the Map, the member tables and profiles of the cluster pages, or the case studies other than RQ06. If stage 07 is run again, run `code/add_hamlet_quarto.py` after it.

## Entry 032 — 2026-12-12 · A double click on a Map point opens the character's page

At Heejin’s request a double click on a point of the interactive Map opens that character’s page. No data, group or position was changed, and the site version stays 1.16.0 (the stylesheet did not change).

- **Map page.** `code/add_map_links.py` (new) gives each of the 6,466 clustered points and the 16 points of the 1603 quarto the file name of its character page, and adds a script to the published Map. The script checks each point against the character named in its hover text and against the page file. A double click on a point opens the page in a new tab and leaves the zoom as it was; a double click on empty space still resets the zoom, and the legend works as before.
- **Presentation.** Where the Map is shown inside the presentation, the page opens in the presentation’s own window, with a button back to the Map when the Map itself is in that window.
- **Later runs.** Stage 06 and `code/add_hamlet_quarto.py` now write the page names with the points. The script that opens the page is added by `code/add_map_links.py`, which must be run again after stage 06 rewrites the Map. Stage 06 could not be run here, because its data table is not in the repository; that change is untested.


## Entry 033 — 2026-12-13 · Heejin Kim’s contact link

The contact section now links Heejin Kim’s name and lab to his personal website at https://www.digihumeng.org/heejinkim. The university email address, center link, and research sources are unchanged. Stage 07 generates the same links. As in Entry 032, the stylesheet and the site version (1.16.0) are unchanged.


## Entry 034 — 2026-12-13 · Center homepage link

The landing page links to the Digital Humanities Engineering Center above the navigation. The strip scrolls with the page and leaves the sticky navigation in place. Stage 07 writes the same link and landing-page styles. The shared stylesheet and site version remain unchanged, as in Entries 032 and 033.


## Entry 035 — 2026-12-14 · Heejin's answer of 8 December on the stored text of the parts

With Entry 023, on 2026-12-08, Heejin was asked on a decision card: "Correct the stored text of the parts now, or after the case studies?" The options were "After the case studies", "Plan a corrected run now" and "Leave the corpus as it is". He chose **"After the case studies"** on 2026-12-08 at 23:39 UTC. The session that had asked was not running when he answered and resumed on 2026-12-14, so the answer did not reach this log, and `STATUS.md` has said since 9 December that the decision remained open. It is recorded here.

- **What the answer covers.** The three findings of Entry 023, which are items 16 to 18 of section 7: the order of the stored text of a part, the two texts not wholly in English, and the speeches without a speech prefix.
- **What it meant.** The remaining case studies were to be made on the present run with the same checks, and one corrected run could then take every fault found, if Heejin approves it. The answer does not approve a corrected run.
- **What was done under it.** RQ38 to RQ53 were made on the present run (Entries 024 to 026). Checked on 2026-12-14: each of their 16 scripts calls the `samples()` function of the shared module of its strand (`role_evidence.py`, `comedy_and_stage.py`, `authorship_cases.py`). Beside the full set, that function returns the set without the parts concerned, the set without the texts concerned, and the set without the two texts not wholly in English (in `comedy_and_stage.py` the first two also leave out those two texts).
- **State on 2026-12-14.** All 53 case studies are published (Entries 024 to 027), so the decision that the answer put off is now due. On 2026-12-14 Heejin was asked on a decision card: "Correct the stored text of the parts, now that all case studies are published?" The options are "Write a plan first", "Leave the corpus as it is" and "Decide later". His answer is awaited. Items 16 to 18 stay open.

His answer on item 12 ("Keep the DEEP rows", recorded in Entry 024) was given on the same day, 2026-12-08 at 23:39 UTC.

Nothing was changed in the corpus, the vectors, the groups or any page. This entry changes this log and one sentence of `STATUS.md`. The site version stays 1.16.0.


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
   *2026-12-08 (Entry 021): case study RQ32 counts what a second masking round would have
   to cover, and case study RQ30 tests consensus cores as a method. Neither is implemented.*
4. ~~Committing and pushing this log file~~ — **approved 2026-07-07**.
5. ~~Cluster names for ids 2, 3, 4, 9, 10, 11, 12, 14, 16, 18, 19, 21, 22, 23~~ —
   **resolved 2026-07-10 (Entry 009): all fourteen approved by Heejin.**
6. ~~A16527.x / A16564.x item-title assignments~~ — **resolved 2026-07-10 (Entry 005,
   Group D)**: cast + title-page evidence; corrections applied at display layer.
7. ~~873 orphan character pages in `docs/characters/`~~ — **resolved 2026-07-07:
   deletion approved and executed** (F6; file list in the deleting commit).
8. Stage 07 auto-pruning of stale character pages on each run — code change awaiting
   approval.
9. ~~Methods page, label "Typicality": the sentence "canonical protagonists are often
   low-typicality blends" is not supported by case study RQ3 (Entry 020, observation 2)~~ —
   **resolved 2026-12-08 (Entry 021)**: Heejin chose "Reword as proposed". The sentence now
   reads "canonical protagonists are found at both ends of the scale (case study RQ3)".
10. ~~Catalogue records of 23 texts in three collected volumes (A72473, A04633, A16527): 16
   carry the record of another work of the same volume and 7 have no record (Entry 021;
   `code/case_studies/check_records.py`, `docs/case-studies/record_check.csv`)~~ —
   **resolved 2026-12-08 (Entry 022)**: Heejin chose "Correct the records after batch 6".
   Each text takes its own row of the DEEP file, by a logged list applied on loading
   (`data/catalogue_record_corrections.json`).
11. **GPU run completed 2026-12-09, Entry 027.** The real name controls passed. The dataset is available in the local project data folder. Public distribution of the binary remains Heejin’s decision.
12. **Closed 2026-12-09, Entry 024.** At Heejin’s direction, *Mortimer His Fall* and *The Sad Shepherd* retain the DEEP records used in Entry 022.

13. Recorded in Entry 021 and Entry 022 and not corrected, because the approval of Entry 022
   covers the 23 texts only: 4 texts with the roles and plot of an unrelated entry, 4 texts
   with a role list that does not fit, 18 other clustered texts without a record (7 of them
   First Folio texts), 12 pairs of texts that print the same speeches, and the print year
   1640 carried by 8 texts of Jonson's *Works* of 1616.
14. Gender and rank tags that the rules get wrong (Entry 022: 3 of 73 new gender tags, 13 of
   57 new rank tags). They are left as the rules give them. A logged list of corrected tags
   would need approval.
15. **GPU run completed 2026-12-09, Entry 027.** All 308 eligible checks passed. The generated pieces were used to rerun RQ34–37 and their fixed checks. The binary is kept locally.
16. The stored text of a part is joined speech prefix by speech prefix, not in the order of
   the play (Entry 023, finding 1). The "Full speech" of a character page and the windows
   that stage 03 embedded follow that order. For Heejin to decide: whether the character
   pages should print a part in the order of the play (a change of presentation;
   `docs/case-studies/play_order.csv` holds the order), and whether a later run should
   embed the parts in the order of the play (a new run). Nothing was changed.
   *2026-12-14 (Entry 035): on 2026-12-08 Heejin answered the question on items 16 to 18,
   "Correct the stored text of the parts now, or after the case studies?", with "After the
   case studies". The case studies are complete (Entries 024 to 027). On 2026-12-14 he was
   asked whether a plan for a corrected run should be written; his answer is awaited. No
   corrected run is approved.*
17. Two texts of the clustered set are not wholly in English (Entry 023, finding 2):
   *Pedantius* (A09214; a Latin comedy; 11 clustered parts) and *Hercules Furens* (A11911;
   Seneca's Latin with the English translation; 6 clustered parts). For Heejin to decide:
   whether they stay in the clustered set. To take them out would change the clustered set
   and the clusters (a new run). Nothing was changed.
   *2026-12-14 (Entry 035): see the note at item 16.*
18. Speeches without a speech prefix (Entry 023, finding 3). By the estimate of
   `code/case_studies/check_speech_prefixes.py`, 508 speeches are stored under a part that
   does not speak them and 511 are in no part; 461 of the 6,466 clustered parts are
   concerned. For Heejin to decide: whether stage 01 should give a speech that opens a
   scene to the first person named in the heading, keep a speech that stands before the
   first prefix of a file, and read lines outside speech elements. That would change the
   texts of parts, their vectors and the clusters (a new run), and the rule would first
   have to be checked on more texts than here. Nothing was changed.
   *2026-12-14 (Entry 035): see the note at item 16.*
19. Reproduction to the last digit (Entry 023). The play-adjusted space is computed in
   32-bit numbers, and its seventh significant digit depends on the number of processor
   threads; a rounded value of a data file can differ in its last place from one run to
   another (seven of 6,466 rows of `rq37_parts.csv`; one value of `rq23_lead_and_cast.csv`).
   For Heejin to decide: whether `common.load` should compute the space with one thread, or
   in 64-bit numbers, so that every run writes the same values. Either would change a few
   last digits of the published data files once, and every case study would be run again.
   Nothing was changed.
