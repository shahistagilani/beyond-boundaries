# Testing

Any test data created in a local database, CI, preview, or production must use a title that starts with `TEST-`. After the test, archive that row or delete the test database. Do not leave `TEST-` rows published.

API tests use `beyond_boundaries_test` and drop that database schema at the start of the session. Catalogue seed rows are not test fixtures.

```bash
cd api && ../.venv/bin/python -m pytest
python scripts/check_schema_sql.py
```
