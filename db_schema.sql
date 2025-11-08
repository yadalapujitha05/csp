
-- SQLite schema for prototype
CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE,
  role TEXT,
  language TEXT
);

CREATE TABLE feed_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  date TEXT,
  feed_type TEXT,
  feed_amount_kg REAL,
  mortality_pct REAL,
  weight_avg_grams REAL
);

CREATE TABLE doubts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  text TEXT,
  voice_path TEXT,
  response_text TEXT,
  response_voice_path TEXT,
  created_at TEXT
);

CREATE TABLE schedules (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  time_iso TEXT,
  message TEXT
);
