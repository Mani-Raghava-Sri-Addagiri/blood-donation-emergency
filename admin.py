# admin.py
# Admin login + admin panel for modify/delete/view with keyboard delete support
#username - admin and password - admin123
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import db


def open_admin_login(root):
    db.init_db()
    win = tk.Toplevel(root)
    win.title("Admin Login")
    win.geometry("350x220")

    tk.Label(win, text="Admin Login", font=("Helvetica", 16, "bold")).pack(pady=8)
    tk.Label(win, text="Username:").pack(anchor="w", padx=10)
    username = tk.Entry(win)
    username.pack(fill="x", padx=10)
    tk.Label(win, text="Password:").pack(anchor="w", padx=10)
    password = tk.Entry(win, show="*")
    password.pack(fill="x", padx=10)

    def try_login():
        u = username.get().strip()
        p = password.get().strip()
        if not u or not p:
            messagebox.showerror("Error", "Provide username & password.")
            return
        if db.verify_admin(u, p):
            messagebox.showinfo("Success", "Admin authenticated.")
            win.destroy()
            open_admin_panel(root, admin_user=u)
        else:
            messagebox.showerror("Error", "Invalid credentials.")

    tk.Button(win, text="Login", command=try_login).pack(pady=10)


def open_admin_panel(root, admin_user: str):
    win = tk.Toplevel(root)
    win.title(f"Admin Panel - {admin_user}")
    win.geometry("1000x600")

    notebook = ttk.Notebook(win)
    notebook.pack(fill="both", expand=True)

    # ================= Donors Tab =================
    donors_frame = tk.Frame(notebook)
    notebook.add(donors_frame, text="Donors")

    cols = (
        "ID", "Name", "Age", "Gender", "Blood Group", "Mobile", "Email",
        "Address", "Diabetic", "Alcoholic", "Weight", "Time"
    )
    tree_d = ttk.Treeview(
        donors_frame, columns=cols, show="headings", selectmode="browse"
    )
    for c in cols:
        tree_d.heading(c, text=c)
        tree_d.column(c, width=100)
    tree_d.pack(fill="both", expand=True, side="left")

    scrollbar_d = ttk.Scrollbar(donors_frame, orient="vertical", command=tree_d.yview)
    tree_d.configure(yscroll=scrollbar_d.set)
    scrollbar_d.pack(side="left", fill="y")

    def load_donors():
        for i in tree_d.get_children():
            tree_d.delete(i)
        rows = db.get_all_donors()
        for r in rows:
            tree_d.insert("", "end", values=r)

    def delete_selected_donor(event=None):
        sel = tree_d.selection()
        if not sel:
            if not event:  # event is None if called from button
                messagebox.showerror("Error", "Select a donor row.")
            return
        donor_id = tree_d.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", f"Delete donor id={donor_id}?"):
            db.delete_donor(donor_id)
            db.add_log(admin_user, "delete", "donors", donor_id, "deleted by admin")
            load_donors()
            messagebox.showinfo("Deleted", f"Donor {donor_id} deleted.")

    def edit_selected_donor():
        sel = tree_d.selection()
        if not sel:
            messagebox.showerror("Error", "Select a donor row.")
            return
        vals = tree_d.item(sel[0])["values"]
        donor_id = vals[0]

        # Ask for fields using simpledialog
        fields = {}
        new_name = simpledialog.askstring(
            "Edit", "Name:", initialvalue=vals[1], parent=win
        )
        if new_name is None:
            return
        fields["name"] = new_name

        new_age = simpledialog.askstring(
            "Edit", "Age:", initialvalue=str(vals[2]), parent=win
        )
        if new_age is None:
            return
        fields["age"] = int(new_age)

        try:
            db.update_donor(donor_id, fields)
            db.add_log(
                admin_user, "update", "donors", donor_id,
                f"updated fields: {list(fields.keys())}"
            )
            load_donors()
            messagebox.showinfo("Updated", "Donor updated.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not update: {e}")

    btn_frame_d = tk.Frame(donors_frame)
    btn_frame_d.pack(fill="x")
    tk.Button(btn_frame_d, text="Reload", command=load_donors).pack(side="left", padx=6, pady=6)
    tk.Button(btn_frame_d, text="Edit Selected", command=edit_selected_donor).pack(side="left", padx=6)
    tk.Button(
        btn_frame_d, text="Delete Selected",
        command=delete_selected_donor, bg="red", fg="white"
    ).pack(side="left", padx=6)

    # Bind Delete key for donors
    tree_d.bind("<Delete>", delete_selected_donor)

    # ================= Receivers Tab =================
    receivers_frame = tk.Frame(notebook)
    notebook.add(receivers_frame, text="Receivers")

    cols_r = (
        "ID", "Name", "Age", "Gender", "Blood Group",
        "Mobile", "Email", "Address", "Emergency"
    )
    tree_r = ttk.Treeview(
        receivers_frame, columns=cols_r, show="headings", selectmode="browse"
    )
    for c in cols_r:
        tree_r.heading(c, text=c)
        tree_r.column(c, width=100)
    tree_r.pack(fill="both", expand=True, side="left")

    scrollbar_r = ttk.Scrollbar(receivers_frame, orient="vertical", command=tree_r.yview)
    tree_r.configure(yscroll=scrollbar_r.set)
    scrollbar_r.pack(side="left", fill="y")

    def load_receivers():
        for i in tree_r.get_children():
            tree_r.delete(i)
        rows = db.get_all_receivers()
        for r in rows:
            tree_r.insert("", "end", values=r)

    def delete_selected_receiver(event=None):
        sel = tree_r.selection()
        if not sel:
            if not event:
                messagebox.showerror("Error", "Select a receiver row.")
            return
        rid = tree_r.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", f"Delete receiver id={rid}?"):
            db.delete_receiver(rid)
            db.add_log(admin_user, "delete", "receivers", rid, "deleted by admin")
            load_receivers()
            messagebox.showinfo("Deleted", f"Receiver {rid} deleted.")

    btn_frame_r = tk.Frame(receivers_frame)
    btn_frame_r.pack(fill="x")
    tk.Button(btn_frame_r, text="Reload", command=load_receivers).pack(side="left", padx=6, pady=6)
    tk.Button(
        btn_frame_r, text="Delete Selected",
        command=delete_selected_receiver, bg="red", fg="white"
    ).pack(side="left", padx=6)

    # Bind Delete key for receivers
    tree_r.bind("<Delete>", delete_selected_receiver)

    # ================= Emergencies Tab =================
    em_frame = tk.Frame(notebook)
    notebook.add(em_frame, text="Emergencies")
    tree_e = ttk.Treeview(
        em_frame,
        columns=("ID", "Name", "Blood Group", "Mobile", "Created At"),
        show="headings"
    )
    for c in ("ID", "Name", "Blood Group", "Mobile", "Created At"):
        tree_e.heading(c, text=c)
        tree_e.column(c, width=150)
    tree_e.pack(fill="both", expand=True)

    def load_emergencies():
        for i in tree_e.get_children():
            tree_e.delete(i)
        rows = db.get_emergencies()
        for r in rows:
            tree_e.insert("", "end", values=r)

    tk.Button(em_frame, text="Reload", command=load_emergencies).pack(pady=6)

    # ================= Logs Tab =================
    logs_frame = tk.Frame(notebook)
    notebook.add(logs_frame, text="Logs")
    tree_l = ttk.Treeview(
        logs_frame,
        columns=("ID","Timestamp","Admin","Action","Table","Record ID","Details"),
        show="headings"
    )
    for c in ("ID","Timestamp","Admin","Action","Table","Record ID","Details"):
        tree_l.heading(c, text=c)
        tree_l.column(c, width=130)
    tree_l.pack(fill="both", expand=True)

    def load_logs():
        for i in tree_l.get_children():
            tree_l.delete(i)
        rows = db.get_logs()
        for r in rows:
            tree_l.insert("", "end", values=r)

    tk.Button(logs_frame, text="Reload Logs", command=load_logs).pack(pady=6)

    # initial load
    load_donors()
    load_receivers()
    load_emergencies()
    load_logs()
