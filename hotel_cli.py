"""
hotel_cli.py
============
Text-based (CLI) booking engine for the Hotel Booking System.

Responsibilities:
- Loading and saving room / reservation data from CSV files
- Core business logic: availability checks, price calculation, booking, cancellation
- A simple interactive menu for running the system from the terminal

Author : Nivedita Saha
Course : Systems Design – Keele University
"""

import csv
import os
from datetime import datetime
from typing import Optional

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

ROOM_FILE        = os.path.join(DATA_DIR, "hotel_room.csv")
RESERVATION_FILE = os.path.join(DATA_DIR, "reservations_hotel.csv")

DATE_FORMAT = "%Y-%m-%d"

REFUND_RATE = 0.70  # 70 % refund on cancellation

# Price per night (£) keyed by room type
ROOM_PRICES: dict[str, float] = {
    "Standard-Single": 30.0,
    "Standard-Double": 35.0,
    "Deluxe-Double":   50.0,
    "Family":          60.0,
    "Suite":           75.0,
}

RESERVATION_FIELDS = [
    "Reference Number",
    "Name",
    "Room ID",
    "Number of People",
    "Check-in Date",
    "Check-out Date",
    "Total Price",
]


# ---------------------------------------------------------------------------
# Date helpers
# ---------------------------------------------------------------------------

def parse_date(date_str: str) -> datetime:
    """Parse a date string in YYYY-MM-DD format and return a datetime object.

    Args:
        date_str: Date string to parse.

    Returns:
        Corresponding datetime object.

    Raises:
        ValueError: If the string does not match the expected format.
    """
    return datetime.strptime(date_str, DATE_FORMAT)


# ---------------------------------------------------------------------------
# CSV I/O
# ---------------------------------------------------------------------------

def load_room_data() -> dict[int, dict]:
    """Load room catalogue from hotel_room.csv.

    Returns:
        Dictionary mapping Room ID (int) to a dict with keys:
        'Room Type', 'Max People', 'Price'.

    Raises:
        FileNotFoundError: If hotel_room.csv cannot be located.
    """
    rooms: dict[int, dict] = {}
    with open(ROOM_FILE, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            room_id = int(row["Room ID"])
            rooms[room_id] = {
                "Room Type":  row["Room Type"],
                "Max People": int(row["Max People"]),
                "Price":      float(row["Price"]),
            }
    return rooms


def load_reservations() -> tuple[dict[int, list], int]:
    """Load existing reservations from reservations_hotel.csv.

    Returns:
        A tuple of:
        - reservations dict mapping Room ID (int) → list of reservation dicts
        - next available reference number (int)
    """
    reservations: dict[int, list] = {}
    reference_counter = 1

    if not os.path.exists(RESERVATION_FILE):
        return reservations, reference_counter

    try:
        with open(RESERVATION_FILE, newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                room_id = int(row["Room ID"])
                reservations.setdefault(room_id, []).append(row)

        if reservations:
            all_refs = [
                int(res["Reference Number"])
                for res_list in reservations.values()
                for res in res_list
            ]
            reference_counter = max(all_refs) + 1

    except FileNotFoundError:
        print("Reservations file not found – starting fresh.")
    except ValueError as exc:
        print(f"Warning: could not parse reservations file – {exc}")

    return reservations, reference_counter


def save_reservations(reservations: dict[int, list]) -> None:
    """Persist all reservations back to reservations_hotel.csv.

    Args:
        reservations: Dictionary mapping Room ID → list of reservation dicts.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(RESERVATION_FILE, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=RESERVATION_FIELDS)
        writer.writeheader()
        for res_list in reservations.values():
            for res in res_list:
                writer.writerow(res)


# ---------------------------------------------------------------------------
# Business logic
# ---------------------------------------------------------------------------

def calculate_price(check_in: datetime, check_out: datetime, price_per_night: float) -> float:
    """Calculate the total cost for a stay.

    Args:
        check_in:        Check-in date.
        check_out:       Check-out date.
        price_per_night: Nightly rate in £.

    Returns:
        Total price as a float.
    """
    num_nights = (check_out - check_in).days
    return round(num_nights * price_per_night, 2)


def find_available_rooms(
    rooms: dict[int, dict],
    reservations: dict[int, list],
    check_in: datetime,
    check_out: datetime,
    num_people: int,
    room_type: str,
) -> list[int]:
    """Find rooms that match guest requirements and have no date conflicts.

    Args:
        rooms:        Full room catalogue.
        reservations: Existing reservations keyed by Room ID.
        check_in:     Requested check-in date.
        check_out:    Requested check-out date.
        num_people:   Number of guests.
        room_type:    Desired room type.

    Returns:
        List of available Room IDs.
    """
    available: list[int] = []

    for room_id, info in rooms.items():
        if info["Max People"] < num_people or info["Room Type"] != room_type:
            continue

        bookings = reservations.get(room_id, [])
        no_conflict = all(
            parse_date(b["Check-out Date"]) <= check_in
            or parse_date(b["Check-in Date"]) >= check_out
            for b in bookings
        )
        if no_conflict:
            available.append(room_id)

    return available


# ---------------------------------------------------------------------------
# CLI operations
# ---------------------------------------------------------------------------

def book_room(
    rooms: dict[int, dict],
    reservations: dict[int, list],
    reference_counter: int,
) -> int:
    """Interactively collect booking details from the user and confirm a room.

    Args:
        rooms:             Room catalogue.
        reservations:      Existing reservations (mutated in-place on success).
        reference_counter: Next reference number to assign.

    Returns:
        Updated reference counter (incremented on successful booking).
    """
    print("\n--- Book a Room ---")
    name       = input("Enter your name: ").strip()
    num_people = int(input("Enter number of guests: "))

    check_in_str  = input("Check-in date  (YYYY-MM-DD): ").strip()
    check_out_str = input("Check-out date (YYYY-MM-DD): ").strip()

    try:
        check_in  = parse_date(check_in_str)
        check_out = parse_date(check_out_str)
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        return reference_counter

    if check_out <= check_in:
        print("Check-out date must be after check-in date.")
        return reference_counter

    print("\nAvailable room types:", ", ".join(ROOM_PRICES.keys()))
    room_type = input("Enter room type: ").strip()

    if room_type not in ROOM_PRICES:
        print("Invalid room type.")
        return reference_counter

    available = find_available_rooms(
        rooms, reservations, check_in, check_out, num_people, room_type
    )

    if not available:
        print("No rooms available matching your criteria.")
        return reference_counter

    print("\nAvailable rooms:")
    for rid in available:
        info = rooms[rid]
        print(f"  Room {rid:>2} | {info['Room Type']:<20} | £{info['Price']:.2f}/night")

    try:
        room_choice = int(input("Enter Room ID to book: "))
    except ValueError:
        print("Invalid input.")
        return reference_counter

    if room_choice not in available:
        print("Room ID not in available list.")
        return reference_counter

    total_price = calculate_price(check_in, check_out, rooms[room_choice]["Price"])

    reservation = {
        "Reference Number": str(reference_counter),
        "Name":             name,
        "Room ID":          str(room_choice),
        "Number of People": str(num_people),
        "Check-in Date":    check_in_str,
        "Check-out Date":   check_out_str,
        "Total Price":      str(total_price),
    }

    reservations.setdefault(room_choice, []).append(reservation)

    print("\n✓ Booking confirmed!")
    print(f"  Reference Number : {reference_counter}")
    print(f"  Name             : {name}")
    print(f"  Room ID          : {room_choice} ({room_type})")
    print(f"  Check-in         : {check_in_str}")
    print(f"  Check-out        : {check_out_str}")
    print(f"  Total Price      : £{total_price:.2f}")

    return reference_counter + 1


def cancel_reservation(reservations: dict[int, list]) -> None:
    """Interactively cancel a reservation and display the refund amount.

    Args:
        reservations: Existing reservations (mutated in-place on success).
    """
    print("\n--- Cancel a Reservation ---")
    try:
        ref_number = int(input("Enter your reference number: "))
    except ValueError:
        print("Invalid reference number.")
        return

    for room_id, bookings in reservations.items():
        for booking in bookings:
            if int(booking["Reference Number"]) == ref_number:
                print("\nReservation found:")
                for key, value in booking.items():
                    print(f"  {key}: {value}")

                confirm = input("\nConfirm cancellation? (yes/no): ").strip().lower()
                if confirm == "yes":
                    refund = round(float(booking["Total Price"]) * REFUND_RATE, 2)
                    bookings.remove(booking)
                    print(f"✓ Cancellation confirmed. Refund amount: £{refund:.2f}")
                else:
                    print("Cancellation aborted.")
                return

    print("Reservation not found.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the CLI hotel booking system."""
    print("=" * 40)
    print("   Welcome to the Hotel Booking System")
    print("=" * 40)

    rooms, reference_counter = load_room_data(), 1
    reservations, reference_counter = load_reservations()

    menu = {
        "1": "Book a room",
        "2": "Cancel a reservation",
        "3": "Save and quit",
    }

    while True:
        print("\nMenu:")
        for key, label in menu.items():
            print(f"  {key}. {label}")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            reference_counter = book_room(rooms, reservations, reference_counter)
            save_reservations(reservations)
        elif choice == "2":
            cancel_reservation(reservations)
            save_reservations(reservations)
        elif choice == "3":
            save_reservations(reservations)
            print("Reservations saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
