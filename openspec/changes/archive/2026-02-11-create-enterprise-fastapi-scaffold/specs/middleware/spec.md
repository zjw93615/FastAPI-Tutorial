## ADDED Requirements

### Requirement: Request ID Middleware
The system SHALL inject a unique `request_id` (UUID v4) into every incoming request. If the request includes an `X-Request-ID` header, that value SHALL be used; otherwise, a new UUID SHALL be generated. The request_id SHALL be stored in `contextvars` for logging and SHALL be included in the response `X-Request-ID` header.

#### Scenario: Auto-generated request ID
- **WHEN** a request arrives without `X-Request-ID` header
- **THEN** the middleware SHALL generate a UUID v4, store it in context, and include it in the response `X-Request-ID` header

#### Scenario: Forwarded request ID
- **WHEN** a request arrives with `X-Request-ID: abc-123` header
- **THEN** the middleware SHALL use `abc-123` as the request_id throughout the request lifecycle

### Requirement: Request Logging Middleware
The system SHALL log every incoming request and its corresponding response. The log entry SHALL include: HTTP method, path, query parameters, client IP, user agent, response status code, and processing duration (milliseconds).

#### Scenario: Request and response logged
- **WHEN** a `GET /api/v1/articles?page=1` request is processed in 45ms returning HTTP 200
- **THEN** the middleware SHALL log an INFO entry: `"GET /api/v1/articles?page=1 200 45ms"` with request_id and client IP

#### Scenario: Slow request warning
- **WHEN** a request takes longer than the configured slow request threshold (default 3000ms)
- **THEN** the middleware SHALL log at WARNING level with "Slow request detected" message

### Requirement: CORS Middleware
The system SHALL configure FastAPI CORS middleware with configurable allowed origins, methods, headers, and credentials support. Default development configuration SHALL allow all origins (`*`); production SHALL restrict to configured domain list.

#### Scenario: Development CORS configuration
- **WHEN** the application runs in development mode
- **THEN** CORS SHALL allow all origins (`*`), all methods, and all headers

#### Scenario: Production CORS configuration
- **WHEN** the application runs in production mode with `CORS_ORIGINS=https://example.com,https://app.example.com`
- **THEN** CORS SHALL allow only the configured origins and reject requests from other origins

#### Scenario: Preflight request handling
- **WHEN** a browser sends an OPTIONS preflight request
- **THEN** the CORS middleware SHALL respond with appropriate `Access-Control-Allow-*` headers and HTTP 200

### Requirement: Exception Capture Middleware
The system SHALL include a middleware layer that catches any unhandled exceptions that bypass route-level exception handlers, ensuring no request results in a raw 500 error. The middleware SHALL log the exception and return the standardized error response format.

#### Scenario: Unhandled exception in middleware chain
- **WHEN** an exception occurs in the middleware chain before reaching route handlers
- **THEN** the middleware SHALL catch the exception, log it at ERROR level, and return `{"code": 5000, "message": "Internal server error", "data": null, "request_id": "..."}`

### Requirement: Middleware Ordering
Middleware SHALL be registered in the following order (outermost to innermost): Exception Capture → CORS → Request ID → Request Logging → (route handlers). This ensures request_id is available for logging and CORS headers are applied even on error responses.

#### Scenario: Middleware execution order
- **WHEN** a request is processed through the middleware stack
- **THEN** Exception Capture SHALL wrap all processing, CORS headers SHALL be applied before response, Request ID SHALL be set before logging, and Request Logging SHALL measure the full handler duration
