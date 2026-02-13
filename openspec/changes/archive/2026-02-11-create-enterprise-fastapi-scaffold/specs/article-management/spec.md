## ADDED Requirements

### Requirement: Create Article
The system SHALL allow authorized users (with `article:create` permission) to create articles with title, content, summary, and optional tags. The article SHALL be associated with the creating user as author.

#### Scenario: Admin creates an article
- **WHEN** an authenticated user with `article:create` permission sends `POST /api/v1/articles` with title, content, and summary
- **THEN** the system SHALL create the article with `status=published`, set the current user as author, and return HTTP 201 with article details

#### Scenario: Unauthorized user attempts to create article
- **WHEN** an authenticated user without `article:create` permission sends `POST /api/v1/articles`
- **THEN** the system SHALL return HTTP 403 with "Insufficient permissions"

### Requirement: Read Articles with Pagination and Filtering
The system SHALL allow any authenticated user to list and view articles with pagination, sorting, and filtering support. Soft-deleted articles SHALL be excluded from normal queries.

#### Scenario: List articles with pagination
- **WHEN** a user sends `GET /api/v1/articles?page=1&page_size=10`
- **THEN** the system SHALL return a paginated response with articles list, total count, current page, page size, and total pages

#### Scenario: Filter articles by keyword
- **WHEN** a user sends `GET /api/v1/articles?keyword=python`
- **THEN** the system SHALL return articles whose title or content contains "python" (case-insensitive)

#### Scenario: Filter articles by author
- **WHEN** a user sends `GET /api/v1/articles?author_id=5`
- **THEN** the system SHALL return only articles authored by user ID 5

#### Scenario: Get article detail
- **WHEN** a user sends `GET /api/v1/articles/{article_id}`
- **THEN** the system SHALL return the full article detail including author information

#### Scenario: Article not found
- **WHEN** a user requests a non-existent or soft-deleted article
- **THEN** the system SHALL return HTTP 404 with "Article not found"

### Requirement: Update Article
The system SHALL allow authorized users (with `article:update` permission) to update article title, content, summary, and tags. Only the article author or a super_admin SHALL be able to update an article.

#### Scenario: Author updates own article
- **WHEN** the article author with `article:update` permission sends `PUT /api/v1/articles/{article_id}` with updated fields
- **THEN** the system SHALL update the article and return the updated article details

#### Scenario: Non-author attempts to update article
- **WHEN** a user with `article:update` permission but NOT the article author (and not super_admin) sends `PUT /api/v1/articles/{article_id}`
- **THEN** the system SHALL return HTTP 403 with "You can only update your own articles"

#### Scenario: Super admin updates any article
- **WHEN** a super_admin user sends `PUT /api/v1/articles/{article_id}` for any article
- **THEN** the system SHALL update the article regardless of authorship

### Requirement: Delete Article (Soft Delete)
The system SHALL allow authorized users (with `article:delete` permission) to soft-delete articles. Only the article author or a super_admin SHALL be able to delete an article. Soft-deleted articles SHALL be excluded from normal list and detail queries.

#### Scenario: Author soft-deletes own article
- **WHEN** the article author with `article:delete` permission sends `DELETE /api/v1/articles/{article_id}`
- **THEN** the system SHALL set `is_deleted=True` on the article and return HTTP 200

#### Scenario: Non-author attempts to delete article
- **WHEN** a user who is NOT the article author (and not super_admin) sends `DELETE /api/v1/articles/{article_id}`
- **THEN** the system SHALL return HTTP 403

### Requirement: Article Data Model
The system SHALL maintain an `articles` table with columns: `id`, `title` (VARCHAR 200, NOT NULL), `content` (TEXT, NOT NULL), `summary` (VARCHAR 500), `author_id` (foreign key to `users.id`), `status` (ENUM: draft/published/archived, default published), `created_at`, `updated_at`, `is_deleted`.

#### Scenario: Article schema validation
- **WHEN** an article is created
- **THEN** `title` SHALL NOT exceed 200 characters, `summary` SHALL NOT exceed 500 characters, and `author_id` SHALL reference a valid user
