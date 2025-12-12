# ===============================================
# MOVIE TICKET BOOKING SYSTEM (Single File - Fixed & Improved)
# Works even if you have no MySQL password (most common case)
# ===============================================

import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime


def connect():
    """Connect to MySQL with fallback options"""
    try:
        # First try with empty password (most common for local XAMPP/WAMP/MySQL)
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Empty password - change only if you set one
            database="movie_ticket",
            autocommit=True
        )
        return connection
    except Error as e:
        if "Access denied" in str(e):
            print("Access denied. Trying without specifying database...")
        else:
            print(f"Connection error: {e}")

    # Second try: connect without database, then create it
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("CREATE DATABASE IF NOT EXISTS movie_ticket")
            cursor.execute("USE movie_ticket")
            create_tables(cursor)
            connection.commit()
            print("Database 'movie_ticket' ready!")
            return connection
    except Error as e2:
        print(f"Final connection failed: {e2}")
        return None


def create_tables(cursor):
    """Create tables if they don't exist"""
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS movies
                   (
                       movie_id
                       INT
                       AUTO_INCREMENT
                       PRIMARY
                       KEY,
                       title
                       VARCHAR
                   (
                       100
                   ) NOT NULL,
                       genre VARCHAR
                   (
                       50
                   ),
                       show_time VARCHAR
                   (
                       50
                   ),
                       available_seats INT NOT NULL
                       )
                   """)

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS bookings
                   (
                       booking_id
                       INT
                       AUTO_INCREMENT
                       PRIMARY
                       KEY,
                       movie_id
                       INT,
                       seats_booked
                       INT
                       NOT
                       NULL,
                       booking_time
                       TIMESTAMP
                       DEFAULT
                       CURRENT_TIMESTAMP,
                       FOREIGN
                       KEY
                   (
                       movie_id
                   ) REFERENCES movies
                   (
                       movie_id
                   ) ON DELETE CASCADE
                       )
                   """)


# ---------------- Add Movie ----------------
def add_movie():
    print("\n=== Add New Movie ===")
    title = input("Movie Title: ").strip()
    genre = input("Genre: ").strip()
    show = input("Show Time (e.g. 2025-12-25 07:30 PM): ").strip()
    try:
        seats = int(input("Total Seats: "))
        if seats <= 0:
            print("Seats must be positive!\n")
            return
    except:
        print("Invalid number of seats.\n")
        return

    con = connect()
    if not con:
        return
    try:
        cur = con.cursor()
        cur.execute("INSERT INTO movies (title, genre, show_time, available_seats) VALUES (%s, %s, %s, %s)",
                    (title, genre, show, seats))
        con.commit()
        print(f"Movie '{title}' added successfully!\n")
    except Error as e:
        print(f"Error: {e}\n")
    finally:
        cur.close()
        con.close()


# ---------------- View Movies ----------------
def view_movies():
    con = connect()
    if not con:
        return
    try:
        cur = con.cursor()
        cur.execute("SELECT * FROM movies ORDER BY movie_id")
        rows = cur.fetchall()

        if not rows:
            print("No movies available yet.\n")
            return

        print("\n" + "=" * 85)
        print(f"{'ID':<4} {'Title':<25} {'Genre':<12} {'Show Time':<20} {'Seats Left':<10}")
        print("=" * 85)
        for row in rows:
            print(f"{row[0]:<4} {row[1]:<25} {row[2]:<12} {row[3]:<20} {row[4]:<10}")
        print("=" * 85 + "\n")
    except Error as e:
        print(f"Error: {e}\n")
    finally:
        cur.close()
        con.close()


# ---------------- Book Ticket ----------------
def book_ticket():
    view_movies()
    try:
        movie_id = int(input("Enter Movie ID to book: "))
        seats_needed = int(input("How many seats?: "))
        if seats_needed <= 0:
            print("Invalid number.\n")
            return
    except:
        print("Please enter valid numbers.\n")
        return

    con = connect()
    if not con:
        return
    try:
        cur = con.cursor()
        cur.execute("SELECT title, available_seats FROM movies WHERE movie_id = %s", (movie_id,))
        movie = cur.fetchone()

        if not movie:
            print("Movie not found!\n")
            return

        title, available = movie
        if seats_needed > available:
            print(f"Sorry! Only {available} seats left for '{title}'.\n")
            return

        cur.execute("INSERT INTO bookings (movie_id, seats_booked) VALUES (%s, %s)", (movie_id, seats_needed))
        cur.execute("UPDATE movies SET available_seats = available_seats - %s WHERE movie_id = %s",
                    (seats_needed, movie_id))
        con.commit()
        print(f"SUCCESS! {seats_needed} ticket(s) booked for '{title}'!\n")
    except Error as e:
        print(f"Booking failed: {e}\n")
    finally:
        cur.close()
        con.close()


# ---------------- View Bookings ----------------
def view_bookings():
    con = connect()
    if not con:
        return
    try:
        cur = con.cursor()
        cur.execute("""
                    SELECT b.booking_id, m.title, b.seats_booked, b.booking_time
                    FROM bookings b
                             JOIN movies m ON b.movie_id = m.movie_id
                    ORDER BY b.booking_time DESC
                    """)
        rows = cur.fetchall()

        if not rows:
            print("No bookings yet.\n")
            return

        print("\n" + "=" * 70)
        print(f"{'Booking ID':<12} {'Movie':<25} {'Seats':<8} {'Booked On'}")
        print("=" * 70)
        for row in rows:
            print(f"{row[0]:<12} {row[1]:<25} {row[2]:<8} {row[3]}")
        print("=" * 70 + "\n")
    except Error as e:
        print(f"Error: {e}\n")
    finally:
        cur.close()
        con.close()


# ---------------- Cancel Ticket ----------------
def cancel_ticket():
    view_bookings()
    try:
        booking_id = int(input("Enter Booking ID to cancel: "))
    except:
        print("Invalid ID.\n")
        return

    con = connect()
    if not con:
        return
    try:
        cur = con.cursor()
        cur.execute("SELECT movie_id, seats_booked FROM bookings WHERE booking_id = %s", (booking_id,))
        booking = cur.fetchone()

        if not booking:
            print("Booking ID not found!\n")
            return

        movie_id, seats = booking
        cur.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
        cur.execute("UPDATE movies SET available_seats = available_seats + %s WHERE movie_id = %s",
                    (seats, movie_id))
        con.commit()
        print(f"Booking {booking_id} cancelled. {seats} seat(s) restored.\n")
    except Error as e:
        print(f"Cancellation failed: {e}\n")
    finally:
        cur.close()
        con.close()


# ---------------- Main Menu ----------------
def main():
    print("Movie Ticket Booking System")
    print("Database initializing...")

    # Test connection once at start
    test_con = connect()
    if test_con:
        test_con.close()
        print("Connected to MySQL successfully!\n")
    else:
        print("Cannot connect to MySQL. Please start XAMPP/WAMP or MySQL service.")
        return

    while True:
        print("""
1. Add Movie          (Admin)
2. View All Movies
3. Book Ticket
4. View Bookings
5. Cancel Ticket
6. Exit
        """)
        choice = input("Choose option (1-6): ").strip()

        if choice == "1":
            add_movie()
        elif choice == "2":
            view_movies()
        elif choice == "3":
            book_ticket()
        elif choice == "4":
            view_bookings()
        elif choice == "5":
            cancel_ticket()
        elif choice == "6":
            print("Thank you! See you at the movies!")
            break
        else:
            print("Invalid choice. Try again.\n")


# ===============================================
# RUN THE PROGRAM
# ===============================================
if __name__ == "__main__":
    main()