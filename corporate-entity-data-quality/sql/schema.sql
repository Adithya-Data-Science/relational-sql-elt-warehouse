PRAGMA foreign_keys=ON;
CREATE TABLE clients(client_id TEXT PRIMARY KEY, client_name TEXT NOT NULL);
CREATE TABLE entities(entity_id TEXT PRIMARY KEY, entity_name TEXT NOT NULL CHECK(length(trim(entity_name))>0), client_id TEXT NOT NULL REFERENCES clients(client_id), jurisdiction TEXT NOT NULL CHECK(jurisdiction IN ('NE','IA','DE','NY','TX')), formation_date TEXT NOT NULL, super_client TEXT NOT NULL CHECK(super_client IN ('YES','NO')), balance_cents INTEGER NOT NULL CHECK(balance_cents>=0));
CREATE TABLE finance(entity_id TEXT PRIMARY KEY, expected_balance_cents INTEGER NOT NULL);
CREATE TABLE audit(source_row INTEGER PRIMARY KEY, entity_id TEXT NOT NULL, status TEXT NOT NULL, reasons TEXT NOT NULL);
CREATE VIEW reconciliation AS
WITH keys AS (SELECT entity_id FROM entities UNION SELECT entity_id FROM finance)
SELECT k.entity_id,e.balance_cents,f.expected_balance_cents,
e.balance_cents-f.expected_balance_cents AS variance_cents,
CASE WHEN e.entity_id IS NULL THEN 'MISSING_CRM' WHEN f.entity_id IS NULL THEN 'MISSING_FINANCE' WHEN e.balance_cents=f.expected_balance_cents THEN 'MATCHED' ELSE 'VARIANCE' END AS status
FROM keys k LEFT JOIN entities e USING(entity_id) LEFT JOIN finance f USING(entity_id);
CREATE VIEW super_clients AS SELECT c.client_id,c.client_name,COUNT(e.entity_id) AS entity_count FROM clients c JOIN entities e USING(client_id) WHERE e.super_client='YES' GROUP BY c.client_id,c.client_name;
CREATE VIEW quality_summary AS SELECT status,COUNT(*) AS count FROM audit GROUP BY status;
