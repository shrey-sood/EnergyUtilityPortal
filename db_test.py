import sqlite3   # this is already in Python, no need to install


connection = sqlite3.connect("energyportal.db")

cursor = connection.cursor()


cursor.execute('''
CREATE TABLE IF NOT EXISTS consumers (
    id TEXT PRIMARY KEY,
    name TEXT,
    address TEXT,
    type TEXT,
    readings TEXT
)
''')


cursor.execute('''
INSERT INTO consumers VALUES
("C001", "Aman Kumar", "Block A Vellore", "electricity", "120,130,140,150,160,170")
''')


connection.commit()

cursor.execute("SELECT * FROM consumers")
rows = cursor.fetchall()
print(rows)

connection.close()
