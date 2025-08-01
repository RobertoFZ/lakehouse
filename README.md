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
# Explorer: http://localhost:8000/docs
# Catalog:  http://localhost:8001/docs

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

## 📋 **Postman Collection & Environment**

For easier API testing and development, we provide a complete Postman collection with environment configuration in the `docs/` folder:

### **Files Available**
- **`docs/Lake House.postman_collection.json`** - Complete API collection with all endpoints
- **`docs/Lakehouse.postman_environment.json`** - Environment variables and configuration

### **Key Features**
- **Pre-configured requests** for all API endpoints
- **Environment variables** for base URLs, tokens, and execution IDs
- **Automated scripts** that save `execution_id` from query responses to make status and results queries more agile
- **Request templates** with proper headers and authentication
- **Response examples** and error handling

### **Getting Started with Postman**
1. **Import the collection**: File → Import → Select `docs/Lake House.postman_collection.json`
2. **Import the environment**: File → Import → Select `docs/Lakehouse.postman_environment.json`
3. **Set up environment variables**:
   - `base_url`: Your service URL (e.g., `http://localhost:8080`)
   - `token`: Your JWT token (generate with `make token USER_ID=<USER_ID>`)
4. **Start testing**: The collection includes scripts that automatically save `execution_id` from query responses, making it easy to check status and retrieve results

### **Workflow with Postman**
1. **Submit Query**: Use the "Submit Query" request
2. **Check Status**: Use "Get Query Status" (automatically uses saved execution_id)
3. **Get Results**: Use "Get Query Results" (automatically uses saved execution_id)

The Postman scripts handle the execution_id management automatically, so you can focus on testing the API functionality without manually copying IDs between requests.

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

### ⚠️ **Important: One SQL Statement Per Request**
The API accepts **only one SQL statement per request**. Multiple statements must be sent as separate API calls.

**✅ Correct - Single statement:**
```sql
SELECT * FROM awsdatacatalog.sales.customers WHERE region = 'US'
```

**❌ Incorrect - Multiple statements:**
```sql
SELECT * FROM awsdatacatalog.sales.customers WHERE region = 'US' SELECT * FROM awsdatacatalog.sales.orders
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

## 🔐 **Roles & Permissions Mapping**

### **User Accounts Created by Seed**

| User Email | User ID | Role | Description |
|------------|---------|------|-------------|
| `demo@example.com` | `<demo_user_id>` | `analyst` | Sales data analyst |
| `admin@example.com` | `<admin_user_id>` | `admin` | System administrator |
| `scientist@example.com` | `<scientist_user_id>` | `data_scientist` | Analytics specialist |

### **Role Permissions**

#### **👨‍💼 Analyst Role (`analyst`)**
**Can access:**
- `awsdatacatalog.sales.*` (all sales tables)
- `awsdatacatalog.sales.customers` (specific table)
- `awsdatacatalog.sales.orders` (specific table)
- `awsdatacatalog.sales.products` (specific table)

**Example queries:**
```sql
-- ✅ Allowed - Sales data
SELECT * FROM awsdatacatalog.sales.customers WHERE region = 'US'
SELECT c.name, o.total FROM awsdatacatalog.sales.customers c 
JOIN awsdatacatalog.sales.orders o ON c.customer_id = o.customer_id

-- ❌ Denied - Analytics data
SELECT * FROM awsdatacatalog.analytics.user_behavior
```

#### **👑 Admin Role (`admin`)**
**Can access:**
- `awsdatacatalog.*.*` (all tables in all databases)

**Example queries:**
```sql
-- ✅ Allowed - Everything
SELECT * FROM awsdatacatalog.sales.customers
SELECT * FROM awsdatacatalog.analytics.user_behavior
SELECT * FROM awsdatacatalog.analytics.metrics
```

#### **🔬 Data Scientist Role (`data_scientist`)**
**Can access:**
- `awsdatacatalog.analytics.*` (all analytics tables)

**Example queries:**
```sql
-- ✅ Allowed - Analytics data
SELECT * FROM awsdatacatalog.analytics.user_behavior
SELECT * FROM awsdatacatalog.analytics.metrics
SELECT event_type, COUNT(*) FROM awsdatacatalog.analytics.user_behavior 
GROUP BY event_type

-- ❌ Denied - Sales data
SELECT * FROM awsdatacatalog.sales.customers
```

### **Available Tables by Database**

#### **📊 Sales Database (`awsdatacatalog.sales`)**
| Table | Columns | Accessible By |
|-------|---------|---------------|
| `customers` | customer_id, name, email, region, country, created_at, status | analyst, admin |
| `orders` | order_id, customer_id, product_id, quantity, total, order_date, status, shipping_address | analyst, admin |
| `products` | product_id, name, category, price, description, in_stock, created_at | analyst, admin |

#### **📈 Analytics Database (`awsdatacatalog.analytics`)**
| Table | Columns | Accessible By |
|-------|---------|---------------|
| `user_behavior` | user_id, session_id, page_url, time_spent, event_type, timestamp, device_type | data_scientist, admin |
| `metrics` | metric_id, metric_name, value, date, dimension, category | data_scientist, admin |

### **Testing Different Roles**

#### **1. Get Tokens for Different Users**
```bash
# Seed the database first
make seed

# Get user IDs from the output, then generate tokens
make token USER_ID=<demo_user_id>      # Analyst role
make token USER_ID=<admin_user_id>     # Admin role  
make token USER_ID=<scientist_user_id> # Data Scientist role
```

#### **2. Test Analyst Role**
```bash
TOKEN=<analyst_token>
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT * FROM awsdatacatalog.sales.customers LIMIT 3",
    "datasource": "awsdatacatalog",
    "database": "sales"
  }'
```

#### **3. Test Admin Role**
```bash
TOKEN=<admin_token>
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT * FROM awsdatacatalog.analytics.user_behavior LIMIT 3",
    "datasource": "awsdatacatalog",
    "database": "analytics"
  }'
```

#### **4. Test Data Scientist Role**
```bash
TOKEN=<scientist_token>
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT event_type, COUNT(*) FROM awsdatacatalog.analytics.user_behavior GROUP BY event_type",
    "datasource": "awsdatacatalog",
    "database": "analytics"
  }'
```

#### **5. Test JOIN Query (Analyst Role)**
```bash
TOKEN=<analyst_token>
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT c.name, o.total FROM awsdatacatalog.sales.customers c JOIN awsdatacatalog.sales.orders o ON c.customer_id = o.customer_id LIMIT 5",
    "datasource": "awsdatacatalog",
    "database": "sales"
  }'
```

### **Permission Error Examples**

#### **Analyst trying to access analytics data:**
```bash
TOKEN=<analyst_token>
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT * FROM awsdatacatalog.analytics.user_behavior",
    "datasource": "awsdatacatalog",
    "database": "analytics"
  }'
```

**Response:**
```json
{
  "error": "Permission denied",
  "message": "You don't have permission to access the requested tables",
  "type": "permission_error",
  "denied_tables": ["awsdatacatalog.analytics.user_behavior"],
  "total_tables": 1,
  "denied_count": 1,
  "effective_roles": ["analyst"],
  "help": "Contact your administrator to request access to these tables"
}
```

#### **Data Scientist trying to access sales data:**
```bash
TOKEN=<scientist_token>
curl -X POST http://localhost:8080/v1/query \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "sql": "SELECT * FROM awsdatacatalog.sales.customers",
    "datasource": "awsdatacatalog",
    "database": "sales"
  }'
```

**Response:**
```json
{
  "error": "Permission denied",
  "message": "You don't have permission to access the requested tables",
  "type": "permission_error",
  "denied_tables": ["awsdatacatalog.sales.customers"],
  "total_tables": 1,
  "denied_count": 1,
  "effective_roles": ["data_scientist"],
  "help": "Contact your administrator to request access to these tables"
}
```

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
