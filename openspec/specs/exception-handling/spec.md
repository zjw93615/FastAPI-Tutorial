## ADDED Requirements

### Requirement: Custom Exception Hierarchy
The system SHALL define a hierarchy of custom exception classes rooted at `AppException`. Subclasses SHALL include `AuthenticationException`, `AuthorizationException`, `NotFoundException`, `ConflictException`, `ValidationException`, and `InternalServerException`. Each exception SHALL carry a business error code, HTTP status code, and human-readable message.

#### Scenario: Raising a business exception
- **WHEN** service logic detects invalid credentials
- **THEN** it SHALL raise `AuthenticationException(code=1001, message="Invalid credentials")` which maps to HTTP 401

#### Scenario: Raising a not-found exception
- **WHEN** a repository query returns no results for a required resource
- **THEN** the service SHALL raise `NotFoundException(code=3001, message="Resource not found")` which maps to HTTP 404

### Requirement: Global Exception Handler
The system SHALL register global exception handlers with FastAPI that catch `AppException` (and its subclasses), `RequestValidationError`, `HTTPException`, and unhandled `Exception`. Each handler SHALL return the standardized response envelope format with the appropriate HTTP status code and business error code.

#### Scenario: AppException handled
- **WHEN** a route raises `AuthorizationException(code=2001, message="Insufficient permissions")`
- **THEN** the global handler SHALL return HTTP 403 with body `{"code": 2001, "message": "Insufficient permissions", "data": null, "request_id": "..."}`

#### Scenario: Pydantic validation error handled
- **WHEN** a request body fails Pydantic v2 validation
- **THEN** the global handler SHALL return HTTP 422 with `code=4001`, `message="Validation error"`, and `data` containing the field-level error details

#### Scenario: Unhandled exception caught
- **WHEN** an unexpected exception occurs (e.g., database connection failure)
- **THEN** the global handler SHALL return HTTP 500 with `code=5000`, `message="Internal server error"`, log the full traceback at ERROR level, and NOT expose internal error details to the client

### Requirement: Exception Logging Integration
All caught exceptions SHALL be logged with appropriate severity: `WARNING` for client errors (4xx), `ERROR` for server errors (5xx). Log entries SHALL include request_id, user_id (if authenticated), endpoint path, exception class, and message.

#### Scenario: Client error logged as warning
- **WHEN** a `NotFoundException` is raised
- **THEN** the system SHALL log at WARNING level with request context

#### Scenario: Server error logged with traceback
- **WHEN** an unhandled exception is caught by the global handler
- **THEN** the system SHALL log at ERROR level with the full exception traceback and request context
