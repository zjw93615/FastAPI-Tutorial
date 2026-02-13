## ADDED Requirements

### Requirement: Role Management
The system SHALL support CRUD operations for roles. Each role SHALL have a unique name, display name, and description. Built-in roles (`super_admin`, `admin`, `user`) SHALL be seeded on initial database migration and SHALL NOT be deletable.

#### Scenario: Create a custom role
- **WHEN** an admin sends `POST /api/v1/roles` with role name, display name, and description
- **THEN** the system SHALL create the role and return HTTP 201 with role details

#### Scenario: List all roles
- **WHEN** an admin sends `GET /api/v1/roles`
- **THEN** the system SHALL return a paginated list of all roles with their associated permissions

#### Scenario: Update a role
- **WHEN** an admin sends `PUT /api/v1/roles/{role_id}` with updated fields
- **THEN** the system SHALL update the role and return the updated role details

#### Scenario: Delete a custom role
- **WHEN** an admin sends `DELETE /api/v1/roles/{role_id}` for a non-built-in role
- **THEN** the system SHALL remove the role and disassociate it from all users, returning HTTP 200

#### Scenario: Prevent deletion of built-in role
- **WHEN** an admin attempts to delete a built-in role (e.g., `super_admin`)
- **THEN** the system SHALL return HTTP 403 with "Built-in roles cannot be deleted"

### Requirement: Permission Management
The system SHALL support defining permissions as resource-action pairs (e.g., `article:create`, `user:delete`). Permissions SHALL be assignable to roles. Each permission SHALL have a unique code, display name, and optional description.

#### Scenario: Create a permission
- **WHEN** an admin sends `POST /api/v1/permissions` with code, display name, and description
- **THEN** the system SHALL create the permission and return HTTP 201

#### Scenario: List permissions
- **WHEN** an admin sends `GET /api/v1/permissions`
- **THEN** the system SHALL return all permissions, optionally filtered by resource prefix

#### Scenario: Assign permissions to role
- **WHEN** an admin sends `POST /api/v1/roles/{role_id}/permissions` with a list of permission IDs
- **THEN** the system SHALL associate the permissions with the role and return the updated role-permissions mapping

#### Scenario: Remove permissions from role
- **WHEN** an admin sends `DELETE /api/v1/roles/{role_id}/permissions` with a list of permission IDs
- **THEN** the system SHALL disassociate the specified permissions from the role

### Requirement: User-Role Binding
The system SHALL support assigning one or more roles to a user. A user's effective permissions SHALL be the union of all permissions from all assigned roles.

#### Scenario: Assign role to user
- **WHEN** an admin sends `POST /api/v1/users/{user_id}/roles` with a list of role IDs
- **THEN** the system SHALL associate the roles with the user

#### Scenario: Remove role from user
- **WHEN** an admin sends `DELETE /api/v1/users/{user_id}/roles` with a list of role IDs
- **THEN** the system SHALL disassociate the specified roles from the user

#### Scenario: View user roles and permissions
- **WHEN** an admin sends `GET /api/v1/users/{user_id}/roles`
- **THEN** the system SHALL return all roles assigned to the user and the aggregated permission list

### Requirement: Permission Check Dependency
The system SHALL provide a reusable FastAPI dependency (`require_permissions`) that accepts a list of required permission codes and verifies the current authenticated user has ALL specified permissions through their assigned roles. If any permission is missing, the request SHALL be rejected.

#### Scenario: User has required permissions
- **WHEN** an authenticated user with `article:create` permission accesses a route requiring `article:create`
- **THEN** the request SHALL proceed normally

#### Scenario: User lacks required permissions
- **WHEN** an authenticated user without `article:create` permission accesses a route requiring `article:create`
- **THEN** the system SHALL return HTTP 403 with "Insufficient permissions" and list the missing permissions

#### Scenario: Super admin bypasses permission checks
- **WHEN** a user with `super_admin` role accesses any permission-protected route
- **THEN** the request SHALL proceed regardless of specific permission assignments

### Requirement: Role-Permission Data Model
The system SHALL maintain three database tables for RBAC: `roles`, `permissions`, and `role_permissions` (many-to-many junction). A `user_roles` junction table SHALL link users to roles (many-to-many).

#### Scenario: Database schema integrity
- **WHEN** the RBAC tables are created via migration
- **THEN** the `role_permissions` table SHALL have foreign keys to `roles.id` and `permissions.id` with cascade delete, and `user_roles` SHALL have foreign keys to `users.id` and `roles.id` with cascade delete
