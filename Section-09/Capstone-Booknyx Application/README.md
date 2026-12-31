# Booknyx – Book Exchange Application

A small Flask application for discovering books, listing a book for exchange, and handling exchange requests.

## Features
- Browse available books and search by title or author.
- Filter books by category.
- Add a book to the community shelf.
- Send and accept/decline exchange requests.
- Local, title-matched SVG book-cover artwork (no external image URLs required).

## Run locally (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:LOAD_SAMPLE_DATA = "1"
python app.py
```

Open http://127.0.0.1:5000.

For Command Prompt, use `.venv\Scripts\activate.bat` and `set LOAD_SAMPLE_DATA=1`.

Sample books are inserted only if the selected database is empty. If you already have a populated `bookloop.db`, it is retained and sample books are not inserted again. To start with a fresh local demo database, stop Flask and rename or remove `instance/bookloop.db` if present, then restart with `LOAD_SAMPLE_DATA=1`.

## Run tests

```bash
python -m pytest -v
```

## Azure DevOps capstone use
- Boards: manage features and user stories for book listing, discovery and exchanges.
- Repos: use feature branches and pull requests.
- Pipelines: run pytest and publish an application artifact.
- Test Plans: create and execute manual test cases for search, listing and exchange requests.
- Artifacts: optionally publish a small reusable Python helper package separately from the web application.
- Deployment: deploy the Flask app to Azure App Service. For persistent cloud data, use a managed database such as Azure Database for PostgreSQL and configure `DATABASE_URL`; do not rely on a local SQLite file for production persistence.

## Important learning-demo limitation
This is an educational capstone starter, not a production-ready marketplace. It does not implement user login, owner authorization, CSRF protection or database migrations. Add those controls before exposing it to real users. Set a strong `SECRET_KEY` in the hosting environment.
