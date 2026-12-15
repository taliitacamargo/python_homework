import sqlite3


# ---------- Task 3:

def add_publisher(cursor, name):
    try:
        cursor.execute("INSERT INTO publishers (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        print(f"{name} is already in the database.")


def add_magazine(cursor, name, publisher_name):
    cursor.execute("SELECT * FROM publishers WHERE name = ?", (publisher_name,))
    results = cursor.fetchall()
    if len(results) > 0:
        publisher_id = results[0][0]
    else:
        print(f"There was no publisher named {publisher_name}.")
        return
    try:
        cursor.execute("INSERT INTO magazines (name, publisher_id) VALUES (?,?)", (name, publisher_id))
    except sqlite3.IntegrityError:
        print(f"{name} is already in the database.")


def add_subscriber(cursor, name, address):
    cursor.execute("SELECT * FROM subscribers WHERE name = ? AND address = ?", (name, address))
    results = cursor.fetchall()
    if len(results) > 0:
        print(f"{name} at {address} is already in the database.")
        return
    try:
        cursor.execute("INSERT INTO subscribers (name, address) VALUES (?,?)", (name, address))
    except sqlite3.IntegrityError:
        print(f"Could not add {name}.")


def add_subscription(cursor, subscriber, address, magazine, expiration_date):
    cursor.execute("SELECT * FROM subscribers WHERE name = ? AND address = ?", (subscriber, address))
    results = cursor.fetchall()
    if len(results) > 0:
        subscriber_id = results[0][0]
    else:
        print(f"There was no subscriber named {subscriber} at {address}.")
        return
    cursor.execute("SELECT * FROM magazines WHERE name = ?", (magazine,))
    results = cursor.fetchall()
    if len(results) > 0:
        magazine_id = results[0][0]
    else:
        print(f"There was no magazine named {magazine}.")
        return
    cursor.execute("SELECT * FROM subscriptions WHERE subscriber_id = ? AND magazine_id = ?", (subscriber_id, magazine_id))
    results = cursor.fetchall()
    if len(results) > 0:
        print(f"Subscriber {subscriber} is already subscribed to {magazine}.")
        return
    try:
        cursor.execute("INSERT INTO subscriptions (subscriber_id, magazine_id, expiration_date) VALUES (?,?,?)", (subscriber_id, magazine_id, expiration_date))
    except sqlite3.IntegrityError:
        print(f"Could not subscribe {subscriber} to {magazine}.")


# ---------- Task 1:

conn = None
try:
    with sqlite3.connect("../db/magazines.db") as conn:
        conn.execute("PRAGMA foreign_keys = 1")
        cursor = conn.cursor()
        print("Database created and connected successfully.")

        # ---------- Task 2:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS publishers (
            publisher_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS magazines (
            magazine_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            publisher_id INTEGER NOT NULL,
            FOREIGN KEY (publisher_id) REFERENCES publishers (publisher_id)
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            subscriber_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            subscription_id INTEGER PRIMARY KEY,
            subscriber_id INTEGER NOT NULL,
            magazine_id INTEGER NOT NULL,
            expiration_date TEXT NOT NULL,
            FOREIGN KEY (subscriber_id) REFERENCES subscribers (subscriber_id),
            FOREIGN KEY (magazine_id) REFERENCES magazines (magazine_id)
        )
        """)
        print("Tables created successfully.")

        # ---------- Task 3:
        add_publisher(cursor, "Conde Nast")
        add_publisher(cursor, "Hearst")
        add_publisher(cursor, "Meredith")

        add_magazine(cursor, "Vogue", "Conde Nast")
        add_magazine(cursor, "The New Yorker", "Conde Nast")
        add_magazine(cursor, "Cosmopolitan", "Hearst")
        add_magazine(cursor, "People", "Meredith")

        add_subscriber(cursor, "Ana Souza", "12 Oak St, Austin, TX")
        add_subscriber(cursor, "Ben Carter", "45 Pine Ave, Denver, CO")
        add_subscriber(cursor, "Chloe Kim", "78 Maple Rd, Seattle, WA")

        add_subscription(cursor, "Ana Souza", "12 Oak St, Austin, TX", "Vogue", "2027-06-30")
        add_subscription(cursor, "Ana Souza", "12 Oak St, Austin, TX", "People", "2027-03-15")
        add_subscription(cursor, "Ben Carter", "45 Pine Ave, Denver, CO", "The New Yorker", "2027-12-31")
        add_subscription(cursor, "Chloe Kim", "78 Maple Rd, Seattle, WA", "Cosmopolitan", "2027-09-01")

        conn.commit()
        print("Sample data inserted successfully.")

        # ---------- Task 4:
        cursor.execute("SELECT * FROM subscribers")
        result = cursor.fetchall()
        print("\nAll subscribers:")
        for row in result:
            print(row)

        cursor.execute("SELECT * FROM magazines ORDER BY name")
        result = cursor.fetchall()
        print("\nAll magazines sorted by name:")
        for row in result:
            print(row)

        cursor.execute("SELECT m.name, p.name FROM magazines m JOIN publishers p ON m.publisher_id = p.publisher_id WHERE p.name = ?", ("Conde Nast",))
        result = cursor.fetchall()
        print("\nMagazines published by Conde Nast:")
        for row in result:
            print(row)

except sqlite3.Error as e:
    print(f"A database error occurred: {e}")

if conn is not None:
    conn.close()

