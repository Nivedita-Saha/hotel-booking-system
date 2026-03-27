# 🏨 Hotel Booking System

A Python desktop application for managing hotel room bookings, cancellations, and room availability. Built with **Tkinter** (GUI) and a **CSV-backed booking engine** (CLI).

Developed as a Systems Design coursework project at **Keele University**.

---

## ✨ Features

| Feature | GUI (`hotel_gui.py`) | CLI (`hotel_cli.py`) |
|---|---|---|
| Book a room | ✅ | ✅ |
| Cancel a reservation (70 % refund) | ✅ | ✅ |
| View room availability | ✅ | — |
| Persistent CSV storage | ✅ | ✅ |
| Date validation | ✅ | ✅ |

---

## 🗂️ Project Structure

```
KeeleProject/
├── hotel_gui.py              # Tkinter GUI application (main entry point)
├── hotel_cli.py              # CLI booking engine & business logic
├── data/
│   ├── hotel_room.csv        # Room catalogue (static)
│   └── reservations_hotel.csv# Reservations (updated at runtime)
├── assets/
│   ├── IMG_0058.png          # Main window background
│   └── IMG_0062.png          # Booking window background
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python **3.10 or later**
- No third-party packages required — uses the Python standard library only

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Nivedita-Saha/KeeleProject.git
cd KeeleProject

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### Run the GUI application

```bash
python hotel_gui.py
```

### Run the CLI application

```bash
python hotel_cli.py
```

---

## 🛏️ Room Types & Pricing

| Room Type | Max Guests | Price / Night |
|---|---|---|
| Standard-Single | 1 | £30 |
| Standard-Double | 2 | £35 |
| Deluxe-Double | 2 | £50 |
| Family | 4 | £60 |
| Suite | 4 | £75 |

---

## 📋 How to Use (GUI)

1. Launch `hotel_gui.py`
2. Click **Book a Room** → fill in the form → click **Confirm Booking**
3. A receipt window will display your reference number and total price
4. To cancel, click **Cancel Reservation** and enter your reference number
5. Click **Check Room Status** to see which rooms are available or booked

---

## 📁 Data Files

| File | Description |
|---|---|
| `data/hotel_room.csv` | Static room catalogue — Room ID, type, max guests, price |
| `data/reservations_hotel.csv` | Created/updated at runtime — stores all bookings |

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **Tkinter** — GUI framework (standard library)
- **csv** — data persistence (standard library)
- **datetime** — date parsing and validation (standard library)

---

## 👩‍💻 Author

**Nivedita Saha**  
MSc Artificial Intelligence & Data Science — Keele University  
[nivsaha.com](https://nivsaha.com) · [GitHub](https://github.com/Nivedita-Saha)
