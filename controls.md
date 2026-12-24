# Controls, lineage and UAT
Raw tables preserve injected anomalies. stg_clearing adds a row number for duplicate inspection. reconciliation aggregates events at transaction grain using CTEs. curated contains only passing captured transactions. Report aggregates curated by quarter, issuer country, POS country, channel and MCC. Truth and injected_error are evaluation-only tables; never used to build report. Integer cents avoid binary floating point in transaction calculations.

| Control | Expected outcome |
|---|---|
| Missing clearing | quarantine captured transaction |
| Duplicate clearing | quarantine, do not arbitrarily pick row |
| Wrong clearing amount | compare expected capture, not authorization hold |
| Missing settlement | quarantine captured transaction |
| Wrong settlement amount | compare net plus fee to clearing |
| Wrong currency | quarantine unsupported non-EUR |
| Declined/expired/reversed | valid absence of downstream events |
| Partial capture | valid when expected capture matches |

Priority CASE emits one primary issue per transaction. Generator injects at most one issue per transaction, so perfect detection is expected for these designed cases and does not establish real-world effectiveness. Orphan events, missing master data, multi-capture, late arrival, fraud misclassification and multiple simultaneous errors are not tested or fully controlled. Adjustment table is contextual only; refunds and chargebacks do not feed the scoped gross purchase report. No automatic correction: draft undercounts quarantined transactions. Resolve using source-owner evidence, rerun and obtain approval. The test oracle cannot be used as a production correction source.

UAT: run automated test; verify raw vs oracle vs draft; inspect exceptions by type; check a partial capture and declined transaction; verify report volume ties to curated. Further tests needed for orphan events, nulls, invalid master keys, boundary dates, currencies and amendments. Retain immutable input snapshots and run IDs in production; local demo overwrites default output.
