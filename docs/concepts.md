## Multi-Tenant Database Architecture

Multi-tenancy means multiple customers (tenants) use the same application while keeping their data isolated.

### 1. Shared Database, Shared Tables (Logical Isolation)
- All tenants share the same database and tables.
- Every tenant-specific table contains a `tenant_id` column.
- Queries must filter data using `tenant_id`.
- **Pros:** Low cost, easy maintenance and schema updates.
- **Cons:** Risk of data leaks if tenant filters are missed; noisy-neighbor performance issues.

### 2. Shared Database, Separate Schemas (Schema Isolation)
- All tenants share one database, but each tenant has a separate schema.
- Example: `tenant_a.users`, `tenant_b.users`.
- **Pros:** Better data isolation and easier tenant-specific backups.
- **Cons:** Schema changes and migrations become difficult to manage across many tenants.

### 3. Separate Database per Tenant (Physical Isolation)
- Each tenant gets its own separate database.
- **Pros:** Strong isolation, independent performance and customization.
- **Cons:** High infrastructure cost and complex maintenance, backups and migrations.

### Quick Comparison

| Approach | Data isolation | Cost | Complexity |
|---|---|---|---|
| Shared tables | Logical | Low | Low |
| Separate schemas | Schema-level | Medium | Medium–High |
| Separate databases | Physical | High | High |

**Key takeaway:** The main difference is how tenant data is stored and isolated.

## Alembic 
- config.set_main_option(key, value)
- Used in Alembic's env.py to dynamically add or override settings in alembic.ini at runtime.
- Avoids manually editing the configuration file. (.ini file)


## Database Server vs Database Client

**Database Server (PostgreSQL)**
- Software that stores, manages and processes database data.
- Accepts connections and executes SQL queries.
- Runs as a Windows service or inside a Docker container.

**Database Client**
- A tool used to communicate with the database server.
- Sends SQL queries and displays the results.
- Examples: `psql` (CLI), pgAdmin and DBeaver (GUI).

**Application as a Database Client**
- FastAPI applications also communicate with PostgreSQL.
- SQLAlchemy + Psycopg send queries to the PostgreSQL server and receive results.

**Key takeaway:** PostgreSQL is the server; psql, pgAdmin, DBeaver and our application are clients that communicate with it.


Method	Purpose
db.add(obj)	Stage a new object to be inserted (writes on flush or commit)
db.flush()	Send the pending changes to the database, but don’t finalize them
db.commit()	Finalize everything, so the changes become permanent
db.scalars(query)	Run a SELECT and return many objects
db.scalar(query)	Run a SELECT and return one object, or None
db.execute(query)	Run a query and return raw rows (tuples)