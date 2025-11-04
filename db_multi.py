import sqlite3

DB_FILE = "energyportal.db"

def connect():
    # This connects to our database
    return sqlite3.connect(DB_FILE)

def create_table():
    # Creates table if it doesn't exist
    conn = connect()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS consumers (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    address TEXT,
                    type TEXT,
                    readings TEXT
                )''')
    conn.commit()
    conn.close()

def add_consumer(cid, name, address, ctype, readings):
    conn = connect()
    c = conn.cursor()
    readings_str = ','.join(map(str, readings))   # convert list to comma-separated string
    c.execute("INSERT INTO consumers VALUES (?, ?, ?, ?, ?)", 
              (cid, name, address, ctype, readings_str))
    conn.commit()
    conn.close()
    print(f"Consumer {name} added successfully!")

def show_all_consumers():
    conn = connect()
    c = conn.cursor()
    c.execute("SELECT * FROM consumers")
    rows = c.fetchall()
    conn.close()
    print("\n--- All Consumers ---")
    for row in rows:
        print(row)

# ----------- MAIN TEST -------------
create_table()

# Add 3 sample consumers
add_consumer("C002", "Priya Sharma", "Block B Vellore", "water", [20,18,22,15,17,19])
add_consumer("C003", "Rohit Singh", "Block C Vellore", "gas", [45,50,49,52,48,55])
add_consumer("C004", "Suresh Patel", "Block D Vellore", "electricity", [100,110,105,120,115,130])

# Show them all
show_all_consumers()
