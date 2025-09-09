# db.py
# Database layer: centralized DB helpers and initialization

import sqlite3
import hashlib
import time
from typing import List, Tuple, Optional

DB_PATH = "blood_donation2.db"


def get_conn():
    return sqlite3.connect(DB_PATH)


def hash_password(password: str) -> str:
    """Return sha256 hex digest for the given password (simple hashing)."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    """Create all required tables if they don't exist and ensure a default admin."""
    conn = get_conn()
    cur = conn.cursor()

    # donors
    cur.execute("""
    CREATE TABLE IF NOT EXISTS donors(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT NOT NULL,
        blood_group TEXT NOT NULL,
        mobile TEXT,
        email TEXT,
        address TEXT,
        diabetic TEXT,
        alcoholic TEXT,
        weight INTEGER,
        time_availability TEXT
    )""")

    # receivers
    cur.execute("""
    CREATE TABLE IF NOT EXISTS receivers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        blood_group TEXT,
        mobile TEXT,
        email TEXT,
        address TEXT,
        emergency TEXT
    )""")

    # emergency requests
    cur.execute("""
    CREATE TABLE IF NOT EXISTS emergency_requests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        blood_group TEXT,
        mobile TEXT,
        created_at TEXT
    )""")

    # admin users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS admins(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT
    )""")

    # logs
    cur.execute("""
    CREATE TABLE IF NOT EXISTS logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        admin_user TEXT,
        action TEXT,
        table_name TEXT,
        record_id INTEGER,
        details TEXT
    )""")

    conn.commit()

    # ensure default admin exists (username: admin, password: admin123)
    cur.execute("SELECT COUNT(*) FROM admins")
    count = cur.fetchone()[0]
    if count == 0:
        default_user = "admin"
        default_pass = "admin123"
        pw_hash = hash_password(default_pass)
        try:
            cur.execute("INSERT INTO admins(username, password_hash) VALUES (?, ?)", (default_user, pw_hash))
            conn.commit()
        except Exception:
            pass

    conn.close()


def verify_admin(username: str, password: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT password_hash FROM admins WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return False
    return row[0] == hash_password(password)


# ----------------- Donor CRUD -----------------
def add_donor(data: dict) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO donors(name, age, gender, blood_group, mobile, email, address, diabetic, alcoholic, weight, time_availability)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("name"),
        int(data.get("age")) if data.get("age") not in (None, "") else None,
        data.get("gender"),
        data.get("blood_group"),
        data.get("mobile"),
        data.get("email"),
        data.get("address"),
        data.get("diabetic"),
        data.get("alcoholic"),
        int(data.get("weight")) if data.get("weight") not in (None, "") else None,
        data.get("time_availability")
    ))
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid


def get_all_donors() -> List[Tuple]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, name, age, gender, blood_group, mobile, email, address, diabetic, alcoholic, weight, time_availability
        FROM donors
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def update_donor(donor_id: int, fields: dict):
    if not fields:
        return
    conn = get_conn()
    cur = conn.cursor()
    keys = []
    values = []
    for k, v in fields.items():
        keys.append(f"{k}=?")
        values.append(v)
    values.append(donor_id)
    sql = f"UPDATE donors SET {', '.join(keys)} WHERE id=?"
    cur.execute(sql, tuple(values))
    conn.commit()
    conn.close()


def delete_donor(donor_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM donors WHERE id = ?", (donor_id,))
    conn.commit()
    conn.close()


# ----------------- Receiver CRUD -----------------
def add_receiver(data: dict) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO receivers(name, age, gender, blood_group, mobile, email, address, emergency)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("name"),
        int(data.get("age")) if data.get("age") not in (None, "") else None,
        data.get("gender"),
        data.get("blood_group"),
        data.get("mobile"),
        data.get("email"),
        data.get("address"),
        data.get("emergency")
    ))
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid


def get_all_receivers() -> List[Tuple]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, gender, blood_group, mobile, email, address, emergency FROM receivers")
    rows = cur.fetchall()
    conn.close()
    return rows


def update_receiver(receiver_id: int, fields: dict):
    if not fields:
        return
    conn = get_conn()
    cur = conn.cursor()
    keys = []
    values = []
    for k, v in fields.items():
        keys.append(f"{k}=?")
        values.append(v)
    values.append(receiver_id)
    sql = f"UPDATE receivers SET {', '.join(keys)} WHERE id=?"
    cur.execute(sql, tuple(values))
    conn.commit()
    conn.close()


def delete_receiver(receiver_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM receivers WHERE id = ?", (receiver_id,))
    conn.commit()
    conn.close()


# ----------------- Emergencies / search / logs -----------------
def add_emergency_request(name: str, blood_group: str, mobile: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO emergency_requests(name, blood_group, mobile, created_at) VALUES (?, ?, ?, ?)",
                (name, blood_group, mobile, time.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


def get_emergencies() -> List[Tuple]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, blood_group, mobile, created_at FROM emergency_requests ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def find_matching_donors(blood_group: str) -> List[Tuple]:
    """Return donors compatible with the given receiver blood group."""
    compat = {
        "A+": ("A+", "A-", "O+", "O-"),
        "A-": ("A-", "O-"),
        "B+": ("B+", "B-", "O+", "O-"),
        "B-": ("B-", "O-"),
        "AB+": ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"),  # universal receiver
        "AB-": ("A-", "B-", "AB-", "O-"),
        "O+": ("O+", "O-"),
        "O-": ("O-",)
    }
    if blood_group not in compat:
        return []
    placeholders = ",".join(["?"] * len(compat[blood_group]))
    sql = f"""
        SELECT id, name, age, gender, blood_group, mobile, email, address, diabetic, alcoholic, weight, time_availability
        FROM donors WHERE blood_group IN ({placeholders})
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, compat[blood_group])
    rows = cur.fetchall()
    conn.close()
    return rows


def add_log(admin_user: str, action: str, table_name: str, record_id: Optional[int], details: str = ""):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO logs(timestamp, admin_user, action, table_name, record_id, details) VALUES (?, ?, ?, ?, ?, ?)",
                (time.strftime("%Y-%m-%d %H:%M:%S"), admin_user, action, table_name, record_id, details))
    conn.commit()
    conn.close()


def get_logs() -> List[Tuple]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, timestamp, admin_user, action, table_name, record_id, details FROM logs ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows
