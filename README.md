# Card payments regulatory reporting & reconciliation
A reproducible, issuer-side educational simulation inspired by ECB payments statistics. Not a regulatory submission or actual bank data.

## Project Structure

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

## Quick start (Python 3.10–3.13, no mandatory dependencies)
From repository root:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m unittest discover -s tests -v
python -m src.run --transactions 100000
python -m src.run --transactions 1000000 --out outputs/large
```
Windows activation: `.venv\Scripts\activate`. SQLite is included in Python. Large run uses in-memory lists; allow several GB of RAM. Default output is overwritten on rerun; use --out to retain versions.
Optional dashboard: `python -m pip install -r requirements.txt` then `python -m streamlit run dashboard.py`.

## Hybrid approach
Default data is entirely synthetic, with explicit assumptions. To calibrate using actual public aggregates, download a consistent issuer-side population from https://data.ecb.europa.eu/data/datasets/PCP (same geography, period, unit and channel scope). Convert millions to individual transactions and euros. Copy `data/benchmark.example.json` to `data/benchmark.json`, replace every illustrative number and provenance field with verified observations, then run `python -m src.run --benchmark data/benchmark.json`. The code calibrates mean ticket and remote share only; it does not infer clearing or fraud rates. No real aggregates are bundled or claimed to have been downloaded. Keep original export alongside your benchmark for audit. Do not mix sent and received totals.

## Study sequence
1. Read docs/domain.md and docs/requirements.md before coding.
2. Inspect sql/schema.sql and trace one transaction across tables.
3. Read src/run.py: deterministic generator, lifecycle, corruption, loading and exports.
4. Read sql/pipeline.sql: aggregate before joining, window functions, reconciliation, quarantine and reporting.
5. Run tests and inspect outputs/metrics.json, impact.csv and exceptions.csv.
6. Read docs/controls.md and docs/snowflake.md; explain limitations before presenting.
7. Run dashboard and review the blocked release status. A blocked draft is not a successful submission.

## Outputs
SQLite database, CSV regulatory draft, internal fraud and segment reports, exception register, control summary, impact comparison and JSON metrics. `sample_results/` contains actual output from a seeded 100k run. No database or large raw files committed.

## V2 advanced extension (recommended)
From the repository root, using Python 3.10+:

```bash
python -m unittest discover -s tests -v
python -m src.advanced --transactions 2000 --out outputs/v2
python -m pip install -r requirements.txt
python -m streamlit run dashboard_v2.py
```
The advanced engine adds multi-currency illustrative FX, multiple captures, two reporting cutoffs, late arrivals, run/exception history, field mapping and lineage exports. Read docs/advanced.md before interpreting results. The legacy engine remains available for comparison. The optional --benchmark argument accepts the existing benchmark template format; actual ECB observations are not bundled. The advanced sample is tested at 2,000 authorizations; larger runs can be slow. Dashboard and cloud database deployment are untested. The advanced engine is SQLite, not PostgreSQL or Snowflake. Unresolved errors are quarantined rather than repaired. No actual regulatory submission is produced.
