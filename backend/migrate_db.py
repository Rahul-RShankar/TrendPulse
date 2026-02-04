import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'sql_app.db')
if os.path.exists(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('ALTER TABLE articles ADD COLUMN keywords_list TEXT')
        conn.commit()
        print("Migration successful: Added keywords_list to articles table.")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("Column already exists.")
        else:
            print(f"Error: {e}")
    finally:
        conn.close()
else:
    print(f"Database file not found at {db_path}")
