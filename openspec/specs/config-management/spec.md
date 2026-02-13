## ADDED Requirements

### Requirement: Environment-Based Configuration
The system SHALL use Pydantic `BaseSettings` (pydantic-settings) to manage application configuration. Configuration values SHALL be loaded from environment variables with fallback to `.env` files. The active environment SHALL be determined by the `APP_ENV` variable (values: `development`, `production`, `test`).

#### Scenario: Load configuration from environment
- **WHEN** the application starts with `APP_ENV=production` and `DATABASE_URL` set in environment
- **THEN** the settings SHALL reflect production values with the database URL from the environment variable

#### Scenario: Fallback to .env file
- **WHEN** the application starts without explicit environment variables
- **THEN** the settings SHALL load defaults from the `.env` file in the project root

### Requirement: Multi-Environment Configuration Files
The project SHALL provide environment-specific configuration files: `.env.example` (template with all variables documented), `.env` (local development defaults, git-ignored), `.env.test` (test environment overrides). Production values SHALL be injected via environment variables (not files).

#### Scenario: Development environment setup
- **WHEN** a developer clones the project and copies `.env.example` to `.env`
- **THEN** the application SHALL start with development defaults (debug mode, local MySQL, local Redis)

#### Scenario: Test environment configuration
- **WHEN** the test suite runs with `APP_ENV=test`
- **THEN** the settings SHALL load from `.env.test` with test database and isolated Redis database index

### Requirement: Configuration Structure
The Settings class SHALL organize configuration into logical groups: `app` (name, version, debug, env), `database` (URL, pool settings), `redis` (host, port, db, password), `jwt` (key paths, access token TTL, refresh token TTL), `cors` (origins, methods, headers), `logging` (level, file path, rotation). All sensitive values (passwords, keys) SHALL have no default and MUST be explicitly provided.

#### Scenario: Required configuration validation
- **WHEN** the application starts without `DATABASE_URL` configured
- **THEN** Pydantic validation SHALL fail with a clear error message listing the missing required field

#### Scenario: Configuration with sensible defaults
- **WHEN** the application starts with only required fields configured
- **THEN** optional fields SHALL use sensible defaults (e.g., `pool_size=10`, `access_token_ttl=1800`, `log_level=INFO`)

### Requirement: Configuration Singleton
The Settings instance SHALL be created once and cached using `@lru_cache`. A FastAPI dependency (`get_settings`) SHALL provide access to the cached settings instance throughout the application.

#### Scenario: Settings accessed via dependency
- **WHEN** a route handler or service declares `get_settings` as a dependency
- **THEN** it SHALL receive the same cached Settings instance

#### Scenario: Settings immutability
- **WHEN** application code attempts to modify a settings attribute at runtime
- **THEN** the Pydantic model SHALL raise an error (frozen model) preventing runtime mutation

### Requirement: Environment Variable Documentation
The `.env.example` file SHALL document every configuration variable with comments explaining its purpose, expected format, and default value. Variables SHALL be grouped by module (app, database, redis, jwt, cors, logging).

#### Scenario: Complete .env.example
- **WHEN** a developer reads `.env.example`
- **THEN** every environment variable used by the application SHALL be listed with a descriptive comment and example value
