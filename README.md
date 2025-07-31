# Delta Lakehouse Explorer with Catalog Authorization

A microservices-based system for exploring data stored in an S3-backed Delta Lakehouse using AWS Athena as the query engine, with comprehensive catalog management and permission controls. The service accepts both Trino-compatible SQL queries and normal SQL queries, converting them to Athena-compatible format for execution.

## Architecture Overview

The system consists of two microservices:

- **Explorer Service** (`services/explorer`): Query gateway that accepts Trino SQL or normal SQL, validates permissions, converts to Athena SQL, and executes queries via Athena
- **Catalog Service** (`services/catalog`): Manages table metadata and access permissions with RBAC support

## Design Decisions & Assumptions

### Core Architecture
- **FastAPI-based microservices** for high performance and automatic OpenAPI documentation
- **PostgreSQL** for catalog metadata and permission storage
- **Redis** for caching query results and execution status
- **Docker Compose** for local development and testing
- **JWT-based authentication** for user identification

### Security & Authorization
- **RBAC (Role-Based Access Control)** with resource pattern matching
- **Synchronous permission checks** before query execution
- **Circuit breaker pattern** for inter-service communication resilience
- **Token-based authentication** with user context extraction

### Performance & Scalability
- **Query result caching** with configurable TTL
- **Pagination support** for large result sets
- **Retry mechanisms** with exponential backoff
- **Connection pooling** for database operations

### Query Processing
- **Multi-format SQL Input**: Accepts both Trino SQL and normal SQL queries
- **SQL validation** using sqlglot for syntax checking with Trino dialect support
- **Table extraction** from SQL queries for permission validation
- **Intelligent SQL conversion**: Automatically detects format and converts Trino SQL to Athena-compatible format
- **Athena execution**: Executes converted queries using AWS Athena

## Quick Start

```bash
# Start all services
make up

# Access API documentation
# Explorer: http://localhost:8080/docs
# Catalog:  http://localhost:8081/docs

# Seed catalog with sample data
make seed

# Generate test token (replace <USER_ID> with printed id)
make token USER_ID=<USER_ID>

# Submit a Trino-compatible query
TOKEN=<your_token>
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT customer_id, name, region FROM awsdatacatalog.sales.customers WHERE region = \"US\"",
    "datasource": "awsdatacatalog",
    "database": "sales"
  }'

# Submit a normal SQL query
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT customer_id, name, region FROM sales.customers WHERE region = \"US\"",
    "datasource": "awsdatacatalog",
    "database": "sales"
  }'
```

## API Endpoints

### Explorer Service (`/v1/`)
- `POST /query` - Submit Trino SQL or normal SQL queries for execution
- `GET /query/{execution_id}/status` - Check query execution status
- `GET /query/{execution_id}/results` - Retrieve paginated query results

### Catalog Service (`/v1/`)
- `POST /permissions/check` - Validate user permissions for resources
- `GET /catalog/tables` - List catalog tables with filtering and pagination

## SQL Format Support

The service supports two SQL formats:

### 1. Trino SQL Format
Uses `catalog.schema.table` notation:
```sql
SELECT * FROM awsdatacatalog.sales.customers
SELECT * FROM delta.sales.orders
```

### 2. Normal SQL Format
Uses `schema.table` or `table` notation:
```sql
SELECT * FROM sales.customers
SELECT * FROM customers
```

### Automatic Format Detection
The service automatically detects the SQL format:
- **Trino format**: Contains `catalog.schema.table` pattern
- **Normal format**: Uses `schema.table` or unqualified table names

### Conversion Examples

**Trino SQL Input:**
```sql
SELECT * FROM awsdatacatalog.sales.customers WHERE region = 'US'
```

**Converted to Athena SQL:**
```sql
SELECT * FROM sales.customers WHERE region = 'US'
```

**Normal SQL Input:**
```sql
SELECT * FROM sales.customers WHERE region = 'US'
```

**No conversion needed** (passed through as-is)

## Missing Components (Challenge Requirements)

### ✅ **Implemented Components**
1. **AWS Athena Integration**: ✅ Fully implemented with boto3 client
2. **Trino SQL Compatibility**: ✅ Fully implemented with syntax conversion
3. **S3 Delta Lakehouse Connection**: ✅ Supported via Athena (configurable S3 locations)

### ❌ **Actually Missing Components**
1. **Real S3 Data Setup**: Need actual Delta tables in S3 with sample data
2. **AWS Credentials Configuration**: Need proper AWS credentials and permissions
3. **Production Environment Variables**: Need production-ready configuration

### Bonus Components Not Implemented
1. **Kafka Event Streaming**: No async event-driven communication between services
2. **Observability**: Missing OpenTelemetry integration for metrics and tracing
3. **CI/CD Pipeline**: No GitHub Actions or equivalent automation
4. **Comprehensive Testing**: Limited test coverage for critical functionality

### Recommended Next Steps
1. **S3 Data Setup**: Create actual Delta tables in S3 with sample data
2. **AWS Configuration**: Set up proper AWS credentials and IAM roles
3. **Production Deployment**: Configure production environment variables
4. **Event Streaming**: Implement Kafka for catalog change notifications
5. **Observability**: Add OpenTelemetry instrumentation
6. **CI/CD**: Create GitHub Actions workflow for testing and deployment

## Development

```bash
# Run tests
make test

# Run individual service tests
make test-explorer
make test-catalog

# Development mode
make explorer  # Run explorer service locally
make catalog   # Run catalog service locally
```

## Environment Variables

### Explorer Service
- `CATALOG_URL`: Catalog service URL (default: http://catalog:8001)
- `JWT_DEV_SECRET`: JWT secret for development
- `REDIS_HOST`, `REDIS_PORT`: Redis connection settings

### Athena Configuration
- `AWS_REGION`: AWS region (default: us-east-1)
- `ATHENA_WORKGROUP`: Athena workgroup (default: primary)
- `ATHENA_OUTPUT_S3`: S3 bucket for Athena output

### Catalog Service
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_HOST`, `REDIS_PORT`: Redis connection settings

## Testing

The project includes unit tests for core functionality:
- SQL validation and parsing
- Permission checking logic
- API endpoint validation
- Error handling scenarios

Run tests with: `make test`

## Security Considerations

- JWT tokens for user authentication
- RBAC with resource pattern matching
- Input validation and SQL injection prevention
- Circuit breakers for fault tolerance
- Secure inter-service communication

## Performance Features

- Redis caching for query results and execution status
- Pagination for large result sets
- Connection pooling for database operations
- Retry mechanisms with exponential backoff
- Circuit breaker pattern for resilience

## SQL Conversion Examples

The service converts Trino SQL to Athena-compatible format:

**Input (Trino SQL):**
```sql
SELECT * FROM awsdatacatalog.sales.customers WHERE region = 'US'
```

**Converted (Athena SQL):**
```sql
SELECT * FROM sales.customers WHERE region = 'US'
```

**Input (Normal SQL):**
```sql
SELECT * FROM sales.customers WHERE region = 'US'
```

**No conversion needed** (passed through as-is)
