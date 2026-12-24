# Card Payments Regulatory Reporting & Reconciliation Engine

**Python | SQL | SQLite | Streamlit | Regulatory Reporting | Data Quality**

## 1. Introduction

Card payment transactions generate records across authorization, capture, clearing and settlement systems. Regulatory reporting teams must combine these records into consistent, accurate and traceable reports. This project simulates an issuer-side reporting pipeline inspired by selected European Central Bank (ECB) payments statistics requirements, including quarterly card payment volume and value, channel, geography and merchant category.

The project combines payments domain analysis, regulatory requirements mapping, relational data modelling, SQL reconciliation, exception management and reporting governance. It is an educational simulation, not an actual regulatory submission.

## 2. Problem Statement

Operational systems can contain duplicate records, missing clearing or settlement events, inconsistent amounts, invalid currencies and delayed records. Aggregate totals alone may conceal these errors. Moreover, legitimate partial captures, declined authorizations and settlement fees must not be mistaken for data defects.

**How can a payment service provider identify transaction-level discrepancies, quantify their reporting impact and prevent incomplete or inaccurate regulatory reports from being released?**

The objectives are to reconcile source systems at the appropriate data grain, distinguish valid lifecycle differences from defects, translate selected reporting definitions into SQL, quantify reporting misstatements against synthetic ground truth, and maintain traceable reporting outputs and release controls.

## 3. Dataset and Regulatory Scope

The primary dataset is generated deterministically in Python. Two sample executions are included: a core run of 100,000 authorizations and an advanced run of 2,000 authorizations, both using seed 42. The advanced run supports multiple captures, EUR/USD/GBP conversion using illustrative rates, delayed clearing, refunds and chargebacks.

The optional hybrid approach calibrates mean transaction value and remote payment share using comparable ECB aggregate observations. No verified ECB observations are bundled; all published sample results use illustrative assumptions. Aggregate statistics cannot establish individual lifecycle relationships or actual defect rates.

References:
- [ECB payments statistics regulation (consolidated)](https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX%3A02013R1409-20220101)
- [ECB/2020/59 amendment](https://eur-lex.europa.eu/eli/reg/2020/2011/oj/eng)
- [ECB Card Payments Statistics](https://data.ecb.europa.eu/data/datasets/PCP)

Selected Annex I Part 2.8 / Table 9 concepts inform the reporting design. Internal fraud and product-segment reports are analytical extensions, not official submission templates. Values are expressed in individual euros and counts for readability.

## 4. Methodology

1. Generate clean synthetic source records and retain ground truth solely for evaluation.
2. Inject controlled data defects and simulate valid lifecycle differences.
3. Load source records into SQLite and transform them using SQL joins, CTEs and window functions.
4. Reconcile authorization, clearing and settlement at transaction or capture grain; aggregate multiple captures before purchase-level reporting.
5. Quarantine records failing controls and generate an exception register.
6. Produce draft regulatory aggregates and internal fraud/adjustment reports, with lineage and run history in the advanced engine.
7. Compare draft results with ground truth and block release when unresolved exceptions remain.

A settlement amount can legitimately differ from gross purchase value because of fees; an authorization hold may also differ from the final captured amount. The reporting methodology therefore uses eligible gross purchase values rather than treating all source amounts as interchangeable.

## 5. Project Structure

```text
card-payments-regulatory-reporting/
│
├── README.md                     # Project overview and execution instructions
├── requirements.txt              # Python dependencies
├── .gitignore                    # Excludes generated files and local environments
├── dashboard.py                  # Core regulatory reporting dashboard
├── dashboard_v2.py               # Advanced reconciliation and reporting dashboard
│
├── src/                          # Python source code and pipeline orchestration
│   ├── run.py                    # Core data generation, ingestion and reporting
│   └── advanced.py               # Advanced payment lifecycle, FX and reporting revisions
│
├── sql/                          # Database schemas and analytical logic
│   ├── schema.sql                # Core relational database schema
│   ├── pipeline.sql              # Transformations, reconciliation and reporting
│   ├── advanced_schema.sql       # Partial captures, FX and audit history schema
│   └── advanced_pipeline.sql     # Advanced reconciliation and reporting calculations
│
├── data/                         # Reference data and benchmark configuration
│   └── benchmark.example.json    # Template for calibration using ECB statistics
│
├── docs/                         # Business, regulatory and technical documentation
│   ├── domain.md                 # Card payments lifecycle, issuing and acquiring
│   ├── requirements.md           # Business requirements and reporting methodologies
│   ├── controls.md               # Data quality, reconciliation, lineage and UAT
│   ├── advanced.md               # Advanced payment scenarios, FX and revisions
│   ├── snowflake.md              # Snowflake migration guidance
│   └── field_mapping.csv         # Field-level source-to-target mappings and rules
│
├── tests/                        # Automated pipeline validation
│   ├── test_pipeline.py          # Core reconciliation and reporting tests
│   └── test_advanced.py          # Advanced payment and reporting revision tests
│
└── sample_results/               # Sample pipeline execution results
    ├── metrics.json              # Core pipeline and control effectiveness metrics
    ├── impact.csv                # Raw, validated and ground-truth reporting comparison
    ├── control_summary.csv       # Exceptions identified by each control
    ├── segment_report.csv        # Consumer, small business and corporate statistics
    │
    └── v2/                       # Advanced pipeline execution results
        ├── advanced_metrics.json # Advanced reconciliation and reporting metrics
        ├── run_history.csv       # Reporting run history and release decisions
        ├── exception_history.csv # Exception tracking across reporting runs
        ├── regulatory_v2_r1.csv  # Initial regulatory reporting draft
        ├── regulatory_v2_r2.csv  # Revised regulatory reporting draft
        ├── exceptions_v2_r1.csv  # Initial reconciliation and data quality exceptions
        ├── exceptions_v2_r2.csv  # Remaining exceptions after revision
        ├── lineage_v2_r1.csv     # Transaction-level lineage for initial report
        ├── lineage_v2_r2.csv     # Transaction-level lineage for revised report
        ├── fraud_v2_r1.csv       # Initial internal fraud monitoring report
        ├── fraud_v2_r2.csv       # Revised internal fraud monitoring report
        ├── adjustments_v2_r1.csv # Initial refunds and chargebacks report
        └── adjustments_v2_r2.csv # Revised refunds and chargebacks report
```

The `outputs/` directory is automatically generated when the pipeline is executed. It contains generated databases, regulatory reports, reconciliation exceptions, data lineage and audit records. Generated outputs and local virtual environments are excluded from version control through `.gitignore`.

## 6. How to Run the Project

Run all commands from the repository root. Python 3.10+ and its built-in SQLite module are required for the core pipeline.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m unittest discover -s tests -v
```

On Windows, activate with `.venv\Scripts\activate`.

### Core pipeline

```bash
python -m src.run --transactions 100000
```

Inspect `outputs/metrics.json`, `outputs/impact.csv` and the generated exception and reporting files.

### Advanced pipeline (recommended)

```bash
python -m src.advanced --transactions 2000 --out outputs/v2
cat outputs/v2/advanced_metrics.json
```

The advanced pipeline produces two reporting versions, exception history, lineage and adjustment reports. Increase transaction counts gradually; the advanced 100,000-record run previously exceeded the execution time available.

### Dashboard

```bash
python -m pip install -r requirements.txt
python -m streamlit run dashboard_v2.py
```

Open http://localhost:8501 and select the output folder `outputs/v2`. For the core dashboard use `python -m streamlit run dashboard.py`. Dashboard execution has not been independently validated.

### Optional hybrid calibration

Download comparable issuer-side ECB observations with consistent geography, period and channel scope. Convert published units to individual transactions and euros, then replace all illustrative values and provenance fields in the template:

```bash
cp data/benchmark.example.json data/benchmark.json
python -m src.run --transactions 100000 --benchmark data/benchmark.json --out outputs/hybrid
```

Keep the original export for auditability. The advanced engine also accepts `--benchmark`. Calibration does not establish real clearing, settlement or fraud probabilities.

## 7. Results

The following results are taken from the committed sample outputs, not estimated production outcomes.

### 7.1 Core reconciliation — 100,000 authorizations

| Metric | Result |
|---|---:|
| Authorizations | 100,000 |
| Eligible purchases (ground truth) | 89,994 |
| Valid non-captured authorizations | 10,006 |
| Transactions with exceptions | 2,772 |
| True positives | 2,772 |
| False positives / false negatives | 0 / 0 |
| Detection precision / recall | 100% / 100% |
| Reporting release | BLOCKED |

| Exception category | Affected records |
|---|---:|
| Clearing amount mismatch | 451 |
| Invalid currency | 475 |
| Settlement mismatch | 485 |
| Duplicate clearing | 483 |
| Missing clearing | 410 |
| Missing settlement | 468 |
| **Total** | **2,772** |

### 7.2 Reporting impact

| Stage | Purchase volume | Value (EUR) |
|---|---:|---:|
| Clean synthetic ground truth | 89,994 | 5,761,785.35 |
| Raw clearing data | 90,067 | 5,762,201.09 |
| Validated draft | 87,222 | 5,587,832.26 |

Raw clearing overstates the ground truth by 73 records and EUR 415.74 (0.0072% by value). Nevertheless, 2,772 eligible purchases (3.08%) have exceptions. Quarantine leaves EUR 173,953.09 (3.02% of ground-truth value) outside the draft. The draft is therefore incomplete, not a corrected final report.

Source: [metrics](sample_results/metrics.json), [impact](sample_results/impact.csv), [control summary](sample_results/control_summary.csv).

### 7.3 Advanced reconciliation and reporting revisions

| Metric | Initial run | Revised run |
|---|---:|---:|
| Reporting cutoff | 5 Apr 2025 | 15 Apr 2025 |
| Authorizations | 2,000 | 2,000 |
| Eligible purchases | 1,794 | 1,794 |
| Validated purchases | 1,738 | 1,744 |
| Open exceptions | 56 | 50 |
| Validated payment value (EUR) | 108,904.64 | 109,307.30 |
| Ground-truth payment value (EUR) | 112,303.80 | 112,303.80 |
| False positives / false negatives | 0 / 0 | 0 / 0 |
| Release status | BLOCKED | BLOCKED |

Six delayed transactions became eligible in the revised run, recovering EUR 402.66 in reportable value and reducing open exceptions by 10.71%. The remaining value gap is EUR 2,996.50. The underlying eligible purchase population did not change.

Source: [advanced metrics](sample_results/v2/advanced_metrics.json), [run history](sample_results/v2/run_history.csv), [exception history](sample_results/v2/exception_history.csv).

## 8. Conclusion and Business Inferences

- **Aggregate reconciliation is insufficient.** A net discrepancy of only EUR 415.74 concealed thousands of transaction-level defects. Controls should assess both record-level consistency and aggregate reporting totals.
- **Business context is essential.** Valid non-captured authorizations and partial captures require lifecycle-aware rules rather than simplistic one-to-one joins.
- **Validation is not remediation.** Excluding problematic records improves the quality of retained data but leaves genuine purchases unreported. Exception owners must investigate, correct and rerun controls before release.
- **Reporting cutoffs affect completeness.** The revised run recovered six purchases and EUR 402.66 without changing the underlying purchase population. Reporting teams need explicit cutoff and revision policies.
- **Traceability supports governance.** Source-to-target mappings, transaction lineage and run history support investigation and review. Capture-level lineage repeats purchase values and must not be summed directly.

The project demonstrates that reliable reporting depends on the combination of domain-aware reconciliation, data quality controls, traceable calculation rules and a release gate. Perfect detection in deliberately designed synthetic scenarios does not imply perfect detection in production. The observed defect frequencies are simulation outcomes, not estimates of actual banking error rates.

## 9. Future Scope

| Enhancement | Business value |
|---|---|
| Verified ECB benchmark integration and historical FX rates | Improve empirical grounding and currency accuracy |
| Snowflake/PostgreSQL deployment and validation | Demonstrate enterprise warehouse compatibility |
| Exception correction and approval workflow | Resolve quarantined records and enable controlled release |
| Additional lifecycle and overlapping-error UAT | Improve coverage of complex payment scenarios |
| Performance optimisation and larger-scale testing | Support high-volume processing |
| Dashboard execution and regression testing | Verify reporting control interface |
| Expanded regulatory taxonomy and rule versioning | Support regulatory change impact analysis |

The current implementation uses SQLite; Snowflake is migration guidance only. It does not implement complete ECB submission formats, actual bank data, or regulatory approval. Three automated tests passed in the original V2 execution; this README revision does not rerun the pipeline.
