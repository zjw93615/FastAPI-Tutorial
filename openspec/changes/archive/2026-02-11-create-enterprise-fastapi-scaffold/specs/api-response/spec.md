## ADDED Requirements

### Requirement: Unified Response Envelope
All API endpoints SHALL return responses in a standardized JSON envelope format containing: `code` (integer business status code), `message` (human-readable message), `data` (response payload, nullable), and `request_id` (unique request trace identifier).

#### Scenario: Successful response format
- **WHEN** an API request succeeds
- **THEN** the response body SHALL be `{"code": 0, "message": "success", "data": {...}, "request_id": "uuid-string"}`

#### Scenario: Error response format
- **WHEN** an API request fails with a business error
- **THEN** the response body SHALL be `{"code": <error_code>, "message": "<error_description>", "data": null, "request_id": "uuid-string"}`

#### Scenario: Paginated response format
- **WHEN** an API endpoint returns paginated data
- **THEN** the `data` field SHALL contain `{"items": [...], "total": N, "page": P, "page_size": S, "total_pages": T}`

### Requirement: Business Error Code System
The system SHALL define a standardized set of business error codes grouped by module. Code ranges: 0 = success, 1000-1999 = authentication errors, 2000-2999 = authorization/permission errors, 3000-3999 = resource errors, 4000-4999 = validation errors, 5000-5999 = system errors.

#### Scenario: Authentication error code
- **WHEN** a user provides invalid credentials
- **THEN** the response code SHALL be 1001 (INVALID_CREDENTIALS) with HTTP status 401

#### Scenario: Permission error code
- **WHEN** a user lacks required permissions
- **THEN** the response code SHALL be 2001 (INSUFFICIENT_PERMISSIONS) with HTTP status 403

#### Scenario: Resource not found code
- **WHEN** a requested resource does not exist
- **THEN** the response code SHALL be 3001 (RESOURCE_NOT_FOUND) with HTTP status 404

### Requirement: Response Helper Utilities
The system SHALL provide utility functions (`success_response`, `error_response`, `paginated_response`) that construct standardized response objects, ensuring consistent formatting across all endpoints.

#### Scenario: Using success_response helper
- **WHEN** a route handler calls `success_response(data=user_dict)`
- **THEN** it SHALL return a `JSONResponse` with `{"code": 0, "message": "success", "data": user_dict, "request_id": "<current_request_id>"}`

#### Scenario: Using paginated_response helper
- **WHEN** a route handler calls `paginated_response(items=articles, total=100, page=1, page_size=10)`
- **THEN** it SHALL return a response with pagination metadata and items list
