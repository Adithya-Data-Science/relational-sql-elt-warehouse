# Corporate Entity Data Quality & CRM Reconciliation

AI-assisted portfolio project using entirely fictional corporate records; no real client, legal, or financial data. Demonstrates careful intake, transfer validation, relational SQL reporting, exception resolution workflows and Excel reconciliation.

## Reproduce

Python 3.10+:

```bash
python -m pip install -r requirements.txt
python pipeline.py --generate
python -m unittest discover -s tests -v
```

Use `python pipeline.py` to process the committed sample inputs without regenerating them. No credentials or external data are required. The script creates SQLite database `results/crm.sqlite` and an Excel workbook `results/crm_audit.xlsx` locally. CSV reports and metrics are committed for review; binary outputs are reproducible from source.

## Workflow

1. Load the 60-entity master, client list, 64-row transfer file and independent finance ledger.
2. Normalize names, jurisdictions and flags, validate IDs, dates, balances and referential integrity.
3. Quarantine malformed records, conflicting duplicates and repeated exact duplicates rather than silently overwriting data. Preserve previous master rows for rejected transfers.
4. Accept valid records as inserts, updates or unchanged rows. Maintain an audit record for each source row.
5. Build a constrained SQLite schema with client/entity relationships and SQL views for reconciliations, priority-client records and quality counts.
6. Export review queues, clean master, SQL reports and a filterable seven-sheet Excel workbook.

## Measured synthetic results

| Metric | Value |
|---|---:|
| Transfer records | 64 |
| Accepted | 54 |
| Quarantined | 10 |
| Final master entities | 61 |
| Inserts / updates / unchanged | 1 / 3 / 50 |
| Finance reconciliation exceptions | 1 |
| Net variance | 500 cents ($5.00) |

All incoming rows reconcile to accepted or quarantined rows. Tests verify expected results, repeatability, preservation of master data in conflicts and rejected cases. A flagged difference remains for manual review: it is not automatically corrected.

## Files

- `pipeline.py`: validation, merge, audit, SQL reporting and Excel export.
- `sql/schema.sql`: data constraints, relational tables, SQL reporting views.
- `data/`: synthetic source files.
- `results/`: audit trail, quarantine, accepted transfers, cleaned records, reconciliation and priority-client reports, metrics.
- `tests/test_pipeline.py`: automated tests.

## Operational limitations

This is a local CRM-style prototype, not a production CRM integration or actual law firm data. No personally identifying data, credentials or confidential client records are used. Production use would require authenticated role-based access, audit retention, approved source-to-target mappings, secure backups, change approvals and tested migration rollback. Jurisdiction and exact-match rules are deliberately simplified; this project provides no legal advice.
