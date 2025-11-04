# portal.py  -- minimal Electricity/Water/Gas Consumption CLI
import json
import os
import sys
import re
from datetime import datetime
import numpy as np
import pandas as pd
import sqlite3

DATA_FILE = "consumers.json"

# ---------- helpers for file I/O ----------
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ---------- utility functions ----------
def gen_id(data):
    existing = {rec["id"] for rec in data}
    i = 1
    while True:
        cid = f"C{i:03d}"
        if cid not in existing:
            return cid
        i += 1

def validate_name(name):
    return bool(re.match(r"^[A-Za-z ]{3,50}$", name.strip()))

def find_consumer(data, cid):
    for idx, rec in enumerate(data):
        if rec["id"] == cid:
            return idx, rec
    return None, None

# ---------- core features ----------
def add_consumer(data):
    name = input("Name: ").strip()
    if not validate_name(name):
        print("Invalid name. Use letters and spaces only.")
        return
    ctype = input("Type (electricity/water/gas): ").strip().lower()
    if ctype not in ("electricity", "water", "gas"):
        print("Invalid type.")
        return
    addr = input("Address: ").strip()
    print("Enter last 6 monthly readings separated by space (units):")
    s = input().strip().split()
    try:
        readings = [float(x) for x in s][:6]
    except:
        print("Invalid readings.")
        return
    cid = gen_id(data)
    rec = {"id": cid, "name": name, "address": addr, "type": ctype, "monthly_readings": readings}
    data.append(rec)
    save_data(data)
        # ---- also store in SQL database ----
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    readings_str = ','.join(map(str, readings))
    c.execute("INSERT OR REPLACE INTO consumers VALUES (?, ?, ?, ?, ?)", 
              (cid, name, addr, ctype, readings_str))
    conn.commit()
    conn.close()
    print("Added consumer:", cid)

def update_consumer(data):
    cid = input("Enter consumer id to update: ").strip()
    idx, rec = find_consumer(data, cid)
    if rec is None:
        print("Not found")
        return
    print("1) Update name 2) Update address 3) Update readings")
    ch = input("Choice: ").strip()
    if ch == "1":
        name = input("New name: ").strip()
        if validate_name(name):
            rec["name"] = name
    elif ch == "2":
        rec["address"] = input("New address: ").strip()
    elif ch == "3":
        print("Enter readings separated by space:")
        s = input().strip().split()
        try:
            rec["monthly_readings"] = [float(x) for x in s][:12]
        except:
            print("Invalid readings.")
            return
    data[idx] = rec
    save_data(data)
    print("Updated.")

def delete_consumer(data):
    cid = input("Enter consumer id to delete: ").strip()
    idx, rec = find_consumer(data, cid)
    if rec is None:
        print("Not found")
        return
    confirm = input(f"Delete {rec['name']} ({cid})? y/n: ").strip().lower()
    if confirm == "y":
        data.pop(idx)
        save_data(data)
        print("Deleted.")

def view_client(data):
    cid = input("Enter your consumer id: ").strip()
    _, rec = find_consumer(data, cid)
    if rec is None:
        print("Not found.")
        return
    arr = np.array(rec.get("monthly_readings", []), dtype=float)
    if arr.size == 0:
        print("No readings available.")
        return
    print(f"Consumer: {rec['name']} ({rec['id']})")
    print("Type:", rec["type"])
    print("Readings:", arr.tolist())
    print("Total:", arr.sum())
    print("Average:", round(arr.mean(),2))
    print("Max month:", float(arr.max()))

    # Simple billing example (unit rate)
    rate = {"electricity": 8.0, "water": 2.0, "gas": 5.0}[rec["type"]]
    bill = arr[-1] * rate  # last month
    print(f"Last month bill (units {arr[-1]}) = ₹{bill:.2f}")

def admin_reports(data):
    if not data:
        print("No data.")
        return
    # Create pandas dataframe
    rows = []
    for rec in data:
        total = sum(rec.get("monthly_readings",[]))
        rows.append({"id": rec["id"], "name": rec["name"], "type": rec["type"], "total": total})
    df = pd.DataFrame(rows)
    print("\nTop 5 consumers by total consumption:")
    print(df.sort_values("total", ascending=False).head(5).to_string(index=False))
    # export
    fn = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(fn, index=False)
    print("Report saved to", fn)

# ---------- menus ----------
def admin_menu(data):
    while True:
        print("\n--- ADMIN MENU ---")
        print("1 Add consumer\n2 Update consumer\n3 Delete consumer\n4 Reports\n5 Back")
        ch = input("Choice: ").strip()
        if ch=="1": add_consumer(data)
        elif ch=="2": update_consumer(data)
        elif ch=="3": delete_consumer(data)
        elif ch=="4": admin_reports(data)
        elif ch=="5": break
        else: print("Invalid")

def client_menu(data):
    while True:
        print("\n--- CLIENT MENU ---")
        print("1 View my usage\n2 Back")
        ch = input("Choice: ").strip()
        if ch=="1": view_client(data)
        elif ch=="2": break
        else: print("Invalid")

def main():
    data = load_data()
    while True:
        print("\n== Energy Utility Portal ==")
        print("1 Admin\n2 Client\n3 Exit")
        ch = input("Choice: ").strip()
        if ch=="1":
            admin_menu(data)
            data = load_data()  # reload in case changed
        elif ch=="2":
            client_menu(data)
        elif ch=="3":
            print("Goodbye")
            break
        else:
            print("Invalid choice")

# ---------------- DATABASE SETUP ----------------
DB_FILE = "energyportal.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS consumers (
            id TEXT PRIMARY KEY,
            name TEXT,
            address TEXT,
            type TEXT,
            readings TEXT
        )
    ''')
    conn.commit()
    conn.close()

if __name__=="__main__":
    main()
