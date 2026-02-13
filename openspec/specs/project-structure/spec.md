## ADDED Requirements

### Requirement: Layered Architecture Directory Structure
The project SHALL organize source code into a layered directory structure under `app/` with the following top-level packages: `routes`, `services`, `repositories`, `models`, `schemas`, `dependencies`, `config`, `utils`, `middlewares`, and `core`. Each package SHALL contain an `__init__.py` file.

#### Scenario: Project root layout
- **WHEN** the project is initialized
- **THEN** the root directory SHALL contain `app/` (application source), `tests/` (test suite), `alembic/` (database migrations), `requirements.txt`, `.env.example`, `README.md`, and `main.py` (application entry point)

#### Scenario: Application package structure
- **WHEN** a developer inspects the `app/` directory
- **THEN** the following sub-packages SHALL exist: `routes/`, `services/`, `repositories/`, `models/`, `schemas/`, `dependencies/`, `config/`, `utils/`, `middlewares/`, `core/`

### Requirement: Routes Layer Responsibility
The routes layer (`app/routes/`) SHALL be responsible exclusively for HTTP route definitions, request parameter extraction, and delegating to the service layer. No business logic SHALL reside in the routes layer.

#### Scenario: Route delegates to service
- **WHEN** an HTTP request reaches a route handler
- **THEN** the handler SHALL extract request parameters, invoke the corresponding service method, and return the service result wrapped in a standardized response

#### Scenario: Route contains no business logic
- **WHEN** a developer reviews any route handler
- **THEN** the handler SHALL NOT contain database queries, permission calculations, or data transformation logic beyond parameter extraction

### Requirement: Service Layer Responsibility
The service layer (`app/services/`) SHALL encapsulate all business logic, coordinate between repositories, manage transactions, and enforce business rules. Services SHALL be async functions.

#### Scenario: Service orchestrates business logic
- **WHEN** a service method is invoked
- **THEN** it SHALL coordinate repository calls, apply business rules, and manage transactions where required

#### Scenario: Service is independently testable
- **WHEN** a unit test targets a service function
- **THEN** the function SHALL accept repository dependencies as parameters (dependency injection), allowing mock repositories

### Requirement: Repository Layer Responsibility
The repository layer (`app/repositories/`) SHALL be responsible exclusively for database CRUD operations using SQLAlchemy async sessions. Repositories SHALL NOT contain business logic.

#### Scenario: Repository performs data access
- **WHEN** a repository method is called with an async session
- **THEN** it SHALL execute SQLAlchemy queries and return ORM model instances or query results

#### Scenario: Repository is decoupled from business logic
- **WHEN** a developer reviews a repository method
- **THEN** it SHALL NOT contain validation rules, permission checks, or cross-entity business orchestration

### Requirement: Model and Schema Separation
The project SHALL separate database ORM models (`app/models/`) from API request/response schemas (`app/schemas/`). ORM models SHALL use SQLAlchemy declarative base. Schemas SHALL use Pydantic v2 `BaseModel`.

#### Scenario: ORM model definition
- **WHEN** a database entity is defined
- **THEN** it SHALL be placed in `app/models/` as a SQLAlchemy declarative model with appropriate table name, columns, and relationships

#### Scenario: Request/response schema definition
- **WHEN** an API endpoint requires input validation or output serialization
- **THEN** Pydantic v2 schemas SHALL be defined in `app/schemas/` with strict type annotations

### Requirement: Modular Business Extension
The project structure SHALL support adding new business modules (e.g., comments, activities) by creating corresponding files in routes, services, repositories, models, and schemas without modifying existing modules.

#### Scenario: Adding a new business module
- **WHEN** a developer needs to add a "comments" module
- **THEN** they SHALL create `routes/comment.py`, `services/comment.py`, `repositories/comment.py`, `models/comment.py`, `schemas/comment.py` and register the router in `main.py` without modifying any existing module files
