"""
Library System - CSE 310 SQL Relational Databases

"""

import sqlite3
from sqlite3 import Error

# DATABASE CONNECTION
def create_connection(db_file: str):
    """
    Create a connection to a SQLite database.
    
    Establishes a connection to a SQLite database file. If the file does not exist,
    it will be created automatically.
    
    Args:
        db_file (str): Path to the SQLite database file
    
    Returns:
        sqlite3.Connection: Database connection object, or None if connection fails
    
    Example:
        conn = create_connection('library.db')
    """
    conn = None
    try:
        conn = sqlite3.connect(db_file)
        print(f"[INFO] Connected to database: {db_file}")
    except Error as e:
        print(f"[ERROR] Cannot connect: {e}")
    return conn


# CREATE TABLES
def create_tables(conn: sqlite3.Connection) -> None:
    """
    Create all tables for the Library System.
    
    Creates five tables if they do not already exist:
    - Authors: Stores author information
    - Books: Stores book details and availability
    - Members: Stores library member information
    - Loans: Stores book loan transactions
    - BookAuthors: Junction table for many-to-many relationship between books and authors
    
    Args:
        conn (sqlite3.Connection): Active database connection
    
    Returns:
        None
    """
    sql_create_authors = """
    CREATE TABLE IF NOT EXISTS Authors (
        author_id      INTEGER PRIMARY KEY,
        first_name     TEXT NOT NULL,
        last_name      TEXT NOT NULL
    );
    """

    sql_create_books = """
    CREATE TABLE IF NOT EXISTS Books (
        book_id            INTEGER PRIMARY KEY,
        title              TEXT NOT NULL,
        publication_year   INTEGER,
        isbn               TEXT UNIQUE,
        available_copies   INTEGER NOT NULL CHECK (available_copies >= 0)
    );
    """

    sql_create_members = """
    CREATE TABLE IF NOT EXISTS Members (
        member_id   INTEGER PRIMARY KEY,
        first_name  TEXT NOT NULL,
        last_name   TEXT NOT NULL,
        email       TEXT NOT NULL UNIQUE,
        join_date   TEXT NOT NULL
    );
    """

    sql_create_loans = """
    CREATE TABLE IF NOT EXISTS Loans (
        loan_id      INTEGER PRIMARY KEY,
        book_id      INTEGER NOT NULL,
        member_id    INTEGER NOT NULL,
        loan_date    TEXT NOT NULL,
        due_date     TEXT NOT NULL,
        return_date  TEXT,
        status       TEXT NOT NULL CHECK (status IN ('loaned', 'returned', 'late')),
        FOREIGN KEY (book_id) REFERENCES Books (book_id),
        FOREIGN KEY (member_id) REFERENCES Members (member_id)
    );
    """

    sql_create_bookauthors = """
    CREATE TABLE IF NOT EXISTS BookAuthors (
        book_id    INTEGER NOT NULL,
        author_id  INTEGER NOT NULL,
        PRIMARY KEY (book_id, author_id),
        FOREIGN KEY (book_id) REFERENCES Books (book_id),
        FOREIGN KEY (author_id) REFERENCES Authors (author_id)
    );
    """

    try:
        cursor = conn.cursor()
        cursor.execute(sql_create_authors)
        cursor.execute(sql_create_books)
        cursor.execute(sql_create_members)
        cursor.execute(sql_create_loans)
        cursor.execute(sql_create_bookauthors)
        conn.commit()
        print("[INFO] Tables created (or already exist).")
    except Error as e:
        print(f"[ERROR] Failed to create tables: {e}")


# INSERT SAMPLE DATA
def insert_sample_data(conn: sqlite3.Connection) -> None:
    """
    Insert sample data using INSERT OR IGNORE so the program can be executed multiple times.
    
    Populates the database with initial sample data including:
    - 3 authors (Orwell, Rowling, Garcia Marquez)
    - 4 books with publication years and ISBNs
    - 3 library members with email addresses
    - Author-book relationships
    - 4 loan records with various statuses
    
    Args:
        conn (sqlite3.Connection): Active database connection
    
    Returns:
        None
    """
    cursor = conn.cursor()

    # Authors
    authors_data = [
        (1, "George", "Orwell"),
        (2, "J.K.", "Rowling"),
        (3, "Gabriel", "Garcia Marquez")
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO Authors (author_id, first_name, last_name) VALUES (?, ?, ?);",
        authors_data
    )

    # Books
    books_data = [
        (1, "1984", 1949, "9780451524935", 3),
        (2, "Harry Potter and the Philosopher's Stone", 1997, "9780747532699", 5),
        (3, "Harry Potter and the Chamber of Secrets", 1998, "9780747538493", 4),
        (4, "Cien años de soledad", 1967, "9780307474728", 2)
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO Books (book_id, title, publication_year, isbn, available_copies) VALUES (?, ?, ?, ?, ?);",
        books_data
    )

    # Members
    members_data = [
        (1, "Ana", "Lopez", "ana.lopez@example.com", "2024-01-10"),
        (2, "Carlos", "Perez", "carlos.perez@example.com", "2024-02-05"),
        (3, "Maria", "Gomez", "maria.gomez@example.com", "2024-03-12")
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO Members (member_id, first_name, last_name, email, join_date) VALUES (?, ?, ?, ?, ?);",
        members_data
    )

    # BookAuthors
    bookauthors_data = [
        (1, 1),
        (2, 2),
        (3, 2),
        (4, 3)
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO BookAuthors (book_id, author_id) VALUES (?, ?);",
        bookauthors_data
    )

    # Loans
    loans_data = [
        (1, 1, 1, "2024-03-01", "2024-03-15", None, "loaned"),
        (2, 2, 1, "2024-03-05", "2024-03-20", "2024-03-18", "returned"),
        (3, 3, 2, "2024-03-10", "2024-03-25", None, "loaned"),
        (4, 4, 3, "2024-02-15", "2024-02-28", None, "late")
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO Loans (loan_id, book_id, member_id, loan_date, due_date, return_date, status) VALUES (?, ?, ?, ?, ?, ?, ?);",
        loans_data
    )

    conn.commit()
    print("[INFO] Sample data inserted (or already existed).")


# BASIC SELECT
def list_all_books(conn: sqlite3.Connection) -> None:
    """
    Print all books in the library.
    
    Retrieves and displays all books from the database in a formatted table.
    Shows book ID, title, publication year, and available copies.
    
    Args:
        conn (sqlite3.Connection): Active database connection
    
    Returns:
        None
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT book_id, title, publication_year, available_copies
        FROM Books
        ORDER BY title;
    """)

    rows = cursor.fetchall()

    print("\n=== BOOKS IN LIBRARY ===")
    for book_id, title, year, copies in rows:
        print(f"ID: {book_id} | Title: {title} | Year: {year} | Available: {copies}")
    print("========================\n")


# UPDATE
def update_book_copies(conn: sqlite3.Connection, book_id: int, new_copies: int) -> None:
    """
    Update available copies of a book.
    
    Modifies the quantity of available copies for a specific book in the database.
    This is used when books are loaned out or returned.
    
    Args:
        conn (sqlite3.Connection): Active database connection
        book_id (int): ID of the book to update
        new_copies (int): New number of available copies
    
    Returns:
        None
    """
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Books SET available_copies = ? WHERE book_id = ?;",
        (new_copies, book_id)
    )
    conn.commit()
    print(f"[INFO] Book {book_id} updated to {new_copies} copies.")


# DELETE
def delete_member(conn: sqlite3.Connection, member_id: int) -> None:
    """
    Delete a member from the database.
    
    Removes a library member record. Note: This only works if there are no foreign key
    constraints preventing deletion (e.g., active loans or outstanding fees).
    
    Args:
        conn (sqlite3.Connection): Active database connection
        member_id (int): ID of the member to delete
    
    Returns:
        None
    """
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Members WHERE member_id = ?;", (member_id,))
    conn.commit()
    print(f"[INFO] Member {member_id} deleted (if existed).")


# JOIN OPERATION
def list_books_with_authors(conn: sqlite3.Connection) -> None:
    """
    Demonstrates JOIN between Books, Authors, and BookAuthors.
    
    Displays a formatted list of books paired with their corresponding authors.
    Demonstrates SQL JOIN operations across multiple related tables.
    
    Args:
        conn (sqlite3.Connection): Active database connection
    
    Returns:
        None
    """
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT Books.title, 
               Authors.first_name || ' ' || Authors.last_name AS author
        FROM Books
        JOIN BookAuthors ON Books.book_id = BookAuthors.book_id
        JOIN Authors ON BookAuthors.author_id = Authors.author_id
        ORDER BY Books.title;
        """
    )
    rows = cursor.fetchall()

    print("\n=== BOOKS WITH AUTHORS (JOIN) ===")
    for title, author in rows:
        print(f"{title} --> {author}")
    print("=================================\n")


# AGGREGATE FUNCTIONS
def count_books_per_author(conn: sqlite3.Connection) -> None:
    """
    Demonstrates COUNT() and GROUP BY.
    
    Displays the total number of books written by each author.
    Demonstrates SQL aggregate functions and GROUP BY clause.
    
    Args:
        conn (sqlite3.Connection): Active database connection
    
    Returns:
        None
    """
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 
            Authors.first_name || ' ' || Authors.last_name AS author,
            COUNT(BookAuthors.book_id) AS total_books
        FROM Authors
        LEFT JOIN BookAuthors ON Authors.author_id = BookAuthors.author_id
        GROUP BY Authors.author_id
        ORDER BY total_books DESC;
        """
    )
    rows = cursor.fetchall()

    print("\n=== BOOK COUNT PER AUTHOR ===")
    for author, total in rows:
        print(f"{author}: {total} book(s)")
    print("================================\n")


# DATE FILTERING
def list_loans_in_date_range(conn: sqlite3.Connection, start_date: str, end_date: str) -> None:
    """
    Demonstrates filtering loans by a date range.
    
    Displays all loans that occurred within a specified date range.
    Demonstrates the BETWEEN clause for date filtering in SQL queries.
    
    Args:
        conn (sqlite3.Connection): Active database connection
        start_date (str): Start date in format YYYY-MM-DD
        end_date (str): End date in format YYYY-MM-DD
    
    Returns:
        None
    """
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT loan_id, book_id, member_id, loan_date
        FROM Loans
        WHERE loan_date BETWEEN ? AND ?
        ORDER BY loan_date;
        """,
        (start_date, end_date)
    )
    rows = cursor.fetchall()

    print(f"\n=== LOANS BETWEEN {start_date} AND {end_date} ===")
    for loan_id, book_id, member_id, date in rows:
        print(f"Loan {loan_id}: Book {book_id}, Member {member_id}, Date {date}")
    print("================================================\n")


# INSERT NEW BOOK (USER INPUT)
def add_new_book(conn: sqlite3.Connection):
    """
    Allows the user to insert a new book into the database.
    
    Prompts the user for book information and inserts it into the database.
    Required fields: book ID, title, publication year, ISBN, and available copies.
    
    Args:
        conn (sqlite3.Connection): Active database connection
    
    Returns:
        None
    """
    cursor = conn.cursor()

    print("\nEnter NEW BOOK details:")
    book_id = int(input("Book ID: "))
    title = input("Title: ")
    year = int(input("Publication Year: "))
    isbn = input("ISBN: ")
    copies = int(input("Available Copies: "))

    cursor.execute(
        """
        INSERT INTO Books (book_id, title, publication_year, isbn, available_copies)
        VALUES (?, ?, ?, ?, ?);
        """,
        (book_id, title, year, isbn, copies)
    )
    conn.commit()

    print(f"[INFO] Book '{title}' added successfully!")


# MENU DISPLAY
def show_menu():
    """
    Displays the main menu.
    
    Prints the main menu with all available options for the user.
    Options include: viewing books, adding books, updating copies, deleting members,
    viewing relationships, filtering by date range, and exiting.
    
    Returns:
        None
    """
    print("\n===== LIBRARY SYSTEM MENU =====")
    print("1. List all books")
    print("2. Add a new book")
    print("3. Update available copies of a book")
    print("4. Delete a member")
    print("5. Show books with authors (JOIN demo)")
    print("6. Show book count per author (AGGREGATE demo)")
    print("7. Show loans in date range")
    print("0. Exit")
    print("================================")


# MAIN PROGRAM LOOP
def main():
    """
    Main program entry point for the Library System.
    
    Manages database connection, initializes tables and sample data,
    and runs an interactive loop allowing users to perform various operations:
    - List and add books
    - Update book availability
    - Manage library members
    - View book-author relationships
    - Filter and analyze loan data
    
    Returns:
        None
    """
    database_path = "library.db"
    conn = create_connection(database_path)

    if not conn:
        print("[ERROR] Could not connect to database.")
        return

    create_tables(conn)
    insert_sample_data(conn)

    while True:
        show_menu()
        choice = input("Choose an option: ")

        if choice == "1":
            list_all_books(conn)

        elif choice == "2":
            add_new_book(conn)

        elif choice == "3":
            book_id = int(input("Book ID to update: "))
            new_copies = int(input("New number of copies: "))
            update_book_copies(conn, book_id, new_copies)

        elif choice == "4":
            member_id = int(input("Member ID to delete: "))
            delete_member(conn, member_id)

        elif choice == "5":
            list_books_with_authors(conn)

        elif choice == "6":
            count_books_per_author(conn)

        elif choice == "7":
            start = input("Start date (YYYY-MM-DD): ")
            end = input("End date (YYYY-MM-DD): ")
            list_loans_in_date_range(conn, start, end)

        elif choice == "0":
            print("Exiting program...")
            break

        else:
            print("Invalid option. Please try again.")

    conn.close()
    print("[INFO] Connection closed.")


if __name__ == "__main__":
    main()
