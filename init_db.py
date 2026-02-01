import sqlite3

conn = sqlite3.connect("fefo.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    manufacture_date DATE NOT NULL,
    expiry DATE NOT NULL
)
""")

conn.commit()
conn.close()

print("Đã tạo bảng inventory với ngày sản xuất")
