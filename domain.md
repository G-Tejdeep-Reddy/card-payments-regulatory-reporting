# Payments domain study guide
Cardholder initiates a purchase at a merchant. Acquirer serves the merchant; issuer serves the cardholder; network routes messages and supports clearing and settlement. An on-us transaction can have issuer and acquirer within one institution. Authorization checks funds, risk and credentials; it is not a completed payment. Capture confirms the amount to collect, which may be lower than authorized (e.g. hotel deposit). Clearing exchanges financial details and establishes obligations. Settlement transfers funds, often netted across many transactions; merchant payout is distinct from interbank settlement. This model uses a simplified transaction-level net settlement proxy with a 1% illustrative fee, not a real network settlement file. A reversal releases an authorization; a refund is a subsequent credit; a chargeback is a dispute-related financial reversal and is not automatically fraud. Confirmed fraud is separate from suspicion. SCA is strong customer authentication; contactless wallet payments may be non-remote, online wallets remote. Issuer country, acquirer country and POS country are different attributes. Consumer/SBS/corporate are internal product segments, not assumed regulatory categories. NFRR refers to non-financial regulatory reporting, which can still include monetary measures; it differs from financial statement reporting. Payment statistics are not AML suspicious activity reports.

## Interview questions
- Why not count authorizations? Declines, expiries and reversals are not completed purchases.
- Why not compare gross clearing to net settlement? Fees and netting change the accounting basis.
- Why aggregate before joining? One-to-many joins inflate counts and values.
- Why not deduplicate silently? Duplicate events may be valid partial captures in a real system; investigate grain and business keys first.
- Why quarantine rather than fill missing values? An unsupported correction can create a regulatory misstatement.
- Why can a report still be blocked after controls pass for most rows? Completeness is not guaranteed when exceptions remain.
- How handle late data? Define cutoff, watermark, revision policy and reproducible as-of snapshots; not implemented here.
- How handle a rule change? Version requirements, assess lineage and affected reports, obtain approval, run regression/UAT and parallel reporting.
