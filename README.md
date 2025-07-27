# Lakehouse Monorepo (Explorer & Catalog)

Two FastAPI microservices:

- **explorer**: query gateway (SQL parsing, permission check, executor mock/Athena).
- **catalog**: catalog & permissions (RBAC with resource patterns).

## Quick start

```bash
make up
# Explorer docs: http://localhost:8080/docs
# Catalog  docs: http://localhost:8081/docs
```

## Seed and demo token

```bash
# Seed catalog DB
make seed

# Create a dev token (replace <USER_ID> with printed id)
make token USER_ID=<USER_ID>
```

## Simple query submition

```bash
TOKEN=<you_token>
curl -X POST http://localhost:8080/v1/query \
 -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
 -d '{"sql":"select 1 as id, \"x\" as value","default_catalog":"sales","default_schema":"public"}'
```
