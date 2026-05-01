-- ============================================================
-- CS348 Project Stage 2: Movie/Entertainment Tracker
-- Database Schema (PostgreSQL)
-- ============================================================

-- Drop tables in reverse FK order
DROP TABLE IF EXISTS WatchList;
DROP TABLE IF EXISTS Movies;
DROP TABLE IF EXISTS Genres;
DROP TABLE IF EXISTS Users;

-- -------------------------------------------------------
-- Genres
-- -------------------------------------------------------
CREATE TABLE Genres (
    genre_id   SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL UNIQUE
);

-- -------------------------------------------------------
-- Movies
-- -------------------------------------------------------
CREATE TABLE Movies (
    movie_id        SERIAL PRIMARY KEY,
    title           VARCHAR(255) NOT NULL,
    genre_id        INTEGER NOT NULL REFERENCES Genres(genre_id),
    release_year    INTEGER NOT NULL CHECK (release_year >= 1888),
    director        VARCHAR(255),
    duration_minutes INTEGER CHECK (duration_minutes > 0),
    avg_rating      NUMERIC(3,1) CHECK (avg_rating >= 0 AND avg_rating <= 10)
);

-- -------------------------------------------------------
-- Users
-- -------------------------------------------------------
CREATE TABLE Users (
    user_id  SERIAL PRIMARY KEY,
    name     VARCHAR(255) NOT NULL,
    email    VARCHAR(255) NOT NULL UNIQUE,
    age      INTEGER CHECK (age >= 0)
);

-- -------------------------------------------------------
-- WatchList  (main table for Requirement 1)
-- -------------------------------------------------------
CREATE TABLE WatchList (
    watch_id     SERIAL PRIMARY KEY,
    user_id      INTEGER NOT NULL REFERENCES Users(user_id) ON DELETE CASCADE,
    movie_id     INTEGER NOT NULL REFERENCES Movies(movie_id) ON DELETE CASCADE,
    status       VARCHAR(50) NOT NULL CHECK (status IN ('Watched', 'Watching', 'Want to Watch')),
    watch_date   DATE,
    user_rating  NUMERIC(3,1) CHECK (user_rating >= 0 AND user_rating <= 10),
    notes        TEXT,
    UNIQUE (user_id, movie_id)
);

-- Stage 3: secondary indexes (see indexes.sql for IF NOT EXISTS migration on existing DBs)
CREATE INDEX idx_watchlist_user_id ON WatchList(user_id);
CREATE INDEX idx_watchlist_movie_id ON WatchList(movie_id);
CREATE INDEX idx_watchlist_status ON WatchList(status);
CREATE INDEX idx_watchlist_user_rating ON WatchList(user_rating);
CREATE INDEX idx_movies_genre_id ON Movies(genre_id);
CREATE INDEX idx_movies_release_year ON Movies(release_year);
CREATE INDEX idx_users_name ON Users(name);
