## ADDED Requirements

### Requirement: Structured Logging with Loguru
The system SHALL use Loguru as the logging framework, configured to output structured log entries with the following fields: `timestamp`, `level`, `message`, `request_id`, `user_id` (when available), `path` (API endpoint), `module`, and `function`.

#### Scenario: Log entry format
- **WHEN** a log message is emitted during request processing
- **THEN** the log entry SHALL include timestamp (ISO 8601), log level, message, request_id from context, user_id if authenticated, and the endpoint path

#### Scenario: Log entry outside request context
- **WHEN** a log message is emitted during application startup or background tasks
- **THEN** the log entry SHALL include timestamp, level, message, module, and function; request_id and user_id SHALL be omitted or set to null

### Requirement: Log Level Configuration
The system SHALL support configurable log levels per environment: `DEBUG` for development, `INFO` for production, `WARNING` for test. The log level SHALL be controlled via the `LOG_LEVEL` environment variable.

#### Scenario: Development logging
- **WHEN** the application runs with `LOG_LEVEL=DEBUG`
- **THEN** all log messages at DEBUG level and above SHALL be output to console with colorized formatting

#### Scenario: Production logging
- **WHEN** the application runs with `LOG_LEVEL=INFO`
- **THEN** log messages at INFO level and above SHALL be output in JSON format suitable for log aggregation systems

### Requirement: Log Output Sinks
The system SHALL support multiple log output sinks: console (stderr) for all environments, and rotating file sink for production. File rotation SHALL occur at 10MB with 30-day retention. Sink configuration SHALL be environment-driven.

#### Scenario: Console sink active in development
- **WHEN** the application runs in development mode
- **THEN** logs SHALL be written to stderr with human-readable colorized format

#### Scenario: File sink active in production
- **WHEN** the application runs in production mode
- **THEN** logs SHALL be written to both stderr (JSON format) and a rotating file at `logs/app.log`

### Requirement: Request Context for Logging
The system SHALL use Python `contextvars` to propagate `request_id` and `user_id` through the async call stack, making them automatically available in all log entries during a request lifecycle.

#### Scenario: Request context propagation
- **WHEN** a middleware sets request_id at the start of request processing
- **THEN** all subsequent log calls within the request (including in services and repositories) SHALL automatically include the request_id

#### Scenario: Async context isolation
- **WHEN** two concurrent requests are being processed
- **THEN** each request's log entries SHALL contain their own unique request_id without cross-contamination
