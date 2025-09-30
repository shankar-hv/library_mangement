import sqlite3
from datetime import datetime

# Connect to SQLite database
conn = sqlite3.connect("library.db")
cursor = conn.cursor()

# Create tables if not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    available INTEGER DEFAULT 1
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    member_id INTEGER,
    borrow_date TEXT,
    return_date TEXT,
    FOREIGN KEY(book_id) REFERENCES books(id),
    FOREIGN KEY(member_id) REFERENCES members(id)
)
""")

conn.commit()

# ---------------- Functions ----------------
def add_book(title, author):
    cursor.execute("INSERT INTO books (title, author) VALUES (?, ?)", (title, author))
    conn.commit()
    print(f"Book '{title}' added successfully.")

def add_member(name):
    cursor.execute("INSERT INTO members (name) VALUES (?)", (name,))
    conn.commit()
    print(f"Member '{name}' added successfully.")

def borrow_book(book_id, member_id):
    cursor.execute("SELECT available FROM books WHERE id=?", (book_id,))
    book = cursor.fetchone()
    if book and book[0]:
        cursor.execute("INSERT INTO transactions (book_id, member_id, borrow_date) VALUES (?, ?, ?)",
                       (book_id, member_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        cursor.execute("UPDATE books SET available=0 WHERE id=?", (book_id,))
        conn.commit()
        print("Book borrowed successfully.")
    else:
        print("Book is not available.")

def return_book(book_id, member_id):
    cursor.execute("""
        SELECT id FROM transactions 
        WHERE book_id=? AND member_id=? AND return_date IS NULL
    """, (book_id, member_id))
    transaction = cursor.fetchone()
    if transaction:
        cursor.execute("UPDATE transactions SET return_date=? WHERE id=?",
                       (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), transaction[0]))
        cursor.execute("UPDATE books SET available=1 WHERE id=?", (book_id,))
        conn.commit()
        print("Book returned successfully.")
    else:
        print("No active borrow record found.")

def list_books():
    cursor.execute("SELECT id, title, author, available FROM books")
    books = cursor.fetchall()
    print("\nBooks List:")
    for b in books:
        status = "Available" if b[3] else "Borrowed"
        print(f"ID: {b[0]}, Title: {b[1]}, Author: {b[2]}, Status: {status}")
    print()

def list_members():
    cursor.execute("SELECT id, name FROM members")
    members = cursor.fetchall()
    print("\nMembers List:")
    for m in members:
        print(f"ID: {m[0]}, Name: {m[1]}")
    print()

# ---------------- Command Line Interface ----------------
def menu():
    while True:
        print("\n--- Library Management System ---")
        print("1. Add Book")
        print("2. Add Member")
        print("3. Borrow Book")
        print("4. Return Book")
        print("5. List Books")
        print("6. List Members")
        print("7. Exit")
        choice = input("Enter your choice: ")
        if choice == "1":
            title = input("Book Title: ")
            author = input("Author: ")
            add_book(title, author)
        elif choice == "2":
            name = input("Member Name: ")
            add_member(name)
        elif choice == "3":
            book_id = int(input("Book ID: "))
            member_id = int(input("Member ID: "))
            borrow_book(book_id, member_id)
        elif choice == "4":
            book_id = int(input("Book ID: "))
            member_id = int(input("Member ID: "))
            return_book(book_id, member_id)
        elif choice == "5":
            list_books()
        elif choice == "6":
            list_members()
        elif choice == "7":
            print("Exiting...")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    menu()
    conn.close()
