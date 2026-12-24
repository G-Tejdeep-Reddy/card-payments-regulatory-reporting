-- Aggregate before joining: avoid fan-out. Window function identifies repeated events.
CREATE VIEW stg_clearing AS SELECT *, ROW_NUMBER() OVER(PARTITION BY txn_id ORDER BY event_id) AS rn FROM clearing;
CREATE TABLE reconciliation AS
WITH cl AS (SELECT txn_id,COUNT(*) AS cnt, SUM(amount) AS total, SUM(CASE WHEN currency='EUR' THEN 0 ELSE 1 END) AS bad_currency FROM stg_clearing GROUP BY txn_id),
 st AS (SELECT txn_id,COUNT(*) AS cnt,SUM(net_amount+fee) AS gross,SUM(CASE WHEN currency='EUR' THEN 0 ELSE 1 END) AS bad_currency FROM settlement GROUP BY txn_id)
SELECT a.txn_id, a.status, a.expected_capture, cl.total AS cleared, st.gross AS settled_gross,
CASE WHEN a.status<>'CAPTURED' AND (cl.cnt IS NOT NULL OR st.cnt IS NOT NULL) THEN 'UNEXPECTED_EVENT'
 WHEN a.status<>'CAPTURED' THEN 'VALID_NO_CAPTURE'
 WHEN cl.cnt IS NULL THEN 'MISSING_CLEAR' WHEN cl.cnt>1 THEN 'DUP_CLEAR'
 WHEN cl.bad_currency>0 OR COALESCE(st.bad_currency,0)>0 THEN 'BAD_CURRENCY'
 WHEN cl.total<>a.expected_capture THEN 'BAD_CLEAR' WHEN st.cnt IS NULL THEN 'MISSING_SETTLE'
 WHEN st.cnt>1 THEN 'DUP_SETTLE' WHEN st.gross<>cl.total THEN 'BAD_SETTLE' ELSE 'PASS' END AS result
FROM authorization a LEFT JOIN cl USING(txn_id) LEFT JOIN st USING(txn_id);
CREATE UNIQUE INDEX ix_rec ON reconciliation(txn_id);
CREATE VIEW exceptions AS SELECT txn_id,result AS control_id,expected_capture,cleared,settled_gross,'OPEN' AS status,'BLOCKING' AS severity FROM reconciliation WHERE result NOT IN ('PASS','VALID_NO_CAPTURE');
CREATE TABLE curated AS SELECT a.txn_id,cl.day,c.issuer_country,a.acquirer_country,m.pos_country,a.channel,m.mcc,c.segment,cl.amount,
 CASE WHEN EXISTS(SELECT 1 FROM fraud f WHERE f.txn_id=a.txn_id AND f.status='CONFIRMED') THEN 1 ELSE 0 END AS is_fraud
FROM authorization a JOIN reconciliation r USING(txn_id) JOIN clearing cl USING(txn_id) JOIN card c USING(card_id) JOIN merchant m USING(merchant_id) WHERE r.result='PASS';
-- Table 9-inspired subset: issuer-side, electronic card purchases, POS country.
-- Draft only: quarantined records are excluded, release blocked while exceptions open.
CREATE VIEW regulatory_report AS SELECT substr(day,1,4)||'-Q'||((CAST(substr(day,6,2) AS INTEGER)+2)/3) AS period,issuer_country,pos_country,channel,mcc,COUNT(*) AS volume,SUM(amount)/100.0 AS value_eur FROM curated GROUP BY 1,2,3,4,5;
CREATE VIEW internal_fraud_report AS SELECT issuer_country,channel,COUNT(*) AS volume,SUM(is_fraud) AS fraud_volume,SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END)/100.0 AS fraud_value_eur,100.0*SUM(is_fraud)/COUNT(*) AS fraud_rate_pct FROM curated GROUP BY 1,2;
CREATE VIEW segment_report AS SELECT segment,COUNT(*) AS volume,SUM(amount)/100.0 AS value_eur FROM curated GROUP BY 1;
CREATE VIEW control_summary AS SELECT result,COUNT(*) AS records FROM reconciliation GROUP BY result;
-- Evaluation only: oracle is deliberately isolated from reporting.
CREATE VIEW impact AS SELECT 'clean_oracle' AS stage,COUNT(*) AS volume,SUM(amount)/100.0 AS value_eur FROM truth UNION ALL SELECT 'raw_clearing',COUNT(*),SUM(amount)/100.0 FROM clearing UNION ALL SELECT 'validated_draft',COUNT(*),SUM(amount)/100.0 FROM curated;
