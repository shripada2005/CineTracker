# CS348 Project — Stages 2 & 3: Movie/Entertainment Tracker

## 🌐 Live Demo
**URL**: https://movie-tracker-1052926238548.us-central1.run.app

> Deployed on Google Cloud Run + Cloud SQL (PostgreSQL 15) — us-central1

A full-stack web application built with **Python + Flask** and **PostgreSQL**, developed for CS348 Stages 2 and 3.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Database | PostgreSQL |
| DB Driver | psycopg2 |
| Frontend | HTML/CSS (Jinja2 templates) |

## Database Design

```
Genres(genre_id PK, name)
Movies(movie_id PK, title, genre_id FK→Genres, release_year, director, duration_minutes, avg_rating)
Users(user_id PK, name, email, age)
WatchList(watch_id PK, user_id FK→Users, movie_id FK→Movies, status, watch_date, user_rating, notes)
```

- **WatchList** is the main table for Requirement 1 (CRUD)
- Foreign keys enforce referential integrity
- `status` is constrained to: `'Watched'`, `'Watching'`, `'Want to Watch'`

## Features

### Requirement 1 — WatchList CRUD (`/watchlist`)
- **Add** a new entry — user and movie dropdowns are populated dynamically from the database
- **Edit** an existing entry (status, date, rating, notes)
- **Delete** an entry

### Requirement 2 — Report Interface (`/report`)
- Filter by: genre (from DB), status, release year range, user rating range
- Displays: matching entries table + statistics (avg rating, avg duration, counts by status)

### Stage 3 (code aligned with `ProjectStage2_3.pdf`)

- **SQL injection:** All user-driven values go through **psycopg2 parameterized queries** (`%s` placeholders). Report filters are **parsed and validated** in Python before binding; `status` must match the allowed CHECK values. The dynamic `WHERE` clause is built only from fixed SQL fragments—never from raw request strings.
- **Indexes:** `schema.sql` creates secondary indexes on foreign keys and common report columns. If your database was created before Stage 3, run `psql … -f indexes.sql` once (`CREATE INDEX IF NOT EXISTS`).
- **Transactions:** Watchlist **“Mark all Watching → Watched”** uses `READ COMMITTED`, `SELECT … FOR UPDATE`, then `UPDATE` in one commit (see `promote_watching_bulk` in `app.py`).
- **AI disclosure:** Fill in `AI_USAGE.md` for the course policy and discuss it in your recorded demo.

## Setup

### 1. Create the PostgreSQL database

```bash
psql -U postgres -c "CREATE DATABASE movie_tracker;"
```

### 2. Load the schema and seed data

```bash
psql -U postgres -d movie_tracker -f schema.sql
psql -U postgres -d movie_tracker -f seed.sql
# If the DB already existed from Stage 2, add Stage 3 indexes only:
# psql -U postgres -d movie_tracker -f indexes.sql
```

### 3. Set environment variables (optional — defaults shown)

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=movie_tracker
export DB_USER=postgres
export DB_PASSWORD=your_password
```

### 4. Create virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 5. Run the app

```bash
python app.py
```

Visit: [http://localhost:5000](http://localhost:5000)

## Project Structure

```
cs348-project-stage2/
├── app.py              # Flask routes (dashboard, CRUD, report, Stage 3 bulk txn)
├── database.py         # PostgreSQL connection helper
├── schema.sql          # Database schema (CREATE TABLE + Stage 3 indexes)
├── indexes.sql         # Stage 3 indexes only (for existing DBs)
├── AI_USAGE.md         # Stage 3 AI disclosure (required by course)
├── seed.sql            # Sample data (10 genres, 15 movies, 5 users, 20 entries)
├── requirements.txt    # Python dependencies
├── templates/
│   ├── base.html       # Shared layout & navbar
│   ├── index.html      # Dashboard
│   ├── watchlist.html  # Req 1: List + Delete
│   ├── add_entry.html  # Req 1: Add form (dynamic dropdowns)
│   ├── edit_entry.html # Req 1: Edit form
│   └── report.html     # Req 2: Filter + Report
└── static/
    └── style.css       # Dark-mode styling
```
