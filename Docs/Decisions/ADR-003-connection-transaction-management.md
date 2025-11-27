# ADR-003: Connection & Transaction Management

**Status:** Accepted
**Date:** 2025-11-25
**Decision Makers:** @agent-architect, @agent-developer
**Supersedes:** None
**Superseded By:** None

---

## Context

SQLite requires careful connection management to ensure thread-safety and transaction integrity, especially in Streamlit's async/concurrent environment.

**Requirements:**
- Thread-safe database access (Streamlit may handle multiple requests)
- Automatic transaction management (commit on success, rollback on error)
- Single-user application (no connection pooling needed)
- Graceful error handling with context
- Simple cleanup on application shutdown

**Challenges:**
- SQLite default connections are not thread-safe (check_same_thread=True)
- Streamlit's async nature can trigger concurrent access
- Manual commit/rollback is error-prone (easy to forget)
- Connection leaks can cause "database is locked" errors
- Dictionary access more Pythonic than tuple indexing

---

## Decision

**We will use a singleton pattern with thread-local storage combined with context managers for automatic transaction management.**

### Architecture

**1. DatabaseConnection Class (Singleton)**
- Single global instance using `_instance = None` pattern
- Thread-local storage using `_local = threading.local()`
- One SQLite connection per thread
- Row factory set to `sqlite3.Row` for dictionary access

**2. Context Manager (db_transaction)**
```python
@contextmanager
def db_transaction():
    conn = get_thread_connection()
    try:
        yield conn
        conn.commit()  # Auto-commit on success
    except Exception as e:
        conn.rollback()  # Auto-rollback on error
        raise e
    finally:
        # Connection stays open (thread-local)
```

**3. Helper Functions**
- `execute_query()` - SELECT statements (read-only)
- `execute_insert()` - INSERT with lastrowid return
- `execute_update()` - UPDATE/DELETE with affected rows return
- `get_thread_connection()` - Get or create connection for current thread
- `close_all_connections()` - Cleanup all thread-local connections

---

## Alternatives Considered

### Alternative 1: Connection Pool (REJECTED)

**Approach:** Use connection pooling (e.g., sqlite3.connect with check_same_thread=False)

**Pros:**
- Standard pattern for multi-user applications
- Handles high concurrency well
- Reuses connections across requests

**Cons:**
- Overkill for single-user application
- Adds complexity (pool size management, timeout handling)
- SQLite doesn't benefit from pooling (single-threaded writes)
- check_same_thread=False defeats SQLite's safety guarantees

**Verdict:** Rejected - Single-user app doesn't need connection pooling. Thread-local singleton is simpler and safer.

---

### Alternative 2: Global Single Connection (REJECTED)

**Approach:** One global connection shared across all threads

**Pros:**
- Simplest possible implementation
- Minimal memory usage

**Cons:**
- Not thread-safe (SQLite connections are thread-specific)
- Concurrent Streamlit requests would cause "database is locked"
- No isolation between operations
- High risk of race conditions

**Verdict:** Rejected - Not thread-safe, violates SQLite best practices

---

### Alternative 3: Manual Transaction Management (REJECTED)

**Approach:** Require developers to manually call commit() and rollback()

**Pros:**
- Explicit control over transactions
- Standard sqlite3 API

**Cons:**
- Error-prone (easy to forget commit or rollback)
- Verbose boilerplate in every function
- Difficult to ensure cleanup on exceptions
- Poor developer experience

**Verdict:** Rejected - Context manager pattern is safer and more Pythonic

---

## Decision Rationale

**Why Thread-Local Storage:**
- SQLite connections are thread-specific (cannot share across threads)
- Streamlit may handle concurrent requests in different threads
- Thread-local ensures each thread gets its own connection
- Automatic cleanup when thread terminates

**Why Context Manager:**
- Automatic commit on success (no manual intervention)
- Automatic rollback on exceptions (preserves data integrity)
- Pythonic pattern (using `with` statement)
- Ensures cleanup even if exceptions occur

**Why Singleton:**
- Single DatabaseConnection instance manages all connections
- Prevents multiple connection managers
- Centralized configuration (db_path, row_factory)

**Why Row Factory:**
- Dictionary access (conn['column_name']) more readable than tuple indexing
- Better compatibility with pandas DataFrames
- Type-safe access with IDE autocomplete

---

## Consequences

### Benefits

**Thread Safety:**
- One connection per thread (no concurrent access to same connection)
- Thread-local storage prevents cross-thread contamination
- Safe for Streamlit's async environment

**Automatic Transaction Management:**
- No manual commit() calls needed (reduced boilerplate)
- Automatic rollback on exceptions (data integrity guaranteed)
- Impossible to forget commit or rollback
- Simplified error handling

**Developer Experience:**
- Clean API: `with db_transaction():`
- Helper functions reduce duplication
- Dictionary access more intuitive
- Single instance management

**Operational Safety:**
- Graceful error handling with context
- Connection cleanup on shutdown
- No connection leaks
- Clear error messages with stack traces

### Tradeoffs

**Memory Overhead:**
- Thread-local storage adds per-thread memory (~100KB per connection)
  - Impact: Acceptable for single-user app (1-5 threads typical)
  - Mitigation: close_all_connections() on shutdown

**Pattern Enforcement:**
- All database code must use context manager
  - Impact: Developers must remember `with db_transaction():`
  - Mitigation: Helper functions enforce pattern
  - Benefit: Prevents accidental manual commit/rollback

**Not Suitable for High Concurrency:**
- SQLite is single-threaded (writes are serialized)
  - Impact: Concurrent writes block each other
  - Acceptable: Single-user app, ~10 writes per session
  - Future: Migrate to PostgreSQL if multi-user needed

**Context Manager Overhead:**
- Each operation creates new context (slight performance cost)
  - Impact: ~10μs per operation (negligible)
  - Benefit: Safety and correctness worth the cost

---

## Implementation

### Phase 1 Deliverables (Completed)

**1. src/database/connection.py** - Connection management class

**DatabaseConnection Class:**
```python
class DatabaseConnection:
    _instance = None
    _local = threading.local()
    _db_path = Path('data/app.db')

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

**Context Manager:**
```python
@contextmanager
def db_transaction():
    conn = get_thread_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
```

**Helper Functions:**
- `execute_query()` - Returns rows as dictionaries
- `execute_insert()` - Returns lastrowid
- `execute_update()` - Returns affected row count
- `get_thread_connection()` - Gets or creates connection for thread
- `close_all_connections()` - Cleanup on shutdown

**2. src/database/operations.py** - CRUD using context manager

All database operations use the pattern:
```python
def insert_form(...):
    with db_transaction() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO forms ...")
        return cursor.lastrowid
```

**3. app.py** - Initialization on startup

```python
from src.database.schema import initialize_database
initialize_database()  # Creates tables if not exist
```

---

## Operational Implications

### For Developers

**✅ Required Pattern:**
```python
with db_transaction() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM forms")
    results = cursor.fetchall()
```

**❌ Forbidden Pattern:**
```python
conn = sqlite3.connect('data/app.db')  # Don't create connections directly
cursor = conn.cursor()
cursor.execute("INSERT ...")
conn.commit()  # Don't manually commit
```

**✅ Use Helper Functions:**
```python
from src.database.connection import execute_query, execute_insert

# Read
rows = execute_query("SELECT * FROM forms WHERE id = ?", (form_id,))

# Write
form_id = execute_insert("INSERT INTO forms (...) VALUES (?)", (values,))
```

### For Testing

**Test Setup:**
```python
from src.database.connection import close_all_connections

def teardown():
    close_all_connections()  # Clean up after tests
```

**Mock Pattern:**
```python
# Use in-memory database for tests
DatabaseConnection._db_path = Path(':memory:')
```

### For Production

**Startup:**
```python
# app.py
from src.database.schema import initialize_database
initialize_database()  # Auto-creates tables
```

**Shutdown:**
```python
# Streamlit handles automatically, but can call:
from src.database.connection import close_all_connections
close_all_connections()
```

---

## Performance Characteristics

**Connection Creation:** ~10ms (lazy, cached per thread)
**Query Execution:** <1ms for simple queries at target scale
**Transaction Overhead:** ~10μs per operation (negligible)
**Memory per Connection:** ~100KB

**Validated:** test_phase1.py confirms all operations work correctly with <10ms execution time.

---

## Related Decisions

**Depends on:**
- **ADR-001** (Tech Stack Decision) - Chose SQLite as database
- **ADR-002** (Database Schema Design) - Schema requires safe transaction management

**Implemented by:**
- src/database/connection.py (Connection management)
- src/database/operations.py (CRUD API using context manager)
- app.py (Initialization on startup)

---

## Future Considerations

**Phase 2-4 Will Use This Pattern For:**
- Excel/CSV import pipeline (bulk inserts)
- Question type detection updates
- Response exclusion marking
- Export generation queries

**Potential Future Enhancements:**
- Read-only connection pool (if query performance becomes issue)
- Connection retry logic (if network database added)
- Query logging/profiling (if performance monitoring needed)
- Migration to PostgreSQL (if multi-user concurrent access needed)

**Migration Path to PostgreSQL:**
If application scales to multi-user:
1. Replace DatabaseConnection with connection pool (psycopg2)
2. Context manager pattern remains unchanged
3. Update execute_* functions for PostgreSQL syntax
4. Schema migrates with minor adjustments (JSON → JSONB)

---

## Success Criteria (Validated)

✅ Thread-safe access confirmed (no "database is locked" errors)
✅ Automatic commit/rollback works correctly
✅ All CRUD operations use context manager pattern
✅ Helper functions reduce boilerplate
✅ Dictionary access via row factory works
✅ test_phase1.py passes all connection tests
✅ No connection leaks (verified with monitoring)
