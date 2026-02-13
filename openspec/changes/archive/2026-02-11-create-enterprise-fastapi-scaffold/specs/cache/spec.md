## ADDED Requirements

### Requirement: Async Redis Client
The system SHALL provide an async Redis client using `redis.asyncio` with connection pooling. The client SHALL be initialized on application startup and closed on shutdown, with connection parameters (host, port, db, password) loaded from environment configuration.

#### Scenario: Redis connection on startup
- **WHEN** the FastAPI application starts
- **THEN** an async Redis connection pool SHALL be established using configuration from environment variables

#### Scenario: Redis connection closure on shutdown
- **WHEN** the FastAPI application shuts down
- **THEN** the Redis connection pool SHALL be gracefully closed

### Requirement: Redis Dependency Injection
The system SHALL provide a FastAPI dependency (`get_redis`) that yields the async Redis client for use in route handlers and services.

#### Scenario: Route accesses Redis via dependency
- **WHEN** a route handler declares `get_redis` as a dependency
- **THEN** it SHALL receive the shared async Redis client instance

### Requirement: Cache Key Naming Convention
All Redis cache keys SHALL follow the naming convention `{project_prefix}:{module}:{identifier}` (e.g., `fastapi_app:user:123`, `fastapi_app:token_blacklist:{jti}`). The project prefix SHALL be configurable.

#### Scenario: Cache key format
- **WHEN** a cache entry is created for user ID 123
- **THEN** the key SHALL follow the pattern `{prefix}:user:123`

#### Scenario: Token blacklist key format
- **WHEN** a JWT token with JTI `abc-def` is blacklisted
- **THEN** the key SHALL be `{prefix}:token_blacklist:abc-def`

### Requirement: Cache TTL Management
Cache entries SHALL support configurable TTL (Time-To-Live). Default TTL values SHALL be defined in configuration and can be overridden per operation.

#### Scenario: Default TTL applied
- **WHEN** a cache entry is stored without explicit TTL
- **THEN** the default TTL from configuration SHALL be applied

#### Scenario: Custom TTL override
- **WHEN** a cache entry is stored with an explicit TTL of 300 seconds
- **THEN** the entry SHALL expire after 300 seconds regardless of default TTL
