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
