# Weaponizing Interdependence

Executed research software and an evidence-limited manuscript on U.S.-led semiconductor controls, Chinese rare-earth restrictions, and induced adaptation. **Information freeze: 2026-10-11.** The scientific authority is the supplied 49-page [master blueprint](references/master_blueprint.pdf). Its complete reading aid is [master_blueprint.txt](references/master_blueprint.txt).

This repository contains actual primary-source archives, extracted observations, tested mathematical modules, executed scenario results, and explicit failed checks. The strategic model has exact continuous-state feedback equilibria, with a [standalone verifier](certificates/README.md), for every pair of hypothetical adaptation responses up to .7 in size. A separate uniform unilateral gain bound is quadratic for weak signed responses. [Equilibria with a binding upper limit](docs/binding_action_theorem.md) are certified for moderate responses. That proof was rebuilt after an [independent AI referee](RESPONSE_TO_REFEREE.md) found a gap, repaired again after two internal reviews, and has had no outside review. Equilibria are [not unique in general](docs/uncoupled_theorem.md#not-unique-among-all-strategies). Binding limits at the largest responses, calibrated national service forecasts, causal semiconductor substitution, and a coverage-valid historical opacity index remain open. Read [RESEARCH_STATUS.md](RESEARCH_STATUS.md) and [the requirement audit](audit/blueprint_requirements.csv) before interpreting outputs.

The strategic reassessment links new conditional rare-earth frontiers, a two-issuer output replay, a semiconductor accounting bound, selected disclosure timing, and exact zero-response feedback with a signed local regret bound in the unchanged game. Read the [supervisor handoff](RESEARCH_HANDOFF.md), [revised acceptance framework](docs/revised_acceptance_framework.md), and [user actions](ACTION_REQUIRED.md).

The latest continuation reconciles [monthly customs weights](docs/monthly_magnet_trade_review.md), estimates [Australian administrative transitions](docs/australian_progression_review.md), and traces [conditional replacement paths](docs/rare_earth_service_envelopes_review.md). [Quarterly lithography bounds](docs/semiconductor_longitudinal_review.md) and [relative leverage](docs/relative_leverage_review.md) show why calendar alignment matters. A [joint correction](docs/joint_feedback_correction_review.md) reduces local unilateral regret to fourth order under explicit state and parameter restrictions. [Full record of 99 pages, partly superseded](manuscript/main.pdf) · [Supporting cases](manuscript/supplementary_cases.tex)

**Start here.** The current paper is one [integrated draft](manuscript/revised_paper.pdf) with a [supplement](manuscript/revised_supplement.pdf), built around the theory and read against [both chokepoints](docs/two_channels_review.md). It comes with [claim records](docs/evidence_to_claims.md), an [assessment of two paths to completion](docs/publication_path_assessment.md), a [theorem map](docs/theorem_map.md), a [review packet](docs/independent_review_packet.md) and a [response to AI reviews](docs/internal_review_response.md).

The second December 22 iteration proves [exact feedback equilibria for every response pair](docs/feedback_certificates_review.md) in a bounded square, explains [why observed erosion cannot reveal adaptation](docs/adaptation_signal_review.md), compares [Japan's export records with its added U.S. magnet flow](docs/japan_exports_review.md), tests [what could have supplied it](docs/japan_mechanism_review.md), compares [Tokyo Electron with ASML](docs/equipment_peers_review.md) and fixes [predictions for the next Australian roster](docs/australian_locked_forecast_review.md) in advance.

The December 22 iteration adds [matched magnet imports](docs/magnet_diversification_review.md), [total ASML China system sales](docs/china_system_sales_review.md), an [Australian model challenge](docs/australian_stage_challenge_review.md) and [exact feedback equilibria at moderate response](docs/response_continuation_review.md). [Iteration handoff](CLAUDE_HANDOFF.md)

The December 6 continuation archives the supplied Australian project and USITC workbooks and analyzes the observed administrative and customs margins. It extends the reciprocal game through a global stage-policy stability theorem, fixed-opponent numerical best responses, local policy corrections and turning-point regimes. [Research handoff](RESEARCH_HANDOFF.md) · [Evidence crosswalk](docs/empirical_strategic_bridge.md)

The October 22–23 continuation admits all eleven supplied document copies and executes
quarterly, engineering-basis and legal-PDF checks. It resolves MP's latest KPI
conversion adoption quarter, refines Upton demonstration event definitions,
extends SMIC Q1/Q2 2026 measurements and preserves conflicting White Mesa design
versions. See [the executed review](docs/supplied_evidence_review.md),
[source admissions](data/processed/supplied_evidence/source_admissions.csv), and
[remaining input requests](docs/INPUTS_NEEDED.md). The final Donald report adds HM-nested element accounting, sixteen partial finite-feed LP checks and a source-vintaged missed FID target; see [the Donald review](docs/donald_review.md). All original document requests are fulfilled. Later browser prints are
explicitly distinguished from certified historical bytes.

The November 25 continuation documents Upton's pre- and post-rework phases, the White Mesa design versions and shared-feed constraints, ASM's completed acquisition and Astron's September 30 FID target revision. The review links the archived originals to the event, clock, capacity and ownership ledgers. [Rare-earth follow-up](docs/rare_earth_followup_review.md).

Five ASM quarterly releases add named Korean Metals Plant shipment and receipt episodes, dispatch comparisons and historical source replay. [KMP source review](docs/kmp_shipments_review.md).

The November 28 continuation adds Lynas combined heavy rare-earth output and JARE terms, conflicting EM&T shipment quantities, receiver-side milestones, bounded DOE selection lists and a replay of selected Chinese export rules. The scope of the available paper and the remaining empirical gates are set out in the [paper readiness review](docs/paper_readiness.md) and [research audit](audit/remaining_requirements.md).

The full-paper measurement continuation adds original Mountain Pass monthly flows, White Mesa quarter-end stock comparisons, annual magnet demand benchmarks, dated permit episodes, realized licensed chip shipments and agency disclosure evidence. Each advances a specific empirical input and carries separate eligibility checks. [Remaining empirical gates](audit/remaining_requirements.md).

The Independence route continuation follows the Mountain Pass internal oxide link, recognized NdPr precursor sales to GM, and magnet qualification deliveries through original filing clocks. It reconciles the precursor prepayment and preserves the physical custody and grade coverage limits. [Independence route evidence](docs/independence_route_review.md).

The Mountain Pass separation-output extension verifies twelve contemporary quarterly SEC results and compares five methods on seven held-out quarters. The code preserves the reporting lag at every origin and reports sensitivity to model shape and omitted targets. [Output and evaluation review](docs/mp_separation_ramp_review.md).

## Reproduce

Requirements: Python 3.12, uv **0.12.23**, `pdftotext` (Poppler), and `latexmk`/pdfLaTeX with standard LaTeX recommended/extra packages. The resolved Python dependency versions and artifact hashes are in `uv.lock`. Install uv from its official package if absent: `python -m pip install uv==0.12.23` in an appropriate isolated environment.

From this repository's root:

```bash
uv sync --frozen
uv run python scripts/restore_omitted_sources.py --fetch
uv run python scripts/replicate.py
```

The default command rebuilds the empirical tables, primary-source checks, synthetic physical/ODE and 10,000-path forecast experiments, descriptive empirical baselines, figures, manuscript and final manifest. It independently reloads and tests the saved large-game solutions, rather than recomputing those large solves. No research-source network access is needed for replication. **41 originals are not in Git** for copyright reasons: the NBER paper R02, ten KLA reports and thirty Tokyo Electron reports. The pipeline reads extracted tables with the digest of each original. R02 is also checked as a file, so without it validation reports one failure and the run ends with exit code 1. The other archived inputs are included. In this cloud workspace, `UV_CACHE_DIR=/workspace/.cache/uv` avoids writing outside the allowed directories.

To **recompute the game solves too**, including all six positive-response starts at 17⁴ and 21⁴ nodes, negative/zero response checks, the alternate failed negative solver, and the smaller-grid policy scenarios:

```bash
uv run python scripts/replicate.py --full
```

The earlier validated full clean-container run took about 23 minutes; current default-rebuild runtimes are recorded in the replication diagnostics. Runtime depends on CPU and BLAS settings. The script sets numerical-library thread counts to one to avoid costly oversubscription. It records each command's underlying exit status and log. A numerical experiment reporting `not_solved` is an expected scientific outcome; its policies do not become accepted equilibria because the reporting script exits successfully.

Individual checks:

```bash
uv run pytest -q
uv run python scripts/build_rare_earths.py
uv run python scripts/build_lynas_heavy_supply.py
uv run python scripts/build_emt_material.py
uv run python scripts/build_kmp_receivers.py
uv run python scripts/build_project_population_evidence.py
uv run python scripts/build_china_ree_legal.py
uv run python scripts/resolve_publication_clocks.py
uv run python scripts/build_finance_material.py
uv run python scripts/build_white_mesa.py
uv run python scripts/build_mp_measurement.py
uv run python scripts/analyze_mp_measurement.py
uv run python scripts/build_publication_extension.py
uv run python scripts/build_engineering_inputs.py
uv run python scripts/fetch_additional_rare_earths.py  # cached original reports, no refresh
uv run python scripts/build_lynas_history.py
uv run python scripts/build_industrial_evidence.py
uv run python scripts/build_mp_investment.py
uv run python scripts/build_project_histories.py
uv run python scripts/build_project_registry.py
uv run python scripts/audit_project_observations.py
uv run python scripts/build_evidence_coverage.py
uv run python scripts/run_semiconductors.py
uv run python scripts/build_smic_operations.py
uv run python scripts/analyze_smic_operations.py
uv run python scripts/discover_legal.py
uv run python scripts/review_legal_discovery.py
uv run python scripts/build_legal_provisions.py
uv run python scripts/build_entity_schedules.py
uv run python scripts/analyze_entity_schedules.py
uv run python scripts/run_opacity.py
uv run python scripts/run_physical.py
uv run python scripts/run_forecast.py --draws 10000
uv run python scripts/run_empirical_baselines.py
uv run python scripts/audit_original_quotes.py
uv run python scripts/plot_evidence_extensions.py
uv run python scripts/plot_white_mesa.py
uv run python scripts/audit_game.py
uv run python scripts/report.py
uv run python scripts/build_manuscript.py
```

`--no-pdf` skips only PDF compilation on machines without TeX. `make reproduce` and `make reproduce-full` use the local `.venv` created by uv. Do not change the dependency lock during replication.

The manuscript build checks auxiliary-file convergence and the final TeX log, rather than accepting a zero latexmk exit alone. Evidence is in `outputs/diagnostics/manuscript_convergence.json`; unresolved references, citations, rerun requests or overflow stop replication.

## Clean container

`Dockerfile` pins an actually retrieved Python 3.12.14 image by registry digest and pins uv. Building requires public OS/Python package access; running the research can be disconnected:

```bash
docker build -t weaponized-research .
docker run --rm --network none weaponized-research
```

This runs full recomputation inside the image. To retain its generated outputs, create a named container, run it, then `docker cp CONTAINER:/app/outputs ./container_outputs` and `docker cp CONTAINER:/app/manuscript/main.pdf ./container_manuscript.pdf` before removing it. Current-host container validation is not an independent second-machine replication. The exact validation outcome is in `outputs/diagnostics/`.

A Git clone omits the full NBER paper under its explicit quotation/reprint terms. Before source-integrity validation or a Docker build, obtain that one original directly from its publisher:

```bash
uv run python scripts/restore_omitted_sources.py --fetch
```

The command verifies the recorded digest and never substitutes a newer revision. It needs network access only when the original is missing. If acquisition fails, source-integrity replication remains blocked for that original. Releases up to the first December 22 iteration had that source available. **Every release since the second December 22 iteration was made without it and reports that one failure.** The KLA and Tokyo Electron reports are fetched from the issuers by `scripts/fetch_third_iteration_sources.py` and `scripts/fetch_second_iteration_sources.py`. Their addresses and digests are in `metadata/kla_sources.json` and `metadata/tokyo_electron_sources.json`. See `THIRD_PARTY_NOTICES.md`; the project's MIT license does not relicense external documents.

In this cloud environment, use the tested builder to forward the existing proxy route and its provided public CA while preserving TLS verification:

```bash
uv run python scripts/build_container.py
DOCKER_CONFIG="$PWD/.cache/docker" docker run --name weaponized-replication --network none weaponized-research python scripts/container_check.py
```

The second command additionally compares regenerated primary-data tables and selected 17⁴/21⁴ policy/value arrays to the supplied results. Use a new container name if one with that name already exists. No proxy credentials or CA values are printed or embedded in research configuration.

## Evidence and interpretation

- `data/raw/`: original bytes, hashes and attempted acquisition records; no private-account data. Some HTTP 200 responses are challenge pages and are explicitly excluded from claims.
- `data/processed/rare_earths/`: immutable-source-linked KPI versions and a documented subset of project states. Fiscal year-end, event interval, verified public availability and retrieval time are distinct. A SEC filing date is a conservative verified availability date, not proof that no earlier press release existed.
- `data/processed/rare_earths_additional/`: Lynas 2016–2026 annual native-product output, backed by issuer-index timestamps and original reports. Product-family tonnes are not contained element or magnet tonnes.
- `data/processed/semiconductors/`: selected original legal-event phases, exact supporting legal excerpts, and SMIC reported investment inputs. The legal corpus is not a fully consolidated current-law database. Licensing is not prohibition; spending is not capability.
- `outputs/empirical/`: actual reported descriptive evidence and explicit missingness/identification audits. Two MP mine-output baseline comparisons are descriptive exercises, not evidence of forecast calibration or a global project model.
- `outputs/synthetic/`: engineering fixtures and simulations with invented, explicitly registered test inputs. Their probabilities are **not real-world forecasts**.
- `outputs/scenario/game/`: hypothetical payoff/adaptation scenarios. Each archive has policy/value arrays, residuals, best-response/deviation checks and mesh diagnostics. Fine-grid negative-response failures and nonzero off-grid continuum residuals are retained.
- `outputs/diagnostics/empirical_forecast_targets.csv`: the requested 2028Q4/2031Q4/2035Q4 × four threshold entries, with probabilities missing and exact blocking requirements.
- `manuscript/main.tex`, `main.pdf`: the academic draft and technical appendices. `claims.json` links its principal claims to generated evidence files.
- `metadata/claims_to_sources.csv`, source manifests, `outputs/run_manifest.json`: traceability and checksums.
- `audit/blueprint_requirements.csv`: requirement-by-requirement VERIFIED/PARTIAL/BLOCKED/NOT ATTEMPTED assessment.

## Acquire or extend sources

Normal replication preserves archived vintages. Live retrieval is a separate operation and may produce new versions; never overwrite an old claim with a revised value. `scripts/fetch.py --retry-failures`, `scripts/run_semiconductors.py --fetch`, `scripts/fetch_literature.py`, and `scripts/fetch_additional_rare_earths.py --refresh` record actual successes and failures. New research information after the freeze must be quarantined until a separately authorized new frozen release.

`uv run python scripts/discover_legal.py` rebuilds the additional cached legal-discovery registry. Its two date-limited BIS queries identify 58 candidates, of which 21 documents now match the reviewed corpus. `uv run python scripts/review_legal_discovery.py` verifies scope screening for all 41 additional archived originals: four add five reviewed phases; eight are procedural; the remaining records require item/entity mapping or remain other policy context. The complete corpus has 27 phases and is not consolidated current law. `--fetch` refreshes query artifacts and `--fetch-texts` acquires missing originals. Discovery matches never automatically become access-loss or capability measures.

`uv run python scripts/build_lynas_revisions.py` reproduces the separate observed-revision table. The main Lynas series retains each fiscal year's own annual-report values. The FY2017 report gives FY2016 comparatives of 3896 NdPr / 12631 total-REO tonnes, versus 3897/12630 in the original FY2016 report; both versions are retained, and the cause of the discrepancy is not assumed. This is not an exhaustive restatement audit.

`uv run python scripts/build_lynas_history.py` checks 23 milestone claims and extracts 66 quarterly source-vintage cells. `uv run python scripts/run_lynas_baselines.py` produces eight-origin publication-safe comparisons. Both run in the main replication pipeline. The reported Texas cancellation and retrospectively disclosed Mountain Pass cold-idle/relaunch remain in the roster. Six quarter/annual reconciliations match exactly; see `docs/lynas_history_review.md` and `outputs/diagnostics/lynas_history_validation.json`.

`uv run python scripts/build_industrial_evidence.py` checks nine additional project records (eight downstream and one dated construction record) and five technical claims. With the history extension below, the roster stood at 61 records/24 projects/32 activities at that stage. Later continuations bring it to the 82 records and 28 projects given in the status file. The Energy Fuels finite-batch disclosure reports approximately 1.2 tonnes of oxide processed into 3.0 tonnes of magnets; this is not annual capacity or complete China-free service. `uv run python scripts/build_evidence_coverage.py` generates per-activity flags, stage coverage counts and a figure. It finds 31 source-public clocks and 11 native annual capacity mentions; missing industrial recipes, route limits, independent sustained qualification and demand still block physical service estimation. See `docs/industrial_evidence_review.md` and `outputs/empirical/rare_earths/finite_batch_evidence.json`.

The archived SEC MP company-facts extension supplies 53 cash-PPE filing versions over 28 overlapping reported durations. Six first-half totals and three exact quarter/half-year reconciliations are regenerated by `scripts/build_mp_investment.py`. These nominal consolidated financial inputs do not measure project capacity or policy effects. Eight new issuer requests and three exact Q2 2026 original SEC filings failed at the proxy; source logs and the review memo retain precise pointers and missing corroboration. No inaccessible filing text is presented as read.

`scripts/build_project_histories.py` preserves 15 RER milestone/target versions from three archived SEC filings, including changed construction-completion years, operating targets and a commissioning pause. `scripts/audit_project_observations.py` audits 29 observed state pairs and produces 44 quarterly source-disclosure origins. Physical risk counts and survival exposures remain missing: no news is not observed survival, and repeated snapshots are not independent transitions. See [the history review](docs/project_history_review.md), `data/processed/project_histories/` and the reproducible Upton vintage figure. The additional RER Q2 2026 original request also failed with CONNECT 403; its exact filing pointer is retained.

`scripts/resolve_publication_clocks.py` verifies four exact report-to-issuer date associations and retains four unresolved annual-report dates. `scripts/build_finance_material.py` extracts 37 native-basis finance, reserve, contract and prospective-product claims, checks signed cash and facility identities, and generates two figures. Cash, additions, credit, commitments, ore reserves and planned output remain separate. The original-at-vintage bytes are not independently certified. See [the finance/material review](docs/finance_material_review.md) for the dictionary, numerical findings, source limitations and exact failed presentation URL.

Required source hosts are recorded in acquisition manifests and the environment configuration. Some agency/CDN downloads remain denied or unavailable. Restricted/commercial data must be supplied legally; a URL, an API account requirement, or a blueprint assertion is not an acquired dataset. Access terms for each publisher remain relevant. The continuation request authorizes Git push; no journal submission or external research review is implied.

The engineering extension extracts 32 source-linked claims from the original MP FY2024/FY2025 filings, retaining resource/reserve contexts and calibrated assumptions. Four necessary grouped-oxide constraints and twelve normalized finite-feed LP checks do not supply measured yield, stock, annual output or China-free service. See [the engineering review](docs/engineering_inputs_review.md), `data/processed/engineering_inputs/` and the clearly labelled figure under `outputs/calibrated/engineering/`.

The selected provision extension extracts 41 claims, 65 operative XML elements and 24 numerical bounds from three original Federal Register rules. Strict HBM thresholds, all nine January 2026 certifications and separate compliance clocks are preserved. Four parameter-restatement links do not establish complete current law, actual approvals or usable access. See [the provision review](docs/legal_provisions_review.md) and `data/processed/legal_provisions/`.

The source-integrity extension rejects 18 tempting auxiliary date candidates without resolving the four unknown annual clocks; event-date-only filtering would leak 15 retrospective claims at December 2025 and 12 at June 2026. Three new official index requests failed. [Publication evidence](docs/publication_extension_review.md) distinguishes source-stated availability from uncertified release-time bytes. [Original-source verification](docs/original_source_integrity.md) documents 335 quote/table checks, immutable snapshot extraction and page-locator enforcement. The default pipeline runs all extensions and generates their figures.

The [White Mesa review](docs/white_mesa_review.md) documents 49 source-linked feed/output, stock/WIP, design-capacity and milestone claims. It preserves the same 2024 run's oxalate/oxide descriptions, corrects three unsupported research oxide labels, reconciles three conditional capacity totals, and admits no current opening stock without a dated stock-flow bridge and verified form. Twenty stock/origin checks leave unusable quantities missing rather than zero. Two exact incorporated technical-report requests failed; no assays or recoveries are invented. Source tables are in `data/processed/white_mesa/`, with two reproducible empirical figures.

## Resume unfinished research

Use this isolated checkout; do not create a worktree. Begin with `RESEARCH_STATUS.md`, `PLANS.md`, the audit, and `docs/`. The next empirical milestone is to finish the inclusive project universe and stage/element/feed/route/demand constraints, obtain engineering review of fixed semiconductor targets and qualified milestones, and establish dated opacity obligations and blinded independent coding. These inputs are needed before fitting population hazards or empirical game adaptation parameters. National utility/payoff coefficients remain scenario assumptions.

The MP producer-measurement continuation retains native production/sales and monetary inventory cells, missing states and source definitions. See [the review](docs/mp_measurement_review.md), [the versioned data](data/processed/mp_measurement/native_cell_versions.csv), and `outputs/empirical/rare_earths/mp_quarterly_baseline_scores.csv`. Its small quarterly baseline comparisons are not system-service forecasts.

The Vital Metals case adds contemporaneous evidence on a processing-plant pause and contractor demobilization. Its source-vintaged event bounds and comparison with the North T mining campaign are rebuilt by `scripts/build_vital_project_history.py`. See [the evidence review](docs/vital_project_history_review.md).

The U.S. sintered NdFeB tariff-line module archives UN Comtrade data and release metadata, compares reported item and value shares, and audits missing mass. See [the source and scope review](docs/magnet_tariff_trade_review.md).

After copying the paired host/container evidence to the standard diagnostic paths, run `uv run python scripts/verify_release.py --container-name weaponized-strategic-reassessment-final` to audit code, tests, data digests, original sources, normalized manuscript agreement and disconnected container identity. Independent second-machine replication remains open.

The semiconductor operating-scale extension is documented in [the SMIC review](docs/smic_operations_review.md). [Versioned operating data](data/processed/smic_operations/observations.csv), source definitions and release clocks preserve measured reporting units. Nominal revenue decompositions and figures in `outputs/empirical/semiconductors/` do not assign target-capability or access scores.

The [party-level legal review](docs/entity_schedules_review.md) documents 488 entry versions in nine selected original Entity List schedules, with exact review conditions and filing/effective/publication clocks. [Entries](data/processed/entity_schedules/entries.csv) include aliases, address blocks and revisions; they are not unique newly restricted firms or numerical access losses. The action crosswalk supports 395 additions / 92 revisions, with one spelling-discrepancy addition candidate held provisional. Source insertion markers remain visible and do not enter SPOI.

The reciprocal benchmark and further failed fine-grid attempts are reviewed in [constant-controls review](docs/constant_controls_review.md) and [negative-adaptation review](docs/negative_beta_extension_review.md). Their outputs are scenario-only. Regenerate the nine constant-commitment scenarios with `uv run python scripts/run_constant_controls.py`. Re-audit the additional saved negative-beta arrays with `uv run python scripts/audit_game.py --out outputs/scenario/negative_beta_extension` followed by `uv run python scripts/analyze_negative_extension.py`; `scripts/replicate.py --full` also re-solves their registered three starts. Passing archive checks does not mean their failed Nash thresholds passed.

The next-session input checklist is [INPUTS_NEEDED.md](docs/INPUTS_NEEDED.md), generated by `uv run python scripts/build_source_requests.py`. It records eleven fulfilled public-source requests and independently rechecks four SEC filing pointers against archived submission bytes. Copies are now admitted through a separate upload workflow; failed HTTP logs remain failures. No further upload from that list is required; physical measurements and independent review remain separate gates.

The commercial routing/ownership extension is documented in [operating-origin review](docs/operating_origin_extension_review.md), and the facility/item VEU permission/removal extension in [VEU review](docs/veu_extension_review.md). Rebuild them with `scripts/build_operating_origin_extension.py` / `scripts/analyze_operating_origin_extension.py` and `scripts/build_veu_extension.py` / `scripts/analyze_veu_extension.py` using `uv run python`.

The [fixed-opponent dynamic audit](docs/dynamic_deviation_audit_review.md) recomputes eight unilateral discounted-MDP solutions with `uv run python scripts/run_dynamic_deviation_audit.py`. The [safeguarded search review](docs/safeguarded_game_review.md) registers twelve numerical attempts and preserves nine fine-grid failures. Default replication rechecks saved search arrays; `--full` also executes all three registered search families. These are hypothetical finite-state numerical results, not empirical policy estimates or a continuous MPE certificate.

Donald-only regeneration after source admission:

```bash
uv run python scripts/build_supplied_evidence.py
uv run python scripts/analyze_donald.py
uv run pytest -q tests/test_donald.py tests/test_supplied_evidence.py
```

The default end-to-end command includes these steps. Source/model-basis tables live in `data/processed/donald/`; normalized LP diagnostics in `outputs/diagnostics/donald_partial_lp.json`; the explicitly conditional figure in `outputs/conditional/donald/`. No new dependency or model-core change is required.

The second December 22 iteration has [its own record](outputs/diagnostics/claude_iteration2_validation.json): 107 steps in a disconnected container, 498 of 507 artifacts byte-identical, nine figures differing only in font, and one failure from the absent NBER original.

The preceding release's container replay compared 420 deterministic artifacts byte for byte. It also validated all 114 manuscript claims registered at that time against each run's exact local evidence hashes and required identical scientific content. Only five explicitly located game-audit performance clocks may differ; full timings and raw hashes are retained. Changed residuals, equilibrium labels, ordinary data and forged hashes fail the comparison. The original failed overly broad byte comparison is preserved under `outputs/diagnostics/donald_initial_container_comparison/`.
