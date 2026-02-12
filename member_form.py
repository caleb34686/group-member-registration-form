import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# database connection
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="group_db"
    )

#  member registration function
def open_registration_page():
    registration_window = tk.Toplevel(root)
    registration_window.title("Group Member Registration")
    registration_window.geometry("600x600")

    # Labels 
    tk.Label(registration_window, text="Member Name:").grid(row=0, column=0, pady=10, padx=10, sticky="w")
    name_entry = tk.Entry(registration_window, width=30)
    name_entry.grid(row=0, column=1, pady=10)

    tk.Label(registration_window, text="Registration Number:").grid(row=1, column=0, pady=10, padx=10, sticky="w")
    reg_entry = tk.Entry(registration_window, width=30)
    reg_entry.grid(row=1, column=1, pady=10)

    tk.Label(registration_window, text="Course:").grid(row=2, column=0, pady=10, padx=10, sticky="w")
    course_entry = tk.Entry(registration_window, width=30)
    course_entry.grid(row=2, column=1, pady=10)

    
    def register_member():
        name = name_entry.get().strip()
        reg = reg_entry.get().strip()
        course = course_entry.get().strip()

        if not name or not reg or not course:
            messagebox.showerror("Input Error", "All fields are required.")
            return

        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute(
                "INSERT INTO member (member_name, registration_number, course) VALUES (%s,%s,%s)",
                (name, reg, course)
            )
            db.commit()
            messagebox.showinfo("Success", f"{name} registered successfully!")
            name_entry.delete(0, tk.END)
            reg_entry.delete(0, tk.END)
            course_entry.delete(0, tk.END)

        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Registration number already exists.")
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))
        finally:
            if 'db' in locals() and db.is_connected():
                cursor.close()
                db.close()

    tk.Button(
        registration_window, text="Register Member", bg="green", fg="white", command=register_member
    ).grid(row=3, column=0, columnspan=2, pady=20)

    # Navigate to CRUD Page
    tk.Button(
        registration_window,text="Go to Main CRUD Page", bg="blue", fg="white", command=open_crud_page ).grid(row=4, column=0, columnspan=2, pady=10)

# ==================== PAGE 2: MAIN CRUD ====================
def open_crud_page():
    crud_window = tk.Toplevel(root)
    crud_window.title("Main CRUD Page")
    crud_window.geometry("750x500")

    # --- Form Frame ---
    form_frame = tk.Frame(crud_window)
    form_frame.pack(pady=10)

    tk.Label(form_frame, text="Name").grid(row=0, column=0, padx=10)
    entry_name = tk.Entry(form_frame)
    entry_name.grid(row=0, column=1)

    tk.Label(form_frame, text="Registration Number").grid(row=1, column=0, padx=10)
    entry_reg = tk.Entry(form_frame)
    entry_reg.grid(row=1, column=1)

    tk.Label(form_frame, text="Course").grid(row=2, column=0, padx=10)
    entry_course = tk.Entry(form_frame)
    entry_course.grid(row=2, column=1)

    # --- CRUD FUNCTIONS ---
    def load_data():
        for row in tree.get_children():
            tree.delete(row)
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute("SELECT * FROM member")  # Table name updated
            rows = cursor.fetchall()
            for row in rows:
                tree.insert("", "end", values=row)
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))
        finally:
            if 'db' in locals() and db.is_connected():
                cursor.close()
                db.close()

    def select_record(event):
        selected = tree.focus()
        values = tree.item(selected, "values")
        if values:
            entry_name.delete(0, tk.END)
            entry_reg.delete(0, tk.END)
            entry_course.delete(0, tk.END)
            entry_name.insert(0, values[1])
            entry_reg.insert(0, values[2])
            entry_course.insert(0, values[3])

    def update_member():
        selected = tree.focus()
        values = tree.item(selected, "values")
        if not values:
            messagebox.showerror("Error", "Select a record to update.")
            return
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute(
                """UPDATE member SET member_name=%s, registration_number=%s, course=%s WHERE id=%s""",
                (entry_name.get(), entry_reg.get(), entry_course.get(), values[0])
            )
            db.commit()
            messagebox.showinfo("Success", "Record Updated Successfully!")
            load_data()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))
        finally:
            if 'db' in locals() and db.is_connected():
                cursor.close()
                db.close()

    def delete_member():
        selected = tree.focus()
        values = tree.item(selected, "values")
        if not values:
            messagebox.showerror("Error", "Select a record to delete.")
            return
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure?")
        if not confirm:
            return
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute("DELETE FROM member WHERE id=%s", (values[0],))
            db.commit()
            messagebox.showinfo("Success", "Record Deleted Successfully!")
            load_data()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))
        finally:
            if 'db' in locals() and db.is_connected():
                cursor.close()
                db.close()

    def clear_fields():
        entry_name.delete(0, tk.END)
        entry_reg.delete(0, tk.END)
        entry_course.delete(0, tk.END)
        tree.selection_remove(tree.selection())

    # Buttons
    tk.Button(form_frame, text="Update", bg="blue", fg="white", command=update_member).grid(row=3, column=0, pady=10)
    tk.Button(form_frame, text="Delete", bg="red", fg="white", command=delete_member).grid(row=3, column=1)
    tk.Button(form_frame, text="Clear", command=clear_fields).grid(row=4, column=0, columnspan=2)

    # Table Frame
    table_frame = tk.Frame(crud_window)
    table_frame.pack(pady=20)

    tree = ttk.Treeview(table_frame, columns=("ID", "Name", "Registration Number", "Course"), show="headings")
    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Registration Number", text="Registration Number")
    tree.heading("Course", text="Course")
    tree.pack(side="left", fill="both", expand=True)

    # Add vertical scrollbar
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    tree.bind("<ButtonRelease-1>", select_record)

    load_data()

# MAIN MENU 
root = tk.Tk()
root.title("Student Group System")
root.geometry("300x150")

tk.Label(root, text="Welcome to Group Management System", font=("Arial", 12, "bold")).pack(pady=20)
tk.Button(root, text="Go to Registration Page", bg="green", fg="white", width=25, command=open_registration_page).pack(pady=10)

root.mainloop()
