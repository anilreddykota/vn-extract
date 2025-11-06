import sqlite3

conn = sqlite3.connect('toll_system.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [row[0] for row in cursor.fetchall()]
print("Tables created:", tables)

# Check if gates table exists and is empty
if 'gates' in tables:
    cursor.execute("SELECT COUNT(*) FROM gates;")
    count = cursor.fetchone()[0]
    print(f"Gates table has {count} records")
    
conn.close()
print("Database check complete!")