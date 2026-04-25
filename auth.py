import sqlite3
import hashlib
import uuid

conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT UNIQUE,
    password TEXT,
    credits INTEGER DEFAULT 100,
    reset_token TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS payments (
    session_id TEXT UNIQUE
)
""")

conn.commit()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username, password):
    try:
        c.execute("INSERT INTO users VALUES (?, ?, ?, ?)",
                  (username, hash_password(password), 100, None))
        conn.commit()
        return True
    except:
        return False


def login_user(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (username, hash_password(password)))
    return c.fetchone()


def get_credits(username):
    c.execute("SELECT credits FROM users WHERE username=?", (username,))
    return c.fetchone()[0]


def deduct_credit(username, amount=1):
    c.execute("UPDATE users SET credits = credits - ? WHERE username=?",
              (amount, username))
    conn.commit()


def add_credits(username, amount):
    c.execute("UPDATE users SET credits = credits + ? WHERE username=?",
              (amount, username))
    conn.commit()


def payment_exists(session_id):
    c.execute("SELECT * FROM payments WHERE session_id=?", (session_id,))
    return c.fetchone()


def save_payment(session_id):
    c.execute("INSERT INTO payments VALUES (?)", (session_id,))
    conn.commit()


def create_reset_token(username):
    token = str(uuid.uuid4())
    c.execute("UPDATE users SET reset_token=? WHERE username=?",
              (token, username))
    conn.commit()
    return token


def reset_password(token, new_password):
    c.execute("SELECT username FROM users WHERE reset_token=?", (token,))
    result = c.fetchone()
    if result:
        c.execute("UPDATE users SET password=?, reset_token=NULL WHERE username=?",
                  (hash_password(new_password), result[0]))
        conn.commit()
        return True
    return False