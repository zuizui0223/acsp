# GBIF historical-input submission decision — author handoff

**Prepared: 2026-12-11. STATUS: HISTORICAL_INPUTS_NOT_AUTHENTICATED; author decision pending. NOT a claim of journal submission readiness.**

This decision sheet belongs to the submission-facing **Japanese 96 taxon–region pair / 480 declared fold** ACSP robust *non-ranked candidate-patch* study. It is an editorial and data-citation handoff, **not** a new analysis, a restoration of original occurrence data, or a replacement for the independently validated result. The [original GBIF provenance audit](GBIF_CITATION_AND_INPUT_PROVENANCE.md) remains authoritative for code-level evidence.

## Source evidence — what has actually been authenticated

| Object | Status | Basis |
| --- | --- | --- |
| Frozen source code, taxon–region identity protocol | Verified original | Original execution/source Git blob receipt, 96 pairs, 480 folds |
| Original 2026-08-20 identity ZIP and official result ZIP | Verified **on 2026-10-28** | Whole ZIP and internal member SHA-256; original cohort artifact **9394691112**, result artifact **9396133154** |
| Original derived inference | Exactly reproduced from authenticated result ZIP in October | 10-km mean lift **+0.08558708102617191**, pair-bootstrap CI **[0.051186296271122624, 0.12165096941745603]**, sign-flip p **3.333222225925803e-05** |
| Original training and held-out GBIF occurrence CSV inputs | **Not authenticated / not in the six checked result archives** | Upload excludes `confirmation-folds/pair_*/fold_*/training_occurrences.csv` and `held_out_occurrences.csv` |
| Complete original GBIF ID + contributor datasetKey inventory | **Not authenticated** | Search-API-based input; frozen cleaning retained temporary `gbifID` but dropped `datasetKey` |
| Exact original-derived GBIF dataset/download DOI | **Not verified** | Do not assign a later or unrelated DOI to historical input |
| Public permanent result ZIP archive | **Not yet verified** | The three original August execution runs 32335791948, 32336724090, 32337884576 returned **zero listed GitHub Actions artifacts on 2026-12-11**. A zero listing is not proof no private copy survives. |
| Corresponding author, all coauthor contributions, competing interests | **Not approved** | Repository metadata cannot substitute for an author declaration |

The exact output ZIPs were authenticated in October and reproduced the reported historical statistical estimate. Their latest GitHub Actions **listing** does not establish current recoverability, permanent deposit, public raw input availability, or a new source dataset DOI. The saved [source-bound result-replay receipt](../validation/acsp_original_v2_archival_reconciliation_20261028.json) should be retained even if the original archived ZIPs cannot be located later.

The original outcome belongs only to the fixed Japanese 12-region frame. A different standalone global adapter, unrelated Cirsium terrain runs, the 2026-08-19 **16-development-taxon** input archive, and any later GBIF download cannot fill the exact August 20 confirmation-input slot.

## Decision A — an independently authenticated original private backup is recovered

**Do not infer this path is already satisfied.**

1. Locate an original source archive holding the **96 identity-defined pairs and all 480 declared fold paths**, or a verifiable immutable used-record-ID inventory. Document the original backup's chain of custody and independent timestamp/commit/archive digest. Avoid publishing exact rare-species coordinates until release and privacy review.
2. Run the existing [historical backup gate](ORIGINAL_GBIF_INPUT_CANDIDATE_GATE.md). Passing its 94-complete/2-failed and block-fold structure checks is **necessary but not sufficient** for proof that the file is the actual August 2026 source. Require independent original provenance beyond a reconstructed compatible folder.
3. Extract exactly the original used record identifiers. Resolve contributor `datasetKey` attribution using an authenticated contemporaneous response if available; a later metadata lookup must be labelled as **later re-resolution**, not the original provider state. Preserve missing/withdrawn records as such rather than substitute rows.
4. With authenticated contributing dataset IDs/counts and an accessible, privacy-reviewed source inventory, decide whether to register a GBIF **Derived Dataset**. Quote the exact DOI **only after** the GBIF registry issues and verifies it. Such a later-issued citation identifies the documented derived inventory; it must not be described as an original August GBIF Search download DOI. Obtain coauthor and institution approval for release and licenses.
5. Verify immutable software/result archives and amend the manuscript Data and code availability section through a new reviewed change. Preserve the original 2.5% support fraction, float32 worlds, 1-km complete-link patch construction, 96×5 denominator, primary inference and failure counts.

**Conditional manuscript statement — AUTHOR REVIEW REQUIRED, do not copy until the authenticated archive exists:**

> We analysed GBIF occurrence records accessed through the Occurrence Search API in August 2026. The original training and held-out input inventory has subsequently been independently authenticated and archived at [VERIFIED PERMANENT IDENTIFIER TO BE PROVIDED]. Contributing GBIF dataset identities and applicable reuse licenses are documented with this archive. The original code, cohort definition and derived results are available at [VERIFIED PERMANENT SOFTWARE AND RESULTS LOCATION]. Any subsequently registered GBIF derived-dataset DOI was created for citation of the authenticated used-record inventory and is not the DOI of a contemporaneous Search API download.

All bracketed references are deliberately unfilled. Do **not** issue a Derived Dataset registration merely because a structurally matching current download can be generated.

## Decision B — original used-record sources remain unavailable

**This is the current observed status, not proof no private backup exists anywhere.**

- Keep the exact analytical result and documented limitations. The archived result tables and frozen code support **result-level** inferential replay; they do not permit exact rerunning of source extraction or reconstruction of the same 480 original training/held-out folds.
- Do not manufacture a GBIF derived dataset or cite a later unrelated download as the old source. State plainly that the Search API produces no automatic download DOI and that the original used-record / `datasetKey` inventory was not preserved in the declared public ZIP.
- Confirm the target journal's actual research-data policy. Elsevier permits a Data Availability Statement explaining missing data under **some** data-policy options, while other policies require a repository deposit; this is **not a universal submission waiver**. Do not claim that this manuscript is compliant until the journal-specific requirements are confirmed.
- The author must decide with coauthors and, if required, the editor whether publication with the disclosed original-input limit is acceptable. If exact source restoration is a hard requirement, the manuscript is **not ready**; a fresh, independently frozen cohort would be a new experiment, not a retroactive restoration.

**Proposed submission-facing Data Availability Statement — accurate current fallback, AUTHOR APPROVAL REQUIRED:**

> Code, preregistered analysis protocols, the fixed 96 taxon–region identity cohort and derived result tables for the 2026 Japanese robust candidate-patch confirmation are described in the public ACSP repository. The original GBIF occurrence inputs were queried using the live Occurrence Search API; the original per-fold training and held-out occurrence files and the complete used-record dataset attribution inventory were not included in the public workflow uploads, and an exact matching original-input GBIF DOI has not been verified. The original 2026 result archives were authenticated and their reported summary inference was recomputed from the preserved result tables, but this does not establish a complete, permanent archive of the historical occurrence input records. New queries to GBIF may return different records and are not equivalent to the historical input. We distinguish the reproducibility of the reported result-table calculations from the present inability to reconstruct the original record-level input snapshot. A permanent software/results repository and the final journal-specific data statement will be verified before submission.

The existing [submission-facing manuscript](MANUSCRIPT_ROBUST_PATCH_DRAFT.md) already contains a truthful Data and code availability paragraph. This **option B draft** is an alternative for journal-facing data fields or coauthor review, **not a replacement silently applied to the frozen manuscript**. The phrase “original result archives were authenticated” describes the recorded **October 2026 audit**, not a claim of fresh December ZIP retrieval.

## Decision C — run a new independent study

A new GBIF extraction using the existing [prospective source-capture protocol](PROSPECTIVE_GBIF_SOURCE_CAPTURE.md) can capture exact source pages, used-record IDs, dataset keys and licenses *before* independent evaluation. This addresses **future** source provenance. It cannot be represented as the original August confirmation or mixed into the 96-pair estimand. The method, source identity, study cohort and held-out gates must be frozen separately before opening outcomes.

## Official policies (accessed 2026-12-11)

- [GBIF citation guidelines](https://www.gbif.org/citation-guidelines): occurrence-search users do not automatically receive a download DOI; a derived dataset is recommended for a traceable used-record inventory, with contributing datasets identified.
- [GBIF derived dataset registration](https://www.gbif.org/derived-dataset/about): registration requires contributing data-source identities, an accessible permanent data URL, and description of preparation; authentication is required.
- [Elsevier Research Data Statement](https://www.elsevier.com/en-gb/researcher/author/tools-and-resources/research-data/data-statement) and [data-policy options](https://www.elsevier.com/en-in/researcher/author/tools-and-resources/research-data/data-guidelines): some policies allow a justified non-availability statement, others require deposition. Verify **Ecological Informatics** rules before relying on a fallback.

## Outstanding author-only gates — unchanged

- [ ] Authenticate an **actual original** 2026-08-20 input backup or explicitly choose the missing-input disclosure with coauthors; do not replace it with September downloads.
- [ ] Confirm permanent software and **result archive** locations/DOIs, contributor attribution and record licenses; do not assume a GitHub Actions URL is permanent.
- [ ] Approve full author order, affiliations, corresponding author, CRediT statements, competing interests, funding and concurrent-submission declarations.
- [ ] Verify journal-specific research-data and submission requirements and sign off the final manuscript plus data statement.

**Automatic check status:** editorial evidence-bound audit only. Regardless of which text option is drafted, `author_submission_ready=false` until independently supplied and approved external evidence closes these gates.

## Offline consistency check

```bash
python -m paper.validate_submission_data_decision
python -m unittest discover -s tests -p 'test_submission_data_decision.py' -v
python paper/audit_gbif_citation_provenance.py
python paper/validate_submission_alignment.py
```

The checks only compare public frozen receipts, prior audit statuses and the editorial claim boundary. They **cannot verify a private archive, approve authorship, or generate a GBIF citation DOI**.
