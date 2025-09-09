# receiver.py
# Receiver UI: registration, show matching donors, emergency request

import tkinter as tk
from tkinter import messagebox, ttk
import re
import db


def validate_receiver_fields(data: dict):
    if not data.get("name") or len(data["name"].strip()) < 3:
        return "Enter valid name (min 3 chars)."
    if not data.get("age") or not data["age"].isdigit() or not (1 <= int(data["age"]) <= 120):
        return "Enter valid age (1-120)."
    if not data.get("gender"):
        return "Select gender."
    if not data.get("blood_group"):
        return "Select required blood group."
    if not data.get("mobile") or not re.fullmatch(r"\d{10}", data["mobile"]):
        return "Mobile must be 10 digits."
    if data.get("email") and not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", data["email"]):
        return "Invalid email format."
    if not data.get("address") or len(data["address"].strip()) < 3:
        return "Enter valid address."
    return None


def open_receiver_window(root):
    db.init_db()
    win = tk.Toplevel(root)
    win.title("Receiver Registration")
    win.geometry("520x650")

    tk.Label(win, text="Receiver Registration", font=("Helvetica", 18, "bold"), fg="blue").pack(pady=10)

    entries = {}

    # Name
    tk.Label(win, text="Name:").pack(anchor="w", padx=10)
    entries["name"] = tk.Entry(win)
    entries["name"].pack(fill="x", padx=10)

    # Age
    tk.Label(win, text="Age:").pack(anchor="w", padx=10)
    entries["age"] = tk.Entry(win)
    entries["age"].pack(fill="x", padx=10)

    # Gender
    tk.Label(win, text="Gender:").pack(anchor="w", padx=10)
    entries["gender"] = tk.StringVar()
    entries["gender"].set(None)
    gframe = tk.Frame(win)
    tk.Radiobutton(gframe, text="Male", variable=entries["gender"], value="Male").pack(side="left")
    tk.Radiobutton(gframe, text="Female", variable=entries["gender"], value="Female").pack(side="left")
    tk.Radiobutton(gframe, text="Other", variable=entries["gender"], value="Other").pack(side="left")
    gframe.pack(anchor="w", padx=10)

    # Blood Group
    tk.Label(win, text="Required Blood Group:").pack(anchor="w", padx=10)
    entries["blood_group"] = tk.StringVar(value="")
    tk.OptionMenu(win, entries["blood_group"], "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-").pack(fill="x", padx=10)

    # Mobile
    tk.Label(win, text="Mobile:").pack(anchor="w", padx=10)
    entries["mobile"] = tk.Entry(win)
    entries["mobile"].pack(fill="x", padx=10)

    # Email
    tk.Label(win, text="Email (optional):").pack(anchor="w", padx=10)
    entries["email"] = tk.Entry(win)
    entries["email"].pack(fill="x", padx=10)

    # Address
    tk.Label(win, text="Address:").pack(anchor="w", padx=10)
    entries["address"] = tk.Text(win, height=3)
    entries["address"].pack(fill="x", padx=10)

    # Emergency
    tk.Label(win, text="Emergency?:").pack(anchor="w", padx=10)
    entries["emergency"] = tk.StringVar()
    entries["emergency"].set(None)  # ensures nothing is preselected
    eframe = tk.Frame(win)
    tk.Radiobutton(eframe, text="Yes", variable=entries["emergency"], value="Yes").pack(side="left")
    tk.Radiobutton(eframe, text="No", variable=entries["emergency"], value="No").pack(side="left")
    eframe.pack(anchor="w", padx=10)

    # ---------------- Submit function ----------------
    def submit():
        data = {
            "name": entries["name"].get().strip(),
            "age": entries["age"].get().strip(),
            "gender": entries["gender"].get().strip(),
            "blood_group": entries["blood_group"].get().strip(),
            "mobile": entries["mobile"].get().strip(),
            "email": entries["email"].get().strip(),
            "address": entries["address"].get("1.0", "end").strip(),
            "emergency": entries["emergency"].get().strip()
        }
        err = validate_receiver_fields(data)
        if err:
            messagebox.showerror("Validation Error", err)
            return
        try:
            db.add_receiver(data)
        except Exception as e:
            messagebox.showerror("DB Error", f"Could not save receiver: {e}")
            return

        # Show matching donors
        matches = db.find_matching_donors(data["blood_group"])
        if matches:
            mwin = tk.Toplevel(win)
            mwin.title("Matched Donors")
            mwin.geometry("950x300")
            cols = ("ID", "Name", "Age", "Gender", "Blood Group", "Mobile", "Email", "Address", "Diabetic", "Alcoholic", "Weight", "Time")
            tree = ttk.Treeview(mwin, columns=cols, show="headings")
            for c in cols:
                tree.heading(c, text=c)
                tree.column(c, width=100)
            tree.pack(fill="both", expand=True)
            for r in matches:
                tree.insert("", "end", values=r)
        else:
            messagebox.showinfo("No Match", "No matching donors found at this time.")

        # Emergency request logging
        if data["emergency"].lower() == "yes":
            try:
                db.add_emergency_request(data["name"], data["blood_group"], data["mobile"])
            except Exception:
                pass

        messagebox.showinfo("Success", f"Receiver {data['name']} registered.")
        win.destroy()

    # ---------------- Emergency Quick ----------------
    def emergency_quick():
        name = entries["name"].get().strip()
        blood = entries["blood_group"].get().strip()
        mobile = entries["mobile"].get().strip()
        if not name or not blood or not mobile:
            messagebox.showerror("Error", "Provide Name, Blood Group and Mobile for quick emergency.")
            return
        if not re.fullmatch(r"\d{10}", mobile):
            messagebox.showerror("Error", "Mobile must be 10 digits.")
            return
        db.add_emergency_request(name, blood, mobile)
        messagebox.showinfo("Emergency Logged", f"Emergency for {name} ({blood}) logged.")
        win.destroy()

    # ---------------- View All Receivers ----------------
    def view_all_receivers():
        rows = db.get_all_receivers()
        vwin = tk.Toplevel(win)
        vwin.title("All Receivers")
        vwin.geometry("900x400")
        cols = ("ID", "Name", "Age", "Gender", "Blood Group", "Mobile", "Email", "Address", "Emergency")
        tree = ttk.Treeview(vwin, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=100)
        tree.pack(fill="both", expand=True)
        for r in rows:
            tree.insert("", "end", values=r)

    # ---------------- View All Donors ----------------
    def view_all_donors():
        rows = db.get_all_donors()
        vwin = tk.Toplevel(win)
        vwin.title("All Donors")
        vwin.geometry("1000x400")
        cols = ("ID", "Name", "Age", "Gender", "Blood Group", "Mobile", "Email", "Address", "Diabetic", "Alcoholic", "Weight", "Time")
        tree = ttk.Treeview(vwin, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=100)
        tree.pack(fill="both", expand=True)
        for r in rows:
            tree.insert("", "end", values=r)

    # Buttons
    tk.Button(win, text="Register Receiver", bg="green", fg="white", command=submit).pack(pady=10)
    tk.Button(win, text="🚨 Emergency Request (Quick)", bg="red", fg="white", command=emergency_quick).pack(pady=6)
    tk.Button(win, text="View Receivers (readonly)", command=view_all_receivers).pack(pady=6)
    tk.Button(win, text="View Donors (readonly)", command=view_all_donors).pack(pady=6)
