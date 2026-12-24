CREATE TABLE card(card_id INTEGER PRIMARY KEY, segment TEXT, issuer_country TEXT);
CREATE TABLE merchant(merchant_id INTEGER PRIMARY KEY,pos_country TEXT,mcc TEXT);
CREATE TABLE authorization(txn_id INTEGER PRIMARY KEY,card_id INTEGER,merchant_id INTEGER,day TEXT,amount INTEGER,status TEXT,expected_capture INTEGER,channel TEXT,acquirer_country TEXT);
CREATE TABLE clearing(event_id INTEGER PRIMARY KEY,txn_id INTEGER,day TEXT,amount INTEGER,currency TEXT);
CREATE TABLE settlement(event_id INTEGER PRIMARY KEY,txn_id INTEGER,day TEXT,net_amount INTEGER,fee INTEGER,currency TEXT);
CREATE TABLE fraud(event_id INTEGER PRIMARY KEY,txn_id INTEGER,day TEXT,amount INTEGER,status TEXT);
CREATE TABLE adjustment(event_id INTEGER PRIMARY KEY,txn_id INTEGER,kind TEXT,amount INTEGER);
-- Test-only oracle: NEVER used by production transformations or controls.
CREATE TABLE truth(txn_id INTEGER PRIMARY KEY,day TEXT,issuer_country TEXT,acquirer_country TEXT,pos_country TEXT,channel TEXT,mcc TEXT,segment TEXT,amount INTEGER,is_fraud INTEGER);
CREATE TABLE injected_error(txn_id INTEGER PRIMARY KEY,kind TEXT);
CREATE INDEX ix_clear ON clearing(txn_id); CREATE INDEX ix_settle ON settlement(txn_id); CREATE INDEX ix_fraud ON fraud(txn_id);
