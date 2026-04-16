# DRF URL Shortener

Minimal Django REST Framework API. The goal of the project is: accept a long URL, generate a short one and allow clients to resolve the short code back to the original URL.

## Decisions Taken

For this small project the following decisions were made:

- Resolve the short URL back to the original one was implemented through `GET /api/short-urls/<code>/` for JSON metadata and `GET /short/<code>/` for HTTP redirection.
- Re-submitting the same `original_url` returns the existing short code instead of creating duplicates.
- Short codes are random 6-character alphanumeric strings.
- The project is configured for local development, not production deployment.

## Getting Started With `uv`

If you do not have `uv` installed yet, start here:

- [official installation guide](https://docs.astral.sh/uv/getting-started/installation/)

### 1. Install dependencies

```bash
uv sync
```

This creates a local virtual environment and installs the dependencies defined in [`pyproject.toml`](pyproject.toml) and locked in [`uv.lock`](uv.lock).

### 2. Apply migrations

```bash
uv run manage.py migrate
```

### 3. Run the development server

```bash
uv run manage.py runserver
```

The API will be available locally at:

- `http://127.0.0.1:8000/`
- `http://localhost:8000/`

## Running Tests

Run the full test suite with:

```bash
uv run manage.py test
```

## API Overview

### 1. Create a short URL

`POST /api/short-urls/`

Request body:

```json
{
  "original_url": "https://example.com/very-very/long/url/even-longer"
}
```

Example response for a new record:

```json
{
  "original_url": "https://example.com/very-very/long/url/even-longer",
  "code": "PSXZ3O",
  "short_url": "http://127.0.0.1:8000/short/PSXZ3O/",
  "details_url": "http://127.0.0.1:8000/api/short-urls/PSXZ3O/"
}
```

Status codes:

- `201 Created` when a new short code is generated
- `200 OK` when the same original URL already exists and the existing code is returned

### 2. Resolve a short code as JSON

`GET /api/short-urls/<code>/`

This returns the original URL together with the generated links.

### 3. Redirect to the original URL

`GET /short/<code>/`

This performs an HTTP redirect to the original URL.
