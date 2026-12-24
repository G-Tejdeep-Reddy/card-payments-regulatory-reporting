# Business requirements and regulatory traceability
Primary reference: https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX%3A02013R1409-20220101 ; amendment https://eur-lex.europa.eu/eli/reg/2020/2011/oj/eng . Annex I Part 2.8 / Table 9 inspires quarterly issuer-side electronic card purchase count/value by remote status, POS country and MCC. Part 2.3 and fraud tables provide context; internal fraud report is NOT a Table 5 submission. Scope: synthetic resident issuers DE/FR/NL, purchases only, EUR only, non-MFI customers assumed, no e-money-only cards, one capture per transaction. All source dates are same-day within H1 2025; real reporting-date rules require separate validation. Actual report units are millions; CSV uses individual counts and euros for readability. No official submission format, complete geography taxonomy or regulator signoff. Verify current legal requirements before real use.

| ID | Requirement | Source / transformation | Acceptance |
|---|---|---|---|
| R1 | Count issuer-side eligible purchases | authorization.status + clearing + reconciliation PASS; count curated txn_id | unique grain, no declined records |
| R2 | Gross value | clearing.amount in EUR cents / 100 | no settlement netting |
| R3 | Channel | authorization.channel | remote/non-remote mutually exclusive |
| R4 | Geography | card.issuer_country and merchant.pos_country | POS distinct from acquirer residency |
| R5 | MCC | merchant.mcc | reference dimension |
| I1 | Internal fraud count/value | confirmed fraud existence + curated amount | no join fanout; full-amount fraud assumption |
| I2 | Internal product split | card.segment | totals tie to curated |
| C1 | Release gate | exceptions count | zero open exceptions before review |

Business owner defines scope and calculation rules; data architect approves grain and lineage; engineer implements; analyst reconciles and tests; compliance owner approves release. No automated submission. Change request example: adding multi-currency affects FX reference data, settlement basis, source mappings, reporting totals and regression tests.
