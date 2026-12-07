"""
Rainwater Harvesting Calculator
Technology: Python + Tkinter + SQLite
Run: python main.py
No third-party packages required.
"""

import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = "rainwater_history.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                roof_area REAL NOT NULL,
                rainfall REAL NOT NULL,
                runoff_coefficient REAL NOT NULL,
                harvest_liters REAL NOT NULL
            )
        """)


def calculate_harvest(roof_area, rainfall_mm, runoff_coefficient):
    # 1 mm of rain over 1 square metre = 1 litre of water.
    return roof_area * rainfall_mm * runoff_coefficient


class RainwaterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RainWatch | Rainwater Harvesting Calculator")
        self.root.geometry("940x700")
        self.root.minsize(820, 620)
        self.root.configure(bg="#eef5f2")
        self.result_liters = None

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        self.build_ui()
        self.load_history()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#0abaf4", height=112)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="💧 RainWatch", bg="#0abaf4", fg="white",
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", padx=28, pady=(18, 0))
        tk.Label(
            header, text="RAINWATER HARVESTING CALCULATOR",
            bg="#123d35", fg="#bde8d8", font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=31, pady=(2, 0))

        main = tk.Frame(self.root, bg="#eef5f2")
        main.pack(fill="both", expand=True, padx=24, pady=20)

        left = tk.Frame(main, bg="white", highlightbackground="#d5e5df",
                        highlightthickness=1)
        left.pack(side="left", fill="y", padx=(0, 16))
        left.configure(width=360)
        left.pack_propagate(False)

        tk.Label(left, text="Calculate your harvest", bg="white", fg="#173f36",
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=22, pady=(22, 5))
        tk.Label(left, text="Enter your roof and rainfall details below.",
                 bg="white", fg="#657a73", font=("Segoe UI", 9)).pack(anchor="w", padx=22)

        self.roof_var = tk.StringVar()
        self.rain_var = tk.StringVar()
        self.coeff_var = tk.StringVar(value="0.80")

        self.add_field(left, "Roof catchment area (square metres)", self.roof_var,
                       "Example: 100")
        self.add_field(left, "Rainfall (millimetres)", self.rain_var,
                       "Example: 50")
        self.add_field(left, "Runoff coefficient (0 to 1)", self.coeff_var,
                       "Typical roof value: 0.80")

        tk.Button(
            left, text="CALCULATE WATER", command=self.calculate,
            bg="#168568", fg="white", activebackground="#116b54",
            activeforeground="white", relief="flat", cursor="hand2",
            font=("Segoe UI", 10, "bold"), pady=12
        ).pack(fill="x", padx=22, pady=(18, 8))

        tk.Button(
            left, text="Clear fields", command=self.clear_fields,
            bg="#e8f1ed", fg="#315c50", activebackground="#d7e8e0",
            relief="flat", cursor="hand2", font=("Segoe UI", 9), pady=9
        ).pack(fill="x", padx=22)

        right = tk.Frame(main, bg="#eef5f2")
        right.pack(side="left", fill="both", expand=True)

        result_card = tk.Frame(right, bg="#dff3eb", highlightbackground="#c6e5d8",
                               highlightthickness=1)
        result_card.pack(fill="x", pady=(0, 16))
        tk.Label(result_card, text="ESTIMATED WATER YOU CAN COLLECT",
                 bg="#dff3eb", fg="#37675a", font=("Segoe UI", 9, "bold")).pack(
                     anchor="w", padx=20, pady=(17, 4))
        self.result_label = tk.Label(result_card, text="0 L",
                                     bg="#dff3eb", fg="#12664f",
                                     font=("Segoe UI", 30, "bold"))
        self.result_label.pack(anchor="w", padx=20)
        self.result_note = tk.Label(result_card, text="Enter values and select Calculate Water.",
                                    bg="#dff3eb", fg="#55796e",
                                    font=("Segoe UI", 9))
        self.result_note.pack(anchor="w", padx=20, pady=(2, 17))

        info = tk.Frame(right, bg="white", highlightbackground="#d5e5df",
                        highlightthickness=1)
        info.pack(fill="x", pady=(0, 16))
        tk.Label(info, text="How the estimate is calculated", bg="white",
                 fg="#173f36", font=("Segoe UI", 12, "bold")).pack(
                     anchor="w", padx=18, pady=(14, 5))
        tk.Label(info, text="Harvested water (litres) = Roof area (m²) × Rainfall (mm) × Runoff coefficient",
                 bg="white", fg="#526c63", font=("Segoe UI", 9),
                 wraplength=470, justify="left").pack(anchor="w", padx=18, pady=(0, 14))

        history_card = tk.Frame(right, bg="white", highlightbackground="#d5e5df",
                                highlightthickness=1)
        history_card.pack(fill="both", expand=True)
        top = tk.Frame(history_card, bg="white")
        top.pack(fill="x", padx=16, pady=(12, 8))
        tk.Label(top, text="Recent calculations", bg="white", fg="#173f36",
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Button(top, text="Refresh", command=self.load_history,
                  bg="#e8f1ed", fg="#0d40e8", relief="flat",
                  cursor="hand2", padx=12, pady=5).pack(side="right")

        columns = ("date", "roof", "rain", "coefficient", "litres")
        self.tree = ttk.Treeview(history_card, columns=columns, show="headings", height=7)
        headings = {
            "date": "Date & time", "roof": "Roof (m²)", "rain": "Rain (mm)",
            "coefficient": "Runoff", "litres": "Harvest (L)"
        }
        widths = {"date": 145, "roof": 75, "rain": 75, "coefficient": 70, "litres": 105}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="center")
        self.tree.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        tk.Button(history_card, text="Delete selected record",
                  command=self.delete_selected, bg="#fff0ed", fg="#a44436",
                  relief="flat", cursor="hand2", pady=7).pack(
                      anchor="e", padx=12, pady=(0, 12))

        footer = tk.Label(self.root,
                          text="RainWatch • Educational estimate only — actual collection depends on roof, gutters, losses and weather.",
                          bg="#eef5f2", fg="#71857e", font=("Segoe UI", 8))
        footer.pack(pady=(0, 10))

    def add_field(self, parent, label, variable, hint):
        block = tk.Frame(parent, bg="white")
        block.pack(fill="x", padx=22, pady=(17, 0))
        tk.Label(block, text=label, bg="white", fg="#0d18ec",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        entry = tk.Entry(block, textvariable=variable, font=("Segoe UI", 11),
                         relief="solid", bd=1, highlightthickness=0)
        entry.pack(fill="x", ipady=8, pady=(6, 3))
        tk.Label(block, text=hint, bg="white", fg="#82928c",
                 font=("Segoe UI", 8)).pack(anchor="w")

    def calculate(self):
        try:
            roof = float(self.roof_var.get().strip())
            rain = float(self.rain_var.get().strip())
            coeff = float(self.coeff_var.get().strip())
            if roof <= 0:
                raise ValueError("Roof area must be greater than zero.")
            if rain < 0:
                raise ValueError("Rainfall cannot be negative.")
            if not 0 <= coeff <= 1:
                raise ValueError("Runoff coefficient must be between 0 and 1.")
        except ValueError as exc:
            messagebox.showerror("Check your input", str(exc) or
                                 "Please enter valid numbers in all fields.")
            return

        liters = calculate_harvest(roof, rain, coeff)
        self.result_liters = liters
        self.result_label.config(text=f"{liters:,.2f} L")
        self.result_note.config(
            text=f"Approximately {liters / 1000:,.3f} kilolitres of water."
        )

        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("""
                INSERT INTO calculations
                (created_at, roof_area, rainfall, runoff_coefficient, harvest_liters)
                VALUES (?, ?, ?, ?, ?)
            """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                  roof, rain, coeff, liters))
        self.load_history()

    def clear_fields(self):
        self.roof_var.set("")
        self.rain_var.set("")
        self.coeff_var.set("0.80")
        self.result_liters = None
        self.result_label.config(text="0 L")
        self.result_note.config(text="Enter values and select Calculate Water.")

    def load_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        with sqlite3.connect(DB_NAME) as conn:
            rows = conn.execute("""
                SELECT id, created_at, roof_area, rainfall,
                       runoff_coefficient, harvest_liters
                FROM calculations ORDER BY id DESC LIMIT 100
            """).fetchall()
        for row in rows:
            record_id, date, roof, rain, coeff, liters = row
            self.tree.insert("", "end", iid=str(record_id),
                             values=(date, f"{roof:g}", f"{rain:g}",
                                     f"{coeff:.2f}", f"{liters:,.2f}"))

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select a record", "Please select a history record first.")
            return
        if not messagebox.askyesno("Confirm delete", "Delete the selected calculation?"):
            return
        with sqlite3.connect(DB_NAME) as conn:
            conn.executemany("DELETE FROM calculations WHERE id = ?",
                             [(int(item),) for item in selected])
        self.load_history()


if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = RainwaterApp(root)
    root.mainloop()
