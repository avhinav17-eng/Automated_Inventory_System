
import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import date, datetime, timedelta

# CONNECT TO DATABASE

database = sqlite3.connect("inventory.db")
cursor = database.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    quantity INTEGER,
    expiry_date TEXT
)
""")

database.commit()


# MAIN WINDOW

window = tk.Tk()
window.title("Inventory Management System")
window.geometry("900x600")
window.configure(bg="white")


# FUNCTION TO ADD PRODUCT

def add_product():

    name = name_entry.get()
    quantity = quantity_entry.get()
    expiry = expiry_entry.get()

    if name == "" or quantity == "" or expiry == "":
        messagebox.showerror("Error", "Please fill all the fields")
        return

    try:
        quantity = int(quantity)

        if quantity < 0:
            raise ValueError

        datetime.strptime(expiry, "%Y-%m-%d")

    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter a valid quantity and date (YYYY-MM-DD)"
        )
        return

    cursor.execute(
        "INSERT INTO products (name, quantity, expiry_date) VALUES (?, ?, ?)",
        (name, quantity, expiry)
    )

    database.commit()

    messagebox.showinfo("Success", "Product added successfully")

    name_entry.delete(0, tk.END)
    quantity_entry.delete(0, tk.END)
    expiry_entry.delete(0, tk.END)

    show_products()


# FUNCTION TO DISPLAY PRODUCTS

def show_products():

    product_list.delete(0, tk.END)

    cursor.execute("SELECT * FROM products")

    products = cursor.fetchall()

    for product in products:

        product_id = product[0]
        name = product[1]
        quantity = product[2]
        expiry = product[3]

        expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
        today = date.today()

        if expiry_date < today:
            status = "EXPIRED"

        elif expiry_date <= today + timedelta(days=30):
            status = "NEAR EXPIRY"

        else:
            status = "SAFE"

        product_text = (
            str(product_id) + " | " +
            name + " | " +
            str(quantity) + " | " +
            expiry + " | " +
            status
        )

        product_list.insert(tk.END, product_text)


# FUNCTION TO DELETE PRODUCT

def delete_product():

    selected = product_list.curselection()

    if len(selected) == 0:
        messagebox.showerror("Error", "Select a product first")
        return

    product_text = product_list.get(selected[0])

    product_id = product_text.split("|")[0].strip()

    cursor.execute(
        "DELETE FROM products WHERE id = ?",
        (product_id,)
    )

    database.commit()

    messagebox.showinfo("Success", "Product deleted")

    show_products()


# FUNCTION TO SEARCH PRODUCT

def search_product():

    search_name = search_entry.get()

    product_list.delete(0, tk.END)

    cursor.execute(
        "SELECT * FROM products WHERE name LIKE ?",
        ("%" + search_name + "%",)
    )

    products = cursor.fetchall()

    for product in products:

        expiry_date = datetime.strptime(
            product[3], "%Y-%m-%d"
        ).date()

        today = date.today()

        if expiry_date < today:
            status = "EXPIRED"

        elif expiry_date <= today + timedelta(days=30):
            status = "NEAR EXPIRY"

        else:
            status = "SAFE"

        product_text = (
            str(product[0]) + " | " +
            product[1] + " | " +
            str(product[2]) + " | " +
            product[3] + " | " +
            status
        )

        product_list.insert(tk.END, product_text)


# APPLICATION TITLE

title = tk.Label(
    window,
    text="AUTOMATED INVENTORY MANAGEMENT",
    font=("Arial", 20, "bold"),
    bg="white"
)

title.pack(pady=20)


# PRODUCT INPUT SECTION

tk.Label(window, text="Product Name", bg="white").pack()

name_entry = tk.Entry(window, width=35)
name_entry.pack(pady=5)


tk.Label(window, text="Quantity", bg="white").pack()

quantity_entry = tk.Entry(window, width=35)
quantity_entry.pack(pady=5)


tk.Label(
    window,
    text="Expiry Date (YYYY-MM-DD)",
    bg="white"
).pack()

expiry_entry = tk.Entry(window, width=35)
expiry_entry.pack(pady=5)


# ADD PRODUCT BUTTON

add_button = tk.Button(
    window,
    text="Add Product",
    command=add_product,
    bg="green",
    fg="white",
    width=20
)

add_button.pack(pady=10)


# SEARCH SECTION

tk.Label(window, text="Search Product", bg="white").pack()

search_entry = tk.Entry(window, width=35)
search_entry.pack(pady=5)


search_button = tk.Button(
    window,
    text="Search",
    command=search_product,
    width=15
)

search_button.pack(pady=5)


# PRODUCT DISPLAY SECTION

tk.Label(
    window,
    text="PRODUCT INVENTORY",
    font=("Arial", 14, "bold"),
    bg="white"
).pack(pady=10)


product_list = tk.Listbox(
    window,
    width=100,
    height=12
)

product_list.pack(pady=10)


# DELETE BUTTON

delete_button = tk.Button(
    window,
    text="Delete Selected Product",
    command=delete_product,
    bg="red",
    fg="white"
)

delete_button.pack(pady=10)


# SHOW PRODUCTS WHEN APPLICATION STARTS

show_products()


# RUN APPLICATION

window.mainloop()

database.close()

