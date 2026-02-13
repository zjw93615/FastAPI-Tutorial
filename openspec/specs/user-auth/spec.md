## ADDED Requirements

### Requirement: User Registration
The system SHALL allow new users to register by providing username, email, and password. The password SHALL be hashed using bcrypt before storage. Username and email SHALL be unique across the system.

#### Scenario: Successful registration
- **WHEN** a user submits a valid username, email, and password to `POST /api/v1/auth/register`
- **THEN** the system SHALL create a new user record with bcrypt-hashed password, return user information (excluding password), and respond with HTTP 201

#### Scenario: Duplicate username or email
- **WHEN** a user registers with a username or email that already exists
- **THEN** the system SHALL return HTTP 409 with an error message indicating the conflict field

#### Scenario: Invalid registration data
- **WHEN** a user submits registration data failing Pydantic validation (e.g., invalid email format, password too short)
- **THEN** the system SHALL return HTTP 422 with detailed validation errors

### Requirement: User Login with JWT
The system SHALL authenticate users via username/email and password, returning a JWT access token (RS256 signed) and a refresh token upon successful authentication. The access token SHALL contain user ID, username, and roles as claims.

#### Scenario: Successful login
- **WHEN** a user submits valid credentials to `POST /api/v1/auth/login`
- **THEN** the system SHALL verify the password against the bcrypt hash, generate an RS256-signed access token (short-lived, e.g., 30 minutes) and a refresh token (long-lived, e.g., 7 days), and return both tokens

#### Scenario: Invalid credentials
- **WHEN** a user submits incorrect username/email or password
- **THEN** the system SHALL return HTTP 401 with a generic "Invalid credentials" message (not revealing which field is wrong)

#### Scenario: Disabled account login
- **WHEN** a disabled/deactivated user attempts to login
- **THEN** the system SHALL return HTTP 403 with "Account disabled" message

### Requirement: JWT Token Verification
The system SHALL provide a FastAPI dependency (`get_current_user`) that extracts the JWT access token from the `Authorization: Bearer <token>` header, verifies the RS256 signature using the public key, validates expiration, and returns the current user information.

#### Scenario: Valid token authentication
- **WHEN** a request includes a valid, non-expired JWT access token
- **THEN** the dependency SHALL decode the token, query the user from the database, and inject the user object into the route handler

#### Scenario: Expired token
- **WHEN** a request includes an expired JWT access token
- **THEN** the system SHALL return HTTP 401 with "Token expired" error

#### Scenario: Invalid or missing token
- **WHEN** a request is missing the Authorization header or contains an invalid token
- **THEN** the system SHALL return HTTP 401 with "Invalid authentication credentials"

### Requirement: Token Refresh
The system SHALL allow users to obtain a new access token using a valid refresh token, without requiring re-authentication. The old refresh token SHALL be invalidated (rotation) and a new refresh token SHALL be issued.

#### Scenario: Successful token refresh
- **WHEN** a user submits a valid refresh token to `POST /api/v1/auth/refresh`
- **THEN** the system SHALL issue a new access token and a new refresh token, invalidate the old refresh token, and return both new tokens

#### Scenario: Expired or invalid refresh token
- **WHEN** a user submits an expired or invalid refresh token
- **THEN** the system SHALL return HTTP 401 with "Invalid refresh token"

### Requirement: User Logout with Token Blacklist
The system SHALL support user logout by adding the current access token's JTI (JWT ID) to a Redis blacklist. Blacklisted tokens SHALL be rejected during verification for the remaining token lifetime.

#### Scenario: Successful logout
- **WHEN** an authenticated user sends `POST /api/v1/auth/logout`
- **THEN** the system SHALL add the access token's JTI to the Redis blacklist with TTL equal to the token's remaining lifetime, and return HTTP 200

#### Scenario: Blacklisted token rejected
- **WHEN** a request uses an access token whose JTI is in the blacklist
- **THEN** the system SHALL return HTTP 401 with "Token has been revoked"

### Requirement: User Profile Management
The system SHALL allow authenticated users to view and update their own profile information (username, email, avatar). Password changes SHALL require providing the current password for verification.

#### Scenario: View own profile
- **WHEN** an authenticated user sends `GET /api/v1/users/me`
- **THEN** the system SHALL return the user's profile information excluding password hash

#### Scenario: Update own profile
- **WHEN** an authenticated user sends `PUT /api/v1/users/me` with updated fields
- **THEN** the system SHALL update the allowed fields and return the updated profile

#### Scenario: Change password
- **WHEN** an authenticated user submits current password and new password to `PUT /api/v1/users/me/password`
- **THEN** the system SHALL verify the current password, hash the new password with bcrypt, update the record, and return HTTP 200

### Requirement: RS256 Asymmetric Key Configuration
The JWT signing SHALL use RS256 algorithm with an RSA private key for signing and RSA public key for verification. Key paths SHALL be configurable via environment variables. The system SHALL fail fast on startup if keys are missing or invalid.

#### Scenario: Keys loaded on startup
- **WHEN** the application starts with valid RSA key paths in configuration
- **THEN** the private key (for signing) and public key (for verification) SHALL be loaded into memory

#### Scenario: Missing keys fail fast
- **WHEN** the application starts with missing or invalid RSA key paths
- **THEN** the application SHALL raise a startup error with a clear message indicating the key configuration issue
