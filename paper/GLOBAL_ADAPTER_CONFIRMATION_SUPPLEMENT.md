# Automatic global adapter: independent confirmation supplement

**Status: editorial companion to the frozen Japanese robust-patch manuscript, prepared 2026-12-09.** The September automatic-adapter result was independently confirmed before this editorial work and is already recognized by the authoritative [validated product contract](../VALIDATED_PRODUCT_CONTRACT.md). This supplement independently replays its committed outcome rows; it is not another confirmation cohort, a new experiment, an author-approved submission, or a change to the August manuscript's primary Japanese estimand.

## Scope and provenance

The automatic adapter tests whether historical-evidence-aware country selection can supply the unchanged occurrence-conditioned robust patch generator with a constructible and retrospectively evaluable geographic frame. It does not validate arbitrary worldwide species or arbitrary user-specified countries.

The [frozen protocol](https://github.com/zuizui0223/acsp/blob/0357b7e4bbf39bea787c893587714a260eebaa59/validation/acsp_global_availability_parity_confirmation_v2.json) selected 48 fresh, disjoint taxa (24 plants and 24 animals) from the pooled species-facet registry of the 12 Japanese discovery regions, excluding prior consumed identities. The historical 1900–2020 country plan, supported country geometry, candidate generation and availability states were frozen before the 2021–2025 held-out records were opened. The ecological core remained unchanged. The automatic adapter selects among supported countries using historical record counts, not held-out recovery; explicit target-country substitution remains forbidden.

Sources:

- [Canonical confirmation result](../validation/acsp_global_availability_parity_confirmation_result_v2.json).
- [Original 48 taxon-level output rows](../validation/acsp_global_availability_parity_heldout_results_v2.csv).
- [Original Actions run 34174350904](https://github.com/zuizui0223/acsp/actions/runs/34174350904), artifact 10036923813, recorded archive SHA-256 `68f133bb9b6dd0f22663aa385c697f03b6719eda545e844ac498761b1d347867`.
- The committed CSV bytes independently match the recorded original taxon-result SHA-256 `d266225f6eea2368a10830b1aa6212f9baf279a925475b25d10cbff2e63440b1`. This establishes output-file identity against the frozen receipt, not recovery of the complete original archive or raw occurrence inputs. The current artifact-list query did not expose the old archive; no fresh archive-byte verification is claimed.

## Denominators and original result

| Quantity | Result | Interpretation |
| --- | ---: | --- |
| Declared fresh taxa | 48 | 24 plants, 24 animals |
| Ready nonempty robust outputs | 43 | Frozen before held-out opening |
| Valid empty robust outputs | 1 | Constructible, evaluable, zero lift |
| Sentinel or abstention | 4 | Not constructible; no measured lift |
| Constructible | 44/48 (91.67%) | Prespecified availability gate ≥75%: PASS |
| Constructible but no recent country records | 9 | Unevaluable, not biological absence |
| Evaluable among constructible | 35/44 (79.55%) | Prespecified conditional gate ≥75%: PASS |
| Evaluable among all declared | 35/48 (72.92%) | Descriptive only, not the v2 conditional gate |
| Mean robust-minus-random 10-km recall | +0.09862179146487055 | Conditional on the 35 evaluable taxa |
| Taxon-bootstrap 95% CI | [0.03856393861151015, 0.16254466745854068] | 10,000 draws, seed 2026090703 |
| Plant mean (16 evaluable) | +0.12489390506855554 | Non-negative gate: PASS |
| Animal mean (19 evaluable) | +0.07649790632492531 | Non-negative gate: PASS |

All six originally prespecified gates pass. Among the 35 evaluable taxa, 21 have positive, 1 has zero and 13 have negative individual lift. These counts are descriptive, not another prespecified significance test. The one legitimate empty result contributes zero; the four nonconstructible taxa and nine constructible taxa without recent records have no measured lift and are not silently recoded as ecological failures or successes.

**Crucial distinction:** the earlier fresh country-framed 48-taxon experiment failed its own all-declared temporal-evaluability gate (34/48). The new automatic-adapter protocol, frozen before new focal historical or held-out queries, tests both availability (44/48) and conditional retrospective evaluability (35/44), with separate predictive validity gates. Its all-declared evaluability remains 35/48. A pass under the latter protocol is not a reversal of the earlier fail, a within-taxon causal comparison of the two country rules, or evidence of equivalent Japan and global absolute accuracy.

## Manuscript-ready companion text (for author review)

**Methods.** In a separate prospectively frozen automatic-country experiment, we selected 48 previously unused species identities from a pooled Japanese discovery-region registry. Historical country evidence and provider-supported geometry determined the country frame before candidate generation and temporal hold-out evaluation. We separated the fraction of taxa for which the unchanged robust patch rule was constructible from the fraction of constructible taxa for which later occurrence data permitted evaluation. The primary predictive contrast was the mean taxon-level 10-km robust-minus-same-size-random recovery among evaluable taxa, including an evaluable valid-empty output as zero. Promotion required at least 75% constructibility, at least 75% conditional evaluability, positive mean lift and lower 95% taxon-bootstrap bound, and non-negative mean effects in plants and animals.

**Results.** Forty-four of 48 taxa were constructible, including one valid empty output. Thirty-five of these 44 were temporally evaluable (79.55%; 35/48 of all declared taxa). The mean conditional recovery lift was 0.09862 (95% taxon-bootstrap interval 0.03856–0.16254), with positive plant and animal mean effects (0.12489 and 0.07650). All six gates passed. Individual taxon effects varied in sign: 21 were positive, one zero, and 13 negative. The result supports the tested historical-evidence-aware automatic country adapter, within the declared identity frame and conditional endpoint, while preserving the earlier failed country-framed and provider-aborted experiments as distinct terminal results.

**Discussion.** The fixed Japanese experiment and automatic-country experiment address complementary questions: the ecological support rule within a declared regional domain, and the availability, evaluability and conditional recovery of a particular automatic framing workflow. Geographic framing and observation supply are part of the conditions on the latter estimand. The observed pass therefore does not imply that the framing change caused an improvement over earlier cohorts, that arbitrary worldwide taxa or explicit target countries are validated, or that the candidate patches are occupancy probabilities or efficiently walkable survey sites. Prospective field effort, detection, and site-level outcomes remain separate questions.

## Reproduction

```bash
python paper/validate_global_adapter_supplement.py
python -m unittest discover -s tests -p 'test_global_adapter_supplement.py' -v
python paper/validate_submission_alignment.py
```

The first command verifies the original CSV hash, all declared row identities and availability/temporal classifications, exact conditional denominators, mean and subgroup effects, the original seeded bootstrap interval, and all six gates against the canonical receipt. The second provides mutation tests. The third preserves the original August manuscript and its primary and historical transfer tables.

The original Japanese 96-pair / 480-fold manuscript and prior terminal decisions are not rewritten. No new biological cohort, GBIF/DEM acquisition, raw-record citation, author approval, journal submission, or validation of arbitrary target countries follows from this supplement.
