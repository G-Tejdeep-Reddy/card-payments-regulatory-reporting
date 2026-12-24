-- Portable SQL views: one row per capture before joining; cutoff applies to arrivals.
DROP VIEW IF EXISTS capture_controls;
CREATE VIEW capture_controls AS
WITH cl AS (SELECT capture_id,COUNT(*) n,SUM(amount) total,MIN(currency) lo,MAX(currency) hi FROM clearing WHERE arrival <= (SELECT cutoff FROM run_context) GROUP BY capture_id),
st AS (SELECT capture_id,COUNT(*) n,SUM(net+fee) gross,MIN(currency) lo,MAX(currency) hi FROM settlement WHERE arrival <= (SELECT cutoff FROM run_context) GROUP BY capture_id)
SELECT p.txn_id,p.capture_id,p.amount,CASE WHEN cl.n IS NULL THEN 'MISSING_CLEAR' WHEN cl.n<>1 THEN 'DUP_CLEAR' WHEN cl.lo<>p.currency OR cl.hi<>p.currency THEN 'BAD_CURRENCY' WHEN cl.total<>p.amount THEN 'BAD_AMOUNT' WHEN st.n IS NULL THEN 'MISSING_SETTLE' WHEN st.n<>1 THEN 'DUP_SETTLE' WHEN st.lo<>p.currency OR st.hi<>p.currency THEN 'BAD_CURRENCY' WHEN st.gross<>cl.total THEN 'BAD_SETTLE' ELSE 'PASS' END control_id FROM capture p LEFT JOIN cl ON p.capture_id=cl.capture_id LEFT JOIN st ON p.capture_id=st.capture_id;
DROP VIEW IF EXISTS exceptions_v2;
CREATE VIEW exceptions_v2 AS SELECT txn_id,MIN(control_id) control_id FROM capture_controls WHERE control_id<>'PASS' GROUP BY txn_id;
DROP VIEW IF EXISTS curated_v2;
CREATE VIEW curated_v2 AS WITH totals AS (SELECT txn_id,SUM(amount) amount FROM capture_controls GROUP BY txn_id) SELECT a.*,t.amount captured_amount,CAST(FLOOR((t.amount*a.fx_ppm+500000)/1000000.0) AS INTEGER) eur_cents FROM auth a JOIN totals t ON a.txn_id=t.txn_id LEFT JOIN exceptions_v2 e ON a.txn_id=e.txn_id WHERE e.txn_id IS NULL AND a.status='CAPTURED';
DROP VIEW IF EXISTS regulatory_v2;
CREATE VIEW regulatory_v2 AS SELECT '2025-Q1' period,issuer,pos,channel,mcc,COUNT(*) volume,SUM(eur_cents) value_eur_cents FROM curated_v2 GROUP BY issuer,pos,channel,mcc;
DROP VIEW IF EXISTS fraud_v2;
CREATE VIEW fraud_v2 AS SELECT c.segment,COUNT(*) volume,SUM(CASE WHEN f.txn_id IS NOT NULL THEN 1 ELSE 0 END) fraud_volume,SUM(CASE WHEN f.txn_id IS NOT NULL THEN c.eur_cents ELSE 0 END) fraud_eur_cents FROM curated_v2 c LEFT JOIN (SELECT DISTINCT txn_id FROM fraud WHERE status='CONFIRMED') f ON c.txn_id=f.txn_id GROUP BY c.segment;
DROP VIEW IF EXISTS adjustments_v2;
CREATE VIEW adjustments_v2 AS SELECT kind,currency,COUNT(*) volume,SUM(amount) amount_minor FROM adjustment GROUP BY kind,currency;
DROP VIEW IF EXISTS lineage_v2;
CREATE VIEW lineage_v2 AS SELECT c.txn_id,p.capture_id,c.issuer,c.pos,c.channel,c.mcc,c.eur_cents,ROW_NUMBER() OVER(PARTITION BY c.txn_id ORDER BY p.capture_id) capture_rank FROM curated_v2 c JOIN capture p ON c.txn_id=p.txn_id;
