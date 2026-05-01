-- ============================================================
-- Seed Data for Movie/Entertainment Tracker
-- ============================================================

-- Genres
INSERT INTO Genres (name) VALUES
    ('Action'),
    ('Comedy'),
    ('Drama'),
    ('Horror'),
    ('Science Fiction'),
    ('Romance'),
    ('Thriller'),
    ('Animation'),
    ('Documentary'),
    ('Fantasy');

-- Movies
INSERT INTO Movies (title, genre_id, release_year, director, duration_minutes, avg_rating) VALUES
    ('Inception',          5, 2010, 'Christopher Nolan', 148, 8.8),
    ('The Dark Knight',    1, 2008, 'Christopher Nolan', 152, 9.0),
    ('Interstellar',       5, 2014, 'Christopher Nolan', 169, 8.6),
    ('The Matrix',         5, 1999, 'The Wachowskis',    136, 8.7),
    ('Avengers: Endgame',  1, 2019, 'Russo Brothers',    181, 8.4),
    ('Titanic',            6, 1997, 'James Cameron',     194, 7.8),
    ('Parasite',           7, 2019, 'Bong Joon-ho',      132, 8.6),
    ('The Shawshank Redemption', 3, 1994, 'Frank Darabont', 142, 9.3),
    ('Pulp Fiction',       7, 1994, 'Quentin Tarantino', 154, 8.9),
    ('Forrest Gump',       3, 1994, 'Robert Zemeckis',   142, 8.8),
    ('The Lion King',      8, 1994, 'Roger Allers',       88, 8.5),
    ('Get Out',            4, 2017, 'Jordan Peele',      104, 7.7),
    ('La La Land',         6, 2016, 'Damien Chazelle',   128, 8.0),
    ('Everything Everywhere All at Once', 2, 2022, 'Daniels', 139, 7.8),
    ('Dune',               10, 2021, 'Denis Villeneuve', 155, 8.0);

-- Users
INSERT INTO Users (name, email, age) VALUES
    ('Alice Johnson',  'alice@example.com',   28),
    ('Bob Martinez',   'bob@example.com',     34),
    ('Clara Lee',      'clara@example.com',   22),
    ('David Kim',      'david@example.com',   45),
    ('Eva Williams',   'eva@example.com',     31);

-- WatchList entries
INSERT INTO WatchList (user_id, movie_id, status, watch_date, user_rating, notes) VALUES
    (1,  1,  'Watched',        '2024-01-10', 9.0, 'Mind-blowing plot twists!'),
    (1,  2,  'Watched',        '2024-01-15', 9.5, 'Best superhero movie ever.'),
    (1,  3,  'Want to Watch',  NULL,          NULL, 'On my list for this weekend.'),
    (1,  7,  'Watched',        '2024-02-01', 9.0, 'Deserved every award.'),
    (2,  4,  'Watched',        '2024-01-05', 8.5, 'Classic. Still holds up.'),
    (2,  5,  'Watched',        '2024-03-20', 8.0, 'Great ending to the saga.'),
    (2,  8,  'Watching',       NULL,          NULL, 'About halfway through.'),
    (2, 15,  'Want to Watch',  NULL,          NULL, 'Loved the book.'),
    (3,  6,  'Watched',        '2023-12-25', 7.5, 'Cried at the ending.'),
    (3,  9,  'Watched',        '2024-02-14', 9.0, 'Non-linear storytelling masterclass.'),
    (3, 13,  'Watched',        '2024-03-01', 8.5, 'Beautiful cinematography.'),
    (3, 14,  'Want to Watch',  NULL,          NULL, 'Heard great things about it.'),
    (4, 10,  'Watched',        '2023-11-11', 9.0, 'Life is like a box of chocolates.'),
    (4, 11,  'Watched',        '2024-01-20', 8.0, 'Nostalgic classic.'),
    (4, 12,  'Watched',        '2024-02-28', 8.0, 'Very unsettling. Loved it.'),
    (5,  1,  'Watched',        '2024-03-05', 8.5, 'Had to watch it twice to fully understand.'),
    (5,  4,  'Watched',        '2024-03-10', 9.0, 'The red dress scene is iconic.'),
    (5,  5,  'Watching',       NULL,          NULL, 'Almost done!'),
    (5, 15,  'Watched',        '2024-03-25', 8.5, 'Stunning visuals.'),
    (5,  3,  'Want to Watch',  NULL,          NULL, 'Chris Nolan fan!');
