from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_db
import os
import psycopg2.extensions as pg_ext

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cs348-movie-tracker-secret")

# WatchList.status CHECK constraint — validate all HTTP input against this set (defense in depth).
ALLOWED_WATCH_STATUSES = frozenset({"Watched", "Watching", "Want to Watch"})


def _parse_optional_int(value, minimum=None, maximum=None):
    """Return int or None; used so report filters never pass unchecked strings into SQL params."""
    if value is None or value == "":
        return None
    try:
        n = int(value)
    except (TypeError, ValueError):
        return None
    if minimum is not None and n < minimum:
        return None
    if maximum is not None and n > maximum:
        return None
    return n


def _parse_optional_rating(value):
    """Return float for user_rating filter or None."""
    if value is None or value == "":
        return None
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    if x < 0 or x > 10:
        return None
    return x


def _build_report_where(genre_id, status, year_min, year_max, rating_min, rating_max):
    """
    Build WHERE fragment and parameter list. Only fixed SQL tokens are concatenated;
    all dynamic values are passed as psycopg2 %s parameters (SQL injection safe).
    """
    conditions = []
    params = []

    if genre_id is not None:
        conditions.append("m.genre_id = %s")
        params.append(genre_id)
    if status:
        conditions.append("w.status = %s")
        params.append(status)
    if year_min is not None:
        conditions.append("m.release_year >= %s")
        params.append(year_min)
    if year_max is not None:
        conditions.append("m.release_year <= %s")
        params.append(year_max)
    if rating_min is not None:
        conditions.append("w.user_rating >= %s")
        params.append(rating_min)
    if rating_max is not None:
        conditions.append("w.user_rating <= %s")
        params.append(rating_max)

    where_clause = " AND ".join(conditions) if conditions else "1=1"
    return where_clause, params

# ============================================================
# Home / Dashboard
# ============================================================

@app.route("/")
def index():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM Movies")
            total_movies = cur.fetchone()["total"]

            cur.execute("SELECT COUNT(*) AS total FROM WatchList")
            total_entries = cur.fetchone()["total"]

            cur.execute("""
                SELECT COUNT(*) AS total FROM WatchList WHERE status = 'Watched'
            """)
            total_watched = cur.fetchone()["total"]

            cur.execute("""
                SELECT ROUND(AVG(user_rating), 2) AS avg FROM WatchList
                WHERE user_rating IS NOT NULL
            """)
            avg_rating = cur.fetchone()["avg"]

            cur.execute("""
                SELECT m.title, AVG(w.user_rating) AS avg_rating
                FROM WatchList w
                JOIN Movies m ON m.movie_id = w.movie_id
                WHERE w.user_rating IS NOT NULL
                GROUP BY m.movie_id, m.title
                ORDER BY avg_rating DESC
                LIMIT 5
            """)
            top_movies = cur.fetchall()

            cur.execute("""
                SELECT g.name, COUNT(w.watch_id) AS cnt
                FROM WatchList w
                JOIN Movies m ON m.movie_id = w.movie_id
                JOIN Genres g ON g.genre_id = m.genre_id
                GROUP BY g.name
                ORDER BY cnt DESC
                LIMIT 5
            """)
            popular_genres = cur.fetchall()

        return render_template(
            "index.html",
            total_movies=total_movies,
            total_entries=total_entries,
            total_watched=total_watched,
            avg_rating=avg_rating,
            top_movies=top_movies,
            popular_genres=popular_genres,
        )
    finally:
        conn.close()


# ============================================================
# Requirement 1 — WatchList CRUD
# ============================================================

@app.route("/watchlist")
def watchlist():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT w.watch_id, u.name AS user_name, m.title AS movie_title,
                       g.name AS genre, m.release_year, w.status,
                       w.watch_date, w.user_rating, w.notes
                FROM WatchList w
                JOIN Users u  ON u.user_id  = w.user_id
                JOIN Movies m ON m.movie_id = w.movie_id
                JOIN Genres g ON g.genre_id = m.genre_id
                ORDER BY w.watch_id DESC
            """)
            entries = cur.fetchall()
            cur.execute("SELECT user_id, name FROM Users ORDER BY name")
            users = cur.fetchall()
        return render_template("watchlist.html", entries=entries, users=users)
    finally:
        conn.close()


@app.route("/watchlist/add", methods=["GET", "POST"])
def add_entry():
    conn = get_db()
    try:
        if request.method == "POST":
            user_id     = request.form["user_id"]
            movie_id    = request.form["movie_id"]
            status      = request.form["status"]
            watch_date  = request.form.get("watch_date") or None
            user_rating = request.form.get("user_rating") or None
            notes       = request.form.get("notes") or None

            if status not in ALLOWED_WATCH_STATUSES:
                flash("Invalid status value.", "danger")
                return redirect(url_for("add_entry"))

            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO WatchList (user_id, movie_id, status, watch_date, user_rating, notes)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (user_id, movie_id, status, watch_date, user_rating, notes))
            conn.commit()
            flash("Entry added successfully!", "success")
            return redirect(url_for("watchlist"))

        # GET — load dropdowns dynamically from DB
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, name FROM Users ORDER BY name")
            users = cur.fetchall()
            cur.execute("""
                SELECT m.movie_id, m.title, g.name AS genre, m.release_year
                FROM Movies m JOIN Genres g ON g.genre_id = m.genre_id
                ORDER BY m.title
            """)
            movies = cur.fetchall()

        return render_template("add_entry.html", users=users, movies=movies)
    except Exception as e:
        conn.rollback()
        flash(f"Error: {e}", "danger")
        return redirect(url_for("watchlist"))
    finally:
        conn.close()


@app.route("/watchlist/edit/<int:watch_id>", methods=["GET", "POST"])
def edit_entry(watch_id):
    conn = get_db()
    try:
        if request.method == "POST":
            status      = request.form["status"]
            watch_date  = request.form.get("watch_date") or None
            user_rating = request.form.get("user_rating") or None
            notes       = request.form.get("notes") or None

            if status not in ALLOWED_WATCH_STATUSES:
                flash("Invalid status value.", "danger")
                return redirect(url_for("edit_entry", watch_id=watch_id))

            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE WatchList
                    SET status=%s, watch_date=%s, user_rating=%s, notes=%s
                    WHERE watch_id=%s
                """, (status, watch_date, user_rating, notes, watch_id))
            conn.commit()
            flash("Entry updated successfully!", "success")
            return redirect(url_for("watchlist"))

        # GET — fetch current entry + dropdowns
        with conn.cursor() as cur:
            cur.execute("""
                SELECT w.*, u.name AS user_name, m.title AS movie_title
                FROM WatchList w
                JOIN Users u  ON u.user_id  = w.user_id
                JOIN Movies m ON m.movie_id = w.movie_id
                WHERE w.watch_id = %s
            """, (watch_id,))
            entry = cur.fetchone()

        if not entry:
            flash("Entry not found.", "danger")
            return redirect(url_for("watchlist"))

        return render_template("edit_entry.html", entry=entry)
    except Exception as e:
        conn.rollback()
        flash(f"Error: {e}", "danger")
        return redirect(url_for("watchlist"))
    finally:
        conn.close()


@app.route("/watchlist/delete/<int:watch_id>", methods=["POST"])
def delete_entry(watch_id):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM WatchList WHERE watch_id = %s", (watch_id,))
        conn.commit()
        flash("Entry deleted.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Error: {e}", "danger")
    finally:
        conn.close()
    return redirect(url_for("watchlist"))


@app.route("/watchlist/promote-watching", methods=["POST"])
def promote_watching_bulk():
    """
    Stage 3: explicit transaction with isolation level + row-level locks.
    SELECT ... FOR UPDATE then UPDATE illustrates safe concurrent access when
    multiple sessions change the same user's watchlist (demo narrative).
    """
    raw_uid = request.form.get("user_id")
    try:
        user_id = int(raw_uid)
        if user_id < 1:
            raise ValueError
    except (TypeError, ValueError):
        flash("Please choose a valid user.", "danger")
        return redirect(url_for("watchlist"))

    conn = get_db()
    prev_iso = conn.isolation_level
    try:
        conn.set_session(isolation_level=pg_ext.ISOLATION_LEVEL_READ_COMMITTED)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT w.watch_id FROM WatchList w
                WHERE w.user_id = %s AND w.status = %s
                FOR UPDATE
                """,
                (user_id, "Watching"),
            )
            cur.fetchall()
            cur.execute(
                """
                UPDATE WatchList
                SET status = %s
                WHERE user_id = %s AND status = %s
                """,
                ("Watched", user_id, "Watching"),
            )
            updated = cur.rowcount
        conn.commit()
        if updated:
            flash(
                f"Transaction committed (READ COMMITTED): {updated} "
                "Watching → Watched (rows were locked with FOR UPDATE first).",
                "success",
            )
        else:
            flash("No rows in Watching status for that user.", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Error: {e}", "danger")
    finally:
        conn.set_session(isolation_level=prev_iso)
        conn.close()
    return redirect(url_for("watchlist"))


# ============================================================
# Requirement 2 — Report / Filter Interface
# ============================================================

@app.route("/report")
def report():
    conn = get_db()
    try:
        # Load filter options dynamically from DB
        with conn.cursor() as cur:
            cur.execute("SELECT genre_id, name FROM Genres ORDER BY name")
            genres = cur.fetchall()

        # Gather filter parameters from query string (parsed — never pass raw strings as typed SQL params)
        genre_id = _parse_optional_int(request.args.get("genre_id"), minimum=1)
        status_raw = request.args.get("status") or ""
        status = status_raw if status_raw in ALLOWED_WATCH_STATUSES else ""
        if status_raw and not status:
            flash("Ignored invalid status filter.", "warning")

        year_min = _parse_optional_int(request.args.get("year_min"), minimum=1888, maximum=2099)
        year_max = _parse_optional_int(request.args.get("year_max"), minimum=1888, maximum=2099)
        if request.args.get("genre_id") and genre_id is None:
            flash("Ignored invalid genre filter.", "warning")
        if request.args.get("year_min") and year_min is None:
            flash("Ignored invalid minimum year.", "warning")
        if request.args.get("year_max") and year_max is None:
            flash("Ignored invalid maximum year.", "warning")
        rating_min = _parse_optional_rating(request.args.get("rating_min"))
        rating_max = _parse_optional_rating(request.args.get("rating_max"))
        if request.args.get("rating_min") and rating_min is None:
            flash("Ignored invalid minimum rating.", "warning")
        if request.args.get("rating_max") and rating_max is None:
            flash("Ignored invalid maximum rating.", "warning")

        # Only run query if at least one filter is set (use parsed values only)
        entries = []
        stats = {}
        filtered = any(
            [
                genre_id is not None,
                bool(status),
                year_min is not None,
                year_max is not None,
                rating_min is not None,
                rating_max is not None,
            ]
        )

        if filtered:
            where_clause, params = _build_report_where(
                genre_id, status or None, year_min, year_max, rating_min, rating_max
            )

            base_from = (
                "FROM WatchList w "
                "JOIN Users u  ON u.user_id  = w.user_id "
                "JOIN Movies m ON m.movie_id = w.movie_id "
                "JOIN Genres g ON g.genre_id = m.genre_id "
            )
            list_sql = (
                "SELECT w.watch_id, u.name AS user_name, m.title AS movie_title, "
                "g.name AS genre, m.release_year, m.director, "
                "m.duration_minutes, w.status, w.watch_date, "
                "w.user_rating, w.notes "
                + base_from
                + "WHERE "
                + where_clause
                + " ORDER BY w.watch_id DESC"
            )
            # Same filters as list rows; Users join omitted (not needed for aggregates).
            stats_sql = (
                "SELECT "
                "COUNT(w.watch_id) AS total_entries, "
                "ROUND(AVG(w.user_rating), 2) AS avg_user_rating, "
                "ROUND(AVG(m.duration_minutes), 1) AS avg_duration, "
                "COUNT(CASE WHEN w.status='Watched' THEN 1 END) AS cnt_watched, "
                "COUNT(CASE WHEN w.status='Watching' THEN 1 END) AS cnt_watching, "
                "COUNT(CASE WHEN w.status='Want to Watch' THEN 1 END) AS cnt_want "
                "FROM WatchList w "
                "JOIN Movies m ON m.movie_id = w.movie_id "
                "JOIN Genres g ON g.genre_id = m.genre_id "
                "WHERE "
                + where_clause
            )

            with conn.cursor() as cur:
                cur.execute(list_sql, params)
                entries = cur.fetchall()
                cur.execute(stats_sql, params)
                stats = cur.fetchone()

        return render_template(
            "report.html",
            genres=genres,
            entries=entries,
            stats=stats,
            filtered=filtered,
            # Pass back selected filters so form stays filled
            sel_genre_id=genre_id,
            sel_status=status,
            sel_year_min=year_min,
            sel_year_max=year_max,
            sel_rating_min=rating_min,
            sel_rating_max=rating_max,
        )
    finally:
        conn.close()


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    app.run(debug=True, port=5001)
