## ADDED Requirements

### Requirement: Async Database Engine
The system SHALL create an async SQLAlchemy engine using `create_async_engine` with `aiomysql` driver connecting to MySQL 8.0. The engine SHALL be configured with connection pool parameters (`pool_size`, `max_overflow`, `pool_recycle`, `pool_pre_ping`) loaded from environment configuration.

#### Scenario: Engine initialization on startup
- **WHEN** the FastAPI application starts
- **THEN** an async SQLAlchemy engine SHALL be created with MySQL connection URL from configuration and connection pool settings applied

#### Scenario: Engine disposal on shutdown
- **WHEN** the FastAPI application shuts down
- **THEN** the async engine SHALL be disposed to release all database connections

### Requirement: Async Session Management
The system SHALL provide an async session factory using `async_sessionmaker` bound to the async engine. A FastAPI dependency (`get_db`) SHALL yield an `AsyncSession` per request, committing on success and rolling back on exception.

#### Scenario: Session per request lifecycle
- **WHEN** a route handler depends on `get_db`
- **THEN** it SHALL receive an `AsyncSession` that auto-commits on handler success and auto-rolls-back on unhandled exception

#### Scenario: Session isolation
- **WHEN** two concurrent requests execute simultaneously
- **THEN** each request SHALL operate on its own independent `AsyncSession` instance

### Requirement: Declarative Base Model
The system SHALL define a base ORM model class using SQLAlchemy 2.0 `DeclarativeBase` with common columns: `id` (BigInteger primary key, auto-increment), `created_at` (DateTime, server default `now()`), `updated_at` (DateTime, auto-updated on modification), and `is_deleted` (Boolean, default `False` for soft-delete support).

#### Scenario: All models inherit common fields
- **WHEN** a new ORM model extends the base model
- **THEN** it SHALL automatically include `id`, `created_at`, `updated_at`, and `is_deleted` columns

#### Scenario: Soft delete support
- **WHEN** a record is logically deleted
- **THEN** the `is_deleted` field SHALL be set to `True` rather than physically removing the row

### Requirement: Database Migration Support
The project SHALL include Alembic configuration for async database migration, with migration scripts stored under `alembic/versions/`. The Alembic env SHALL use the async engine for online migrations.

#### Scenario: Generate migration from model changes
- **WHEN** a developer modifies an ORM model and runs `alembic revision --autogenerate`
- **THEN** Alembic SHALL detect schema differences and generate a migration script

#### Scenario: Apply migrations
- **WHEN** `alembic upgrade head` is executed
- **THEN** all pending migration scripts SHALL be applied to the target MySQL database in order
