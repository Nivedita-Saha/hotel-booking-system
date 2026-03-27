"""
hotel_gui.py
============
Tkinter-based graphical interface for the Hotel Booking System.

Provides windows for:
- Room booking
- Reservation cancellation
- Room availability status

All business logic is delegated to hotel_cli.py.

Author : Nivedita Saha
Course : Systems Design – Keele University
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from hotel_cli import (
    ROOM_PRICES,
    RESERVATION_FILE,
    REFUND_RATE,
    DATE_FORMAT,
    load_room_data,
    load_reservations,
    save_reservations,
    calculate_price,
)

# ---------------------------------------------------------------------------
# Asset paths
# ---------------------------------------------------------------------------

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

BG_IMAGE_MAIN    = os.path.join(ASSETS_DIR, "IMG_0058.png")
BG_IMAGE_BOOKING = os.path.join(ASSETS_DIR, "IMG_0062.png")

ROOM_TYPES    = list(ROOM_PRICES.keys())
PEOPLE_CHOICES = ["1", "2", "3", "4"]
ROOM_ID_CHOICES = [str(i) for i in range(1, 13)]

ROOM_CAPACITY_HINT = (
    "Standard-Single → max 1 person\n"
    "Standard-Double / Deluxe-Double → max 2 people\n"
    "Family / Suite → max 3–4 people"
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_background(path: str) -> tk.PhotoImage | None:
    """Safely load a PNG background image.

    Args:
        path: Absolute path to the PNG file.

    Returns:
        PhotoImage object, or None if the file is missing.
    """
    if os.path.exists(path):
        return tk.PhotoImage(file=path)
    return None


def _set_background(parent: tk.Widget, image: tk.PhotoImage | None) -> None:
    """Place a background image label behind all other widgets.

    Args:
        parent: The window or frame to apply the background to.
        image:  PhotoImage to use, or None to skip.
    """
    if image:
        label = tk.Label(parent, image=image)
        label.place(relwidth=1, relheight=1)
        label.image = image  # prevent garbage collection


# ---------------------------------------------------------------------------
# Booking window
# ---------------------------------------------------------------------------

def open_booking_window(root: tk.Tk, reservations: list) -> None:
    """Open the room booking form in a new Toplevel window.

    Args:
        root:         The main application window.
        reservations: Shared reservation list (mutated on successful booking).
    """

    def on_submit() -> None:
        name             = name_entry.get().strip()
        num_people_str   = people_combo.get()
        check_in_str     = check_in_entry.get().strip()
        check_out_str    = check_out_entry.get().strip()
        room_id_str      = room_id_combo.get()
        room_type        = room_type_combo.get()

        # --- Validation ---
        if not all([name, num_people_str, check_in_str, check_out_str, room_id_str, room_type]):
            messagebox.showerror("Missing Fields", "Please fill in all fields.")
            return

        try:
            check_in  = datetime.strptime(check_in_str,  DATE_FORMAT)
            check_out = datetime.strptime(check_out_str, DATE_FORMAT)
        except ValueError:
            messagebox.showerror("Invalid Date", "Use YYYY-MM-DD format for dates.")
            return

        if check_out <= check_in:
            messagebox.showerror("Invalid Dates", "Check-out must be after check-in.")
            return

        num_nights = (check_out - check_in).days
        total_price = calculate_price(check_in, check_out, ROOM_PRICES[room_type])
        reference_number = len(reservations) + 1
        room_id = int(room_id_str)

        # --- Save reservation ---
        reservations.append({
            "Reference Number": str(reference_number),
            "Name":             name,
            "Room ID":          str(room_id),
            "Number of People": num_people_str,
            "Check-in Date":    check_in_str,
            "Check-out Date":   check_out_str,
            "Total Price":      str(total_price),
        })

        # Persist to CSV via hotel_cli helper
        _save_flat_reservations(reservations)

        booking_win.destroy()
        _open_receipt_window(
            root, reference_number, name, num_people_str,
            check_in, check_out, room_type, room_id, total_price,
        )

    booking_win = tk.Toplevel(root)
    booking_win.title("Room Booking")
    booking_win.geometry("520x480")
    booking_win.resizable(False, False)

    bg = _load_background(BG_IMAGE_BOOKING)
    _set_background(booking_win, bg)

    pad = {"padx": 14, "pady": 3}

    tk.Label(booking_win, text="Room Booking", font=("Georgia", 16, "bold"),
             bg="#ffffff").pack(pady=(12, 6))

    # Name
    tk.Label(booking_win, text="Full Name:", bg="#ffffff").pack(anchor="w", **pad)
    name_entry = tk.Entry(booking_win, width=38)
    name_entry.pack(anchor="w", **pad)

    # Number of people
    tk.Label(booking_win, text="Number of Guests:", bg="#ffffff").pack(anchor="w", **pad)
    people_combo = ttk.Combobox(booking_win, values=PEOPLE_CHOICES, width=10, state="readonly")
    people_combo.pack(anchor="w", **pad)

    # Check-in / out
    tk.Label(booking_win, text="Check-in Date (YYYY-MM-DD):", bg="#ffffff").pack(anchor="w", **pad)
    check_in_entry = tk.Entry(booking_win, width=20)
    check_in_entry.pack(anchor="w", **pad)

    tk.Label(booking_win, text="Check-out Date (YYYY-MM-DD):", bg="#ffffff").pack(anchor="w", **pad)
    check_out_entry = tk.Entry(booking_win, width=20)
    check_out_entry.pack(anchor="w", **pad)

    # Room ID
    tk.Label(booking_win, text="Room ID:", bg="#ffffff").pack(anchor="w", **pad)
    tk.Label(
        booking_win,
        text="(Check room availability via 'Room Status' on the main screen)",
        font=("Arial", 8, "italic"),
        fg="#555555",
        bg="#ffffff",
    ).pack(anchor="w", padx=14)
    room_id_combo = ttk.Combobox(booking_win, values=ROOM_ID_CHOICES, width=10, state="readonly")
    room_id_combo.pack(anchor="w", **pad)

    # Room type
    tk.Label(booking_win, text="Room Type:", bg="#ffffff").pack(anchor="w", **pad)
    tk.Label(
        booking_win,
        text=ROOM_CAPACITY_HINT,
        font=("Arial", 8, "italic"),
        fg="#555555",
        bg="#ffffff",
        justify="left",
    ).pack(anchor="w", padx=14)
    room_type_combo = ttk.Combobox(booking_win, values=ROOM_TYPES, width=22, state="readonly")
    room_type_combo.pack(anchor="w", **pad)

    # Submit
    tk.Button(
        booking_win,
        text="Confirm Booking",
        command=on_submit,
        bg="#2e6da4",
        fg="white",
        font=("Arial", 10, "bold"),
        padx=8,
        pady=4,
    ).pack(anchor="w", padx=14, pady=12)


# ---------------------------------------------------------------------------
# Receipt window
# ---------------------------------------------------------------------------

def _open_receipt_window(
    root: tk.Tk,
    reference: int,
    name: str,
    num_people: str,
    check_in: datetime,
    check_out: datetime,
    room_type: str,
    room_id: int,
    total_price: float,
) -> None:
    """Display a booking receipt in a new Toplevel window.

    Args:
        root:        Main application window.
        reference:   Unique booking reference number.
        name:        Guest name.
        num_people:  Number of guests as a string.
        check_in:    Check-in datetime.
        check_out:   Check-out datetime.
        room_type:   Type of room booked.
        room_id:     Specific room number.
        total_price: Total cost of the stay.
    """
    receipt_win = tk.Toplevel(root)
    receipt_win.title("Booking Receipt")
    receipt_win.geometry("380x320")
    receipt_win.resizable(False, False)
    receipt_win.configure(bg="#f5f5f5")

    tk.Label(
        receipt_win,
        text="Booking Confirmed ✓",
        font=("Georgia", 15, "bold"),
        bg="#f5f5f5",
        fg="#2e6da4",
    ).pack(pady=(14, 4))

    tk.Frame(receipt_win, bg="#cccccc", height=1).pack(fill="x", padx=16, pady=4)

    details = [
        ("Reference Number", str(reference)),
        ("Guest Name",       name),
        ("Guests",           num_people),
        ("Check-in",         check_in.strftime(DATE_FORMAT)),
        ("Check-out",        check_out.strftime(DATE_FORMAT)),
        ("Room Type",        room_type),
        ("Room ID",          str(room_id)),
        ("Total Price",      f"£{total_price:.2f}"),
    ]

    for label, value in details:
        row = tk.Frame(receipt_win, bg="#f5f5f5")
        row.pack(fill="x", padx=16, pady=1)
        tk.Label(row, text=f"{label}:", width=18, anchor="w",
                 font=("Arial", 9, "bold"), bg="#f5f5f5").pack(side="left")
        tk.Label(row, text=value, anchor="w",
                 font=("Arial", 9), bg="#f5f5f5").pack(side="left")

    tk.Frame(receipt_win, bg="#cccccc", height=1).pack(fill="x", padx=16, pady=8)
    tk.Button(receipt_win, text="Close", command=receipt_win.destroy,
              bg="#2e6da4", fg="white", padx=10).pack(pady=4)


# ---------------------------------------------------------------------------
# Cancellation window
# ---------------------------------------------------------------------------

def open_cancel_window(root: tk.Tk, reservations: list) -> None:
    """Open the cancellation form in a new Toplevel window.

    Args:
        root:         Main application window.
        reservations: Shared flat reservation list (mutated on cancellation).
    """

    def on_cancel() -> None:
        ref_str = ref_entry.get().strip()
        if not ref_str:
            messagebox.showerror("Missing Input", "Please enter a reference number.")
            return

        try:
            ref_number = int(ref_str)
        except ValueError:
            messagebox.showerror("Invalid Input", "Reference number must be a whole number.")
            return

        for i, res in enumerate(reservations):
            if int(res["Reference Number"]) == ref_number:
                refund = round(float(res["Total Price"]) * REFUND_RATE, 2)
                confirm = messagebox.askyesno(
                    "Confirm Cancellation",
                    f"Cancel booking for {res['Name']} (Room {res['Room ID']})?\n"
                    f"Refund amount: £{refund:.2f}",
                )
                if confirm:
                    reservations.pop(i)
                    _save_flat_reservations(reservations)
                    messagebox.showinfo(
                        "Cancelled",
                        f"Reservation #{ref_number} cancelled.\nRefund: £{refund:.2f}",
                    )
                    cancel_win.destroy()
                return

        messagebox.showerror("Not Found", f"No reservation found with reference #{ref_number}.")

    cancel_win = tk.Toplevel(root)
    cancel_win.title("Cancel Reservation")
    cancel_win.geometry("320x160")
    cancel_win.resizable(False, False)
    cancel_win.configure(bg="#f5f5f5")

    tk.Label(cancel_win, text="Cancel a Reservation",
             font=("Georgia", 13, "bold"), bg="#f5f5f5").pack(pady=(14, 8))

    tk.Label(cancel_win, text="Enter Reference Number:", bg="#f5f5f5").pack(anchor="w", padx=16)
    ref_entry = tk.Entry(cancel_win, width=20)
    ref_entry.pack(anchor="w", padx=16, pady=4)

    tk.Button(
        cancel_win,
        text="Cancel Reservation",
        command=on_cancel,
        bg="#c0392b",
        fg="white",
        font=("Arial", 10, "bold"),
        padx=8,
        pady=4,
    ).pack(anchor="w", padx=16, pady=8)


# ---------------------------------------------------------------------------
# Room status window
# ---------------------------------------------------------------------------

def display_room_status(reservations: list) -> None:
    """Show a messagebox listing available and booked rooms.

    Args:
        reservations: Current flat reservation list.
    """
    rooms = load_room_data()
    booked_ids = {int(r["Room ID"]) for r in reservations}

    available_lines = []
    booked_lines    = []

    for room_id, info in rooms.items():
        line = (
            f"  Room {room_id:>2} | {info['Room Type']:<20} | "
            f"£{info['Price']:.2f}/night | max {info['Max People']} guests"
        )
        if room_id in booked_ids:
            booked_lines.append(line)
        else:
            available_lines.append(line)

    msg = "── Available Rooms ──\n"
    msg += "\n".join(available_lines) if available_lines else "  (none)"
    msg += "\n\n── Booked Rooms ──\n"
    msg += "\n".join(booked_lines) if booked_lines else "  (none)"

    messagebox.showinfo("Room Status", msg)


# ---------------------------------------------------------------------------
# Flat-list CSV save helper (GUI uses a flat list, not the dict-keyed format)
# ---------------------------------------------------------------------------

def _save_flat_reservations(reservations: list) -> None:
    """Save a flat list of reservation dicts to the CSV file.

    Args:
        reservations: List of reservation dicts (each has RESERVATION_FIELDS keys).
    """
    import csv
    os.makedirs(os.path.dirname(RESERVATION_FILE), exist_ok=True)
    with open(RESERVATION_FILE, "w", newline="", encoding="utf-8") as f:
        from hotel_cli import RESERVATION_FIELDS
        writer = csv.DictWriter(f, fieldnames=RESERVATION_FIELDS)
        writer.writeheader()
        writer.writerows(reservations)


# ---------------------------------------------------------------------------
# Main application window
# ---------------------------------------------------------------------------

def build_main_window() -> None:
    """Create and run the main Tkinter application window."""
    root = tk.Tk()
    root.title("Hotel Booking System")
    root.geometry("900x600")
    root.resizable(False, False)

    # Background
    bg = _load_background(BG_IMAGE_MAIN)
    _set_background(root, bg)

    # Welcome header
    tk.Label(
        root,
        text="Welcome to Our Hotel",
        font=("Georgia", 28, "bold"),
        bg="#ffffff",
        fg="#2e3e4e",
        padx=20,
        pady=8,
    ).pack(pady=(40, 6))

    tk.Label(
        root,
        text="Your comfort, our priority.",
        font=("Georgia", 13, "italic"),
        bg="#ffffff",
        fg="#555555",
    ).pack(pady=(0, 30))

    # Load shared reservation list
    _, _ = load_reservations()   # ensure CSV exists / is valid
    reservations: list = []
    raw, _ = load_reservations()
    for res_list in raw.values():
        reservations.extend(res_list)

    # Action buttons
    btn_cfg = dict(font=("Arial", 11, "bold"), width=22, pady=6, cursor="hand2")

    tk.Button(
        root,
        text="🛏  Book a Room",
        bg="#2e6da4",
        fg="white",
        command=lambda: open_booking_window(root, reservations),
        **btn_cfg,
    ).pack(pady=6)

    tk.Button(
        root,
        text="❌  Cancel Reservation",
        bg="#c0392b",
        fg="white",
        command=lambda: open_cancel_window(root, reservations),
        **btn_cfg,
    ).pack(pady=6)

    tk.Button(
        root,
        text="📋  Check Room Status",
        bg="#27ae60",
        fg="white",
        command=lambda: display_room_status(reservations),
        **btn_cfg,
    ).pack(pady=6)

    tk.Button(
        root,
        text="🚪  Quit",
        bg="#7f8c8d",
        fg="white",
        command=root.destroy,
        **btn_cfg,
    ).pack(pady=6)

    # Top menu bar
    menu_bar   = tk.Menu(root)
    app_menu   = tk.Menu(menu_bar, tearoff=0)
    app_menu.add_command(label="Book a Room",        command=lambda: open_booking_window(root, reservations))
    app_menu.add_command(label="Cancel Reservation", command=lambda: open_cancel_window(root, reservations))
    app_menu.add_command(label="Room Status",        command=lambda: display_room_status(reservations))
    app_menu.add_separator()
    app_menu.add_command(label="Quit",               command=root.destroy)
    menu_bar.add_cascade(label="Menu", menu=app_menu)
    root.config(menu=menu_bar)

    root.mainloop()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    build_main_window()
