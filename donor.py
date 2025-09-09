# donor.py
# Donor UI: registration + readonly view of donors

import tkinter as tk
from tkinter import messagebox, ttk
import re
import db


def validate_donor_fields(data: dict):
    if not data.get("name") or len(data["name"].strip()) < 3:
        return "Enter a valid name (min 3 characters)."
    if not data.get("age") or not str(data["age"]).isdigit() or not (18 <= int(data["age"]) <= 65):
        return "Age must be numeric and between 18 and 65."
    if not data.get("gender"):
        return "Please select gender."
    if not data.get("blood_group"):
        return "Please select blood group."
    if not data.get("weight") or not str(data["weight"]).isdigit() or int(data["weight"]) < 45:
        return "Enter valid weight (>=45 kg)."
    if not data.get("mobile") or not re.fullmatch(r"\d{10}", data["mobile"]):
        return "Mobile number must be 10 digits."
    if not data.get("address") or len(data["address"].strip()) < 3:
        return "Enter a proper address."
    if not data.get("diabetic"):
        return "Choose diabetic option."
    if not data.get("alcoholic"):
        return "Choose alcoholic option."
    if data.get("email") and not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", data["email"]):
        return "Invalid email format."
    return None


def open_donor_window(root):
    db.init_db()
    win = tk.Toplevel(root)
    win.title("Donor Registration")
    win.geometry("520x700")

    tk.Label(win, text="Donor Registration", font=("Helvetica", 18, "bold"), fg="red").pack(pady=10)

    entries = {}

    # Name
    tk.Label(win, text="Name:").pack(anchor="w", padx=10)
    entries["name"] = tk.Entry(win)
    entries["name"].pack(fill="x", padx=10)

    # Age
    tk.Label(win, text="Age:").pack(anchor="w", padx=10)
    entries["age"] = tk.Entry(win)
    entries["age"].pack(fill="x", padx=10)

    # Weight
    tk.Label(win, text="Weight (kg):").pack(anchor="w", padx=10)
    entries["weight"] = tk.Entry(win)
    entries["weight"].pack(fill="x", padx=10)

    # Blood Group
    tk.Label(win, text="Blood Group:").pack(anchor="w", padx=10)
    entries["blood_group"] = tk.StringVar(value="")
    blood_options = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    tk.OptionMenu(win, entries["blood_group"], *blood_options).pack(fill="x", padx=10)

    # Gender
    tk.Label(win, text="Gender:").pack(anchor="w", padx=10)
    entries["gender"] = tk.StringVar()
    entries["gender"].set(None)
    gframe = tk.Frame(win)
    tk.Radiobutton(gframe, text="Male", variable=entries["gender"], value="Male").pack(side="left")
    tk.Radiobutton(gframe, text="Female", variable=entries["gender"], value="Female").pack(side="left")
    tk.Radiobutton(gframe, text="Other", variable=entries["gender"], value="Other").pack(side="left")
    gframe.pack(anchor="w", padx=10)

    # Phone
    tk.Label(win, text="Phone:").pack(anchor="w", padx=10)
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

    # Diabetic
    tk.Label(win, text="Diabetic:").pack(anchor="w", padx=10)
    entries["diabetic"] = tk.StringVar()
    entries["diabetic"].set(None)
    dframe = tk.Frame(win)
    tk.Radiobutton(dframe, text="Yes", variable=entries["diabetic"], value="Yes").pack(side="left")
    tk.Radiobutton(dframe, text="No", variable=entries["diabetic"], value="No").pack(side="left")
    dframe.pack(anchor="w", padx=10)

    # Alcoholic
    tk.Label(win, text="Alcoholic:").pack(anchor="w", padx=10)
    entries["alcoholic"] = tk.StringVar()
    entries["alcoholic"].set(None)
    aframe = tk.Frame(win)
    tk.Radiobutton(aframe, text="Yes", variable=entries["alcoholic"], value="Yes").pack(side="left")
    tk.Radiobutton(aframe, text="No", variable=entries["alcoholic"], value="No").pack(side="left")
    aframe.pack(anchor="w", padx=10)

    # Time availability
    tk.Label(win, text="Time Availability:").pack(anchor="w", padx=10)
    entries["time_availability"] = tk.StringVar(value="")
    tk.OptionMenu(win, entries["time_availability"], "Morning", "Afternoon", "Evening", "Anytime").pack(fill="x", padx=10)

    def submit():
        data = {
            "name": entries["name"].get().strip(),
            "age": entries["age"].get().strip(),
            "weight": entries["weight"].get().strip(),
            "blood_group": entries["blood_group"].get().strip(),
            "gender": entries["gender"].get().strip(),
            "mobile": entries["mobile"].get().strip(),
            "email": entries["email"].get().strip(),
            "address": entries["address"].get("1.0", "end").strip(),
            "diabetic": entries["diabetic"].get().strip(),
            "alcoholic": entries["alcoholic"].get().strip(),
            "time_availability": entries["time_availability"].get().strip()
        }
        try:
            data["weight"] = int(data["weight"])
        except Exception:
            pass

        err = validate_donor_fields(data)
        if err:
            messagebox.showerror("Validation Error", err)
            return
        try:
            db.add_donor(data)
            messagebox.showinfo("Success", f"Donor {data['name']} registered.")
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", f"Could not save donor: {e}")

    tk.Button(win, text="Register Donor", bg="green", fg="white", command=submit).pack(pady=12)

    def view_all():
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

    tk.Button(win, text="View Donors (readonly)", command=view_all).pack(pady=6)
