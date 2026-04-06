import sqlite3

DB_NAME = "data/crawler.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT UNIQUE,
        title TEXT
    )
    """)

    conn.commit()
    conn.close()


def save_page(url, title, meta, headings, content):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute("""
        INSERT OR IGNORE INTO pages (url, title, meta_description, headings, content)
        VALUES (?, ?, ?, ?, ?)
        """, (url, title, meta, headings, content))

        conn.commit()
    except Exception as e:
        print("DB Error:", e)
    finally:
        conn.close()
        
        
        

