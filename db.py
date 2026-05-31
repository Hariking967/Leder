import sqlite3
import os
import config


def get_conn() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT,
            category    TEXT,
            city        TEXT,
            address     TEXT,
            phone       TEXT,
            email       TEXT,
            website     TEXT,
            has_website INTEGER DEFAULT 0,
            icp_score   INTEGER DEFAULT 0,
            status      TEXT DEFAULT 'raw',
            campaign_id INTEGER,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS campaigns (
            id                     INTEGER PRIMARY KEY AUTOINCREMENT,
            name                   TEXT,
            segment                TEXT,
            email_1                TEXT,
            followup_1             TEXT,
            followup_2             TEXT,
            subject_variants       TEXT,
            grade_score            INTEGER DEFAULT 0,
            status                 TEXT DEFAULT 'draft',
            smartlead_campaign_id  TEXT,
            created_at             TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            launched_at            TIMESTAMP
        )
    """)

    # Nightly snapshots — accumulates reply-rate data for the writer to learn from
    c.execute("""
        CREATE TABLE IF NOT EXISTS performance (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id   INTEGER,
            sends         INTEGER DEFAULT 0,
            opens         INTEGER DEFAULT 0,
            replies       INTEGER DEFAULT 0,
            bounces       INTEGER DEFAULT 0,
            sends_per_reply REAL DEFAULT 0,
            checked_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id)
        )
    """)

    conn.commit()
    conn.close()
