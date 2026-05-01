-- ============================================================
-- CS348 Stage 3: secondary indexes (run after schema.sql)
-- See comments: which routes / reports benefit from each index.
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_watchlist_user_id ON WatchList(user_id);
-- Supports: JOIN Users on /watchlist, /report, /watchlist/add dropdown counts;
--           bulk "promote Watching → Watched" by user_id (Stage 3 transaction).

CREATE INDEX IF NOT EXISTS idx_watchlist_movie_id ON WatchList(movie_id);
-- Supports: JOIN Movies on /watchlist, /report, and add-entry movie joins.

CREATE INDEX IF NOT EXISTS idx_watchlist_status ON WatchList(status);
-- Supports: /report filter WHERE w.status = %s (Requirement 2).

CREATE INDEX IF NOT EXISTS idx_watchlist_user_rating ON WatchList(user_rating);
-- Supports: /report filters on user_rating range (partial scans when combined with other filters).

CREATE INDEX IF NOT EXISTS idx_movies_genre_id ON Movies(genre_id);
-- Supports: JOIN Genres; /report WHERE m.genre_id = %s.

CREATE INDEX IF NOT EXISTS idx_movies_release_year ON Movies(release_year);
-- Supports: /report release year range (m.release_year >= / <=).

CREATE INDEX IF NOT EXISTS idx_users_name ON Users(name);
-- Supports: ORDER BY name when populating user dropdowns (/watchlist/add, bulk promote form).
