# main.py
# Entry point. Holds home page and navigation.

import tkinter as tk
from tkinter import messagebox
import db
from donor import open_donor_window
from receiver import open_receiver_window
from admin import open_admin_login

def open_view_text(title: str, rows, columns):
    w = tk.Toplevel()
    w.title(title)
    w.geometry("900x400")
    from tkinter import ttk
    tree = ttk.Treeview(w, columns=columns, show="headings")
    for c in columns:
        tree.heading(c, text=c)
        tree.column(c, width=120)
    tree.pack(fill="both", expand=True)
    for r in rows:
        tree.insert("", "end", values=r)

def emergency_search_window(root):
    win = tk.Toplevel(root)
    win.title("Emergency Search")
    win.geometry("400x220")
    tk.Label(win, text="Emergency Blood Search", font=("Helvetica", 14, "bold")).pack(pady=8)
    tk.Label(win, text="Enter Blood Group (e.g. A+):").pack(anchor="w", padx=10)
    bg_var = tk.StringVar(value="")
    tk.Entry(win, textvariable=bg_var).pack(fill="x", padx=10)

    def search():
        g = bg_var.get().strip()
        valid = ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
        if g not in valid:
            messagebox.showerror("Error", "Invalid blood group.")
            return
        rows = db.find_matching_donors(g)
        if rows:
            cols = ("ID","Name","Age","Gender","Blood Group","Mobile","Email","Address",
                    "Diabetic","Alcoholic","Weight","Time")
            open_view_text(f"Compatible donors for {g}", rows, cols)
        else:
            messagebox.showinfo("No donors", f"No compatible donors found for {g}.")

    tk.Button(win, text="Search", bg="red", fg="white", command=search).pack(pady=10)

def main():
    db.init_db()
    root = tk.Tk()
    root.title("Blood Donation Management System")
    root.geometry("900x600")

    # background image (optional)
    try:
        bg = tk.PhotoImage(file="bg.png")
        bg_label = tk.Label(root, image=bg)
        bg_label.image = bg
        bg_label.place(relwidth=1, relheight=1)
    except Exception:
        root.configure(bg="#f0f0f0")

    tk.Label(root, text="Blood Donation Management System",
             font=("Helvetica", 24, "bold"), bg="#f0f0f0").pack(pady=12)

    tk.Button(root, text="Donor Section", width=30,
              command=lambda: open_donor_window(root)).pack(pady=8)
    tk.Button(root, text="Receiver Section", width=30,
              command=lambda: open_receiver_window(root)).pack(pady=8)
    tk.Button(root, text="Emergency Search", width=30, bg="red", fg="white",
              command=lambda: emergency_search_window(root)).pack(pady=8)
    tk.Button(root, text="Admin Login", width=30,
              command=lambda: open_admin_login(root)).pack(pady=8)

    # quick view buttons (readonly)
    tk.Button(root, text="View Donors (readonly)", width=30,
              command=lambda: open_view_text("All Donors", db.get_all_donors(),
                                             ("ID","Name","Age","Gender","Blood Group","Mobile","Email","Address",
                                              "Diabetic","Alcoholic","Weight","Time"))).pack(pady=6)
    tk.Button(root, text="View Receivers (readonly)", width=30,
              command=lambda: open_view_text("All Receivers", db.get_all_receivers(),
                                             ("ID","Name","Age","Gender","Blood Group","Mobile","Email","Address","Emergency"))).pack(pady=6)

    root.mainloop()

if __name__ == "__main__":
    main()
