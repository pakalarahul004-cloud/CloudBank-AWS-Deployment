CREATE TABLE IF NOT EXISTS users (
      user_id TEXT PRIMARY KEY, name TEXT NOT NULL, balance INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS transactions (
      transaction_id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(user_id),
      kind TEXT NOT NULL, amount INTEGER NOT NULL, peer TEXT, created_at TEXT NOT NULL);
