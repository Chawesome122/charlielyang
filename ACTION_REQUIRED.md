# User actions for the research project

What each item would unlock is ranked in the [closure table](docs/evidence_closure_table.md).

**No immediate action is required for analysis to continue.** The two Australian workbooks and both USITC exports are archived and analyzed. The restricted evidence and independent reviews matter at the specified research or publication gates. All 11 documents from the earlier request list have already been admitted and analyzed. The information cutoff remains October 11, 2026. An export made later needs separately documented observation and publication dates before use at a historical origin. [Earlier requests](docs/INPUTS_NEEDED.md) · [Original acceptance audit](audit/blueprint_requirements.csv)

## Fulfilled uploads

### AR-01 · Australian project workbooks

Both original 2024 and 2025 workbooks are archived unchanged. The [identity review](docs/australian_endpoint_followup_review.md) raises rare-earth coverage to 19 of 20 active labels. Goschen changed phase scope. [Administrative estimates](docs/australian_progression_review.md) leave physical commissioning, first exits and censoring unresolved under **14-07 and C04–C06**. [Workbook registry](metadata/australian_cohort_sources.json)

### AR-02 · U.S. tariff-line imports in kilograms

Both annual and monthly requests are fulfilled. The monthly DataWeb export supplies 724 origin-months from January 2024 through July 2026 and ties all 423 annual or cumulative measures for general imports under HTS 8505.11.00.70. The [release calendar](metadata/monthly_magnet_trade_release_calendar.csv) dates the aggregate bulletins. A historical weight backtest would require contemporaneous cell versions or an official change log. Rerunning the current query would not establish those versions. No repeat upload is requested. [Monthly review](docs/monthly_magnet_trade_review.md) · [Trade registry](metadata/monthly_magnet_trade_sources.json)

## Optional public file to test projection across reporting years

### AR-08 · Australian 2023 roster

The department lists the [2023 data workbook](https://www.industry.gov.au/sites/default/files/2023-12/resources-and-energy-major-projects-2023-data.xlsx) but this environment could not retrieve the binary. The site closed the connection even after the host was allowed on December 22. The open-data portal data.gov.au holds no copy and links only to the 2025 edition. If accessible, open the [official report](https://www.industry.gov.au/publications/resources-and-energy-major-projects-2023), go to **Download the data** and save **Resources and energy major projects 2023 data** (1.98 MB) unchanged. Include any displayed publication and revision dates and the download date. Keep all worksheets, especially the consolidated roster, completion entries, definitions and notes. An official edition with all sheets exported as CSV and the corresponding definitions and edition metadata would also work. We need project and site identifiers, owner, state, commodity, project type, stage, capacity, units, expenditure and planned start.

This would add a second interval for testing whether a model fit on 2023–24 transfers to 2024–25. We must first reconcile the 2023 stage and early-cost methodology, inclusion windows, completed annex and hydrogen exclusions. Earlier pre-change editions cannot automatically substitute. No physical completion hazard follows from three rosters. [Scope and access](docs/australian_endpoint_followup_review.md)

### AR-09 · Originals for two equipment peers

The registered comparison is complete and needs nothing from you. KLA's ten filings are archived and match the supplied figures. Two gaps remain. The Applied Materials and Lam values have no archived originals, because both sites and the SEC refuse automated requests. One more attempt on December 24, 2026 met the same refusals, and no further attempt is planned. Their quarters from April 2024 to January 2026 are also missing, which leaves two secondary contrasts without a classification. If convenient, save unchanged in a browser the earnings releases or filings for those quarters, plus the six documents already cited in the [source list](metadata/equipment_peer_sources.json). [Current result](docs/equipment_peer_panel_review.md)

### AR-10 · The omitted NBER paper

Save [Working Paper 33309](https://www.nber.org/system/files/working_papers/w33309/w33309.pdf) in a browser as `data/raw/literature/R02_pdf.pdf` in the working copy. Do not commit it. Its SHA256 must be `94c7f7f943ef253244ac54e69ef683f4a55169741d75c0571fa5f7c7802d46f6`. A later revision will not match. This closes the only validation failure and unlocks no scientific result.

## Conditional institutional or industrial evidence

### AR-11 · Entry records for the added Japanese-origin magnets

**Smallest useful extract:** U.S. entries under HTS 8505.11.00.70 with Japanese origin, August to December of 2024 and 2025, by month, country of export, declared manufacturer, kilograms and pieces. An importer, broker or trade-data provider may hold it. It would show where the goods came from and which plant is declared. Public totals cannot, because they carry one origin label and no manufacturer. Mill certificates for a share of the lots would be needed for the alloy's origin.

If 62 of the 194 tonnes recorded in late 2025 were Chinese-made, the fall in China's share would vanish. Monthly exports to the United States for 2025 from mainland China, Vietnam and Taiwan would narrow the route. Their official sites could not be used from here. No one was contacted. [Bounds](docs/japan_attribution_review.md) · [China's annual exports](docs/china_exports_review.md)

### AR-03 · Matched qualified magnet supply and end use

If you have authorized access to a producer and a buyer, obtain a shareable, dated record for one complete commercial lot or quarter. It should link input and output material forms, assays or recipes, recoveries, origin and controlling groups, measured quantities and stocked quantities, available route or facility capacity, and receiver acceptance of the finished grade. Add matched consuming-bloc grade demand or a dated end-use ledger that reconciles domestic production, direct and embedded trade, stocks and re-exports. Lawfully shareable linked aggregates or independently documented interval bounds with the same scope can substitute for identifiable lot details.

The KMP and Narva receiver review, White Mesa filings and the Independence precursor and qualification records establish pieces of candidate routes. They leave the linked qualified receipt, complete material origins and grade-matched demand unmeasured. Company lot, contract and buyer records can be proprietary, and a bloc-wide graded demand panel may never have been collected. If available with permission, supply the extract, field definitions, clock evidence and sharing terms. This is essential for claiming measured end-to-end service under **14-04–14-07, C01–C03 and C07–C09**. It would support real network bottleneck and outage estimates. Conditional feasibility work can proceed with explicitly specified inputs. [KMP receiver review](docs/kmp_receivers_review.md) · [White Mesa review](docs/white_mesa_bridge_review.md) · [Independence route review](docs/independence_route_review.md)

### AR-04 · Semiconductor engineering target and realized access

Arrange independent engineering review of the provisional compute-stack target, including the fixed functional, yield, volume and reliability requirements and which supply layers are essential. If you can obtain a cleared extract, submit product- and period-matched shipments, clearances, deployments, licence applications and dispositions, as well as domestic qualified output, yields and essential tool or input origins. Preserve transaction or observation dates and when each measure was available. An independent lab or buyer benchmark with auditable target and denominator, or a defensible set of linked bounds, is an acceptable alternative.

The filings establish some H200 and MI308 shipments and selected grants, revenue and uncertainty about clearance. The public records leave application denominators, operational deployment and domestic target performance open. These observations can require restricted agency, buyer or fab access. This action is essential to the original empirical capability and access objectives **14-10 and C14–C19**. It would support separately interpretable access and adaptation measurements. A causal analysis would additionally need a credible comparison design. [Target registration](configs/semiconductors.yaml) · [Issuer evidence and acquisition log](docs/semiconductor_access_review.md)

**For machines the same gap has the same shape.** China's imports of chip-making machines recorded as Malaysian rose $1.8bn in 2025, more than U.S. origin fell. If 61% of the rise came from U.S.-controlled producers, U.S.-controlled supply did not fall. Entries under HS 8486.20 with Malaysian origin, by manufacturer, would settle it. [Machine trade](docs/equipment_trade_review.md)

## Optional access from this environment

### AR-13 · U.S. Census weights by air and sea

The Census trade API at `api.census.gov` publishes monthly weights by country of origin and transport mode for the tariff line of sintered magnets. Air freight takes days and not months, so the split would tighten the shipping bounds for the added Japanese-origin magnets. The host is open since December 27, 2026, so nothing is needed from you. The series was not collected in the consolidation of that day, which adds no evidence. Only months released by October 11, 2026 would be used.

### AR-12 · Two texts for the literature check

Two texts are still unread. Bai, Jin and Lu (July 2024 and the 2025 journal version) sit on sites that refuse automated access, so a person must open them in a browser. The version of December 2023 is open and was read in part. Zou, Poncin and Bertinelli (2022) is offered by its [repository](https://orbilu.uni.lu/handle/10993/50252) on request to the author. We read their 2019 preprint and the related dissertation instead. [Comparison and access record](docs/literature_comparison.md)

## Only you can complete

### AR-14 · Author statements

Names, contributions, competing interests, funding and the statement on AI are blank in the [template](docs/submission_statements_template.md). Nobody can fill them in for you. They must say what a person has read and checked. As far as we know, no person has checked a proof.

## Independent validation before publication

### AR-05 · Blinded disclosure coding

Once the legal-event universe, expected releases and source packet are frozen, arrange two independent human coders with relevant language and regulatory expertise. Have them submit separate rubric scores and reasons before reconciliation, blinded to outcomes and each other’s scores. Supply both original files and the adjudication record. The blueprint requires weighted kappa of at least 0.75, raw agreement and reliability intervals. A qualified external research team can supply equivalent blinded coding.

The current evidence distinguishes agency-wide licence counts, selected legal lead times and known missing coverage. It contains no independent human double coding. This action is essential for the original validated headline opacity index under **14-12 and C20–C24**, especially **C22**. A narrow observable timing analysis can continue with its own reported coverage. True sector reporting fields and denominators may require access to unpublished records. [Opacity scope and source attempts](docs/opacity_disclosure_review.md) · [Blueprint](references/master_blueprint.pdf)

### AR-06 · Second-machine reproduction

Give an independent operator access to the pinned final commit on a separate machine. Have them follow the clean-container instructions and return the checkout and image digests, executed commands, test and validation logs, run manifest, and manuscript comparison output. An institutional reproducibility service with the same exact evidence is an acceptable alternative. The host and its disconnected container already reproduced the preceding release. External second-machine evidence remains outstanding. This action is essential for **C38** and supports **14-22** and publication readiness. [Reproduction instructions](README.md) · [Prior paired validation](outputs/diagnostics/final_release_validation.json)

### AR-07 · Independent specialist challenge

Before submission, arrange independent written reviews from specialists in economics, materials processing or operations research, and semiconductor engineering or controls. Give reviewers the pinned paper, claims and source manifest, and acceptance rows. Ask each to identify conclusions that exceed the evidence and the specific tests or revisions needed. Return dated written reports and a clearance record for any resource or data they supply. A journal or institutional pre-submission review that separately covers those disciplines can serve the same purpose. Internal computational and source cross-review has run and independent specialist assessments remain outstanding. A [proof packet](manuscript/proof_packet.pdf) for a mathematical reader, an [overview for economists](docs/economics_reader_overview.md) and an [entry page](docs/independent_review_packet.md) are ready. An outside AI review of December 28, 2026 confirmed the core and led to three repairs that nobody outside has read ([response](RESPONSE_TO_REFEREE.md)). It is not a human review. **Its full text did not reach the project. Sending it would let us answer the minor points.** The first priority is a differential-games reading of Theorems 1 to 4 and of the existence argument behind Theorem 5, then of the [three repairs](docs/independent_review_packet.md#what-changed-on-december-30-2026-and-needs-fresh-eyes). The binding theorem (S1) comes last, because nothing else depends on it. This action is essential for **C40, 14-O2 and 14-O5** and would challenge measurement, numerical scope and empirical claims before submission. [Independent review record](audit/independent_review.md)
