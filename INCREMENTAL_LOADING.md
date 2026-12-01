# Incremental ELT extension

The original `pipeline.py` builds a fresh validated dimension/fact warehouse. The optional `incremental_load.py` adds **transactional, idempotent upserts** for repeated batches into an already initialized warehouse.

## Reproduce

```bash
python pipeline.py --customers data/customers.csv --orders data/orders.csv --db data/warehouse.db
python incremental_load.py --customers data/customers.csv --orders data/orders.csv --db data/warehouse.db
pytest -q
```

The incremental loader validates input columns, duplicate IDs, statuses, nonnegative amounts and source foreign keys **before** changing existing tables. SQLite enforces keys; changes to dimensions and facts occur in one transaction. It updates matching orders without duplication and retains records absent from the current batch.

**Boundaries:** SQLite is a local demonstration, not an enterprise warehouse. This implementation demonstrates batch upserts, not change-data capture or distributed orchestration. Every incoming order must have a customer in the same source batch, even if that customer already exists in the warehouse. It does not handle deletions.

See [README.md](README.md) for initial build and modeling.
