import tkinter as tk
from tkinter import ttk, messagebox

# =========================================================
# region 01 BACKEND: Data Structures
# =========================================================

class product:
    def __init__(self, product_id, name, price, quantity, min_quantity):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.min_quantity = min_quantity

    def __str__(self):
        return (
            f"ID: {self.product_id} | Name: {self.name} | "
            f"Price: {self.price} | Quantity: {self.quantity}"
        )


class node:
    def __init__(self, data):
        self.data = data
        self.next = None


class linkedList:
    def __init__(self):
        self.head = None

    def add_first(self, data):
        new_node = node(data)
        new_node.next = self.head
        self.head = new_node

    def add_last(self, data):
        new_node = node(data)
        if self.head is None:
            self.head = new_node
            return
        current = self.head
        while current.next is not None:
            current = current.next
        current.next = new_node

    def search(self, product_id):
        current = self.head
        while current is not None:
            if current.data.product_id == product_id:
                return current.data
            current = current.next
        return None

    def remove(self, product_id):
        current = self.head
        previous = None

        while current is not None:
            if current.data.product_id == product_id:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                return True

            previous = current
            current = current.next

        return False


class Inventory:
    def __init__(self):
        self.products = []
        self.low_stock = linkedList()

    def add_product(self, product_id, name, price, quantity, min_quantity):
        # Prevent duplicate IDs so Binary Search remains reliable.
        if self.binary_search(product_id) is not None:
            return False

        new_product = product(
            product_id, name, price, quantity, min_quantity
        )

        if quantity <= min_quantity:
            self.low_stock.add_first(new_product)

        # Keep the Array sorted by product ID.
        for i in range(len(self.products)):
            if product_id < self.products[i].product_id:
                self.products.insert(i, new_product)
                return True

        self.products.append(new_product)
        return True

    def binary_search(self, product_id):
        low = 0
        high = len(self.products) - 1

        while low <= high:
            mid = (low + high) // 2

            if self.products[mid].product_id == product_id:
                return self.products[mid]
            elif self.products[mid].product_id > product_id:
                high = mid - 1
            else:
                low = mid + 1

        return None

    def update_quantity(self, product_id, new_quantity):
        found_product = self.binary_search(product_id)

        if found_product is None:
            return False

        found_product.quantity = new_quantity

        # Keep the low-stock Linked List synchronized.
        if new_quantity <= found_product.min_quantity:
            if self.low_stock.search(product_id) is None:
                self.low_stock.add_last(found_product)
        else:
            self.low_stock.remove(product_id)

        return True

    def delete_product(self, product_id):
        found_product = self.binary_search(product_id)

        if found_product is None:
            return False

        index = self.products.index(found_product)
        self.products.pop(index)
        self.low_stock.remove(product_id)
        return True

    def list_inventory(self):
        return self.products

    def show_low_stock(self):
        result = []
        current = self.low_stock.head

        while current is not None:
            result.append(current.data)
            current = current.next

        return result

# endregion
# =========================================================
# region 02 GUI: Tkinter
# =========================================================

class InventoryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Inventory Management System")
        self.root.geometry("1120x720")
        self.root.minsize(950, 620)
        self.root.configure(bg="#f3f5f8")

        self.inventory = Inventory()
        self.selected_product_id = None

        self.setup_style()
        self.create_widgets()
        self.refresh_table()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            rowheight=30,
            font=("Segoe UI", 10),
            background="white",
            fieldbackground="white"
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            padding=8
        )
        style.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#111827")]
        )

    def create_widgets(self):
        # Header
        header = tk.Frame(self.root, bg="#1f2937", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Inventory Management System",
            font=("Segoe UI", 21, "bold"),
            fg="white",
            bg="#1f2937"
        ).pack(anchor="w", padx=25, pady=(15, 0))

        tk.Label(
            header,
            text="Manage products, quantities and low-stock alerts",
            font=("Segoe UI", 10),
            fg="#d1d5db",
            bg="#1f2937"
        ).pack(anchor="w", padx=27)

        # Main content
        body = tk.Frame(self.root, bg="#f3f5f8")
        body.pack(fill="both", expand=True, padx=20, pady=18)

        # Product form
        form = tk.LabelFrame(
            body,
            text=" Product Details ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            padx=12,
            pady=12
        )
        form.pack(fill="x", pady=(0, 15))

        self.entries = {}
        fields = [
            ("Product ID", "product_id"),
            ("Name", "name"),
            ("Price", "price"),
            ("Quantity", "quantity"),
            ("Minimum Quantity", "min_quantity")
        ]

        for column, (label_text, key) in enumerate(fields):
            field_frame = tk.Frame(form, bg="white")
            field_frame.grid(row=0, column=column, padx=7, sticky="ew")
            form.grid_columnconfigure(column, weight=1)

            tk.Label(
                field_frame,
                text=label_text,
                bg="white",
                fg="#374151",
                font=("Segoe UI", 9, "bold")
            ).pack(anchor="w")

            entry = ttk.Entry(field_frame, width=18)
            entry.pack(fill="x", pady=(5, 0))
            self.entries[key] = entry

        # Action buttons
        buttons = tk.Frame(form, bg="white")
        buttons.grid(row=1, column=0, columnspan=5, sticky="w", pady=(14, 0))

        ttk.Button(buttons, text="Add Product", command=self.add_product).pack(side="left", padx=(0, 7))
        ttk.Button(buttons, text="Update Quantity", command=self.update_quantity).pack(side="left", padx=7)
        ttk.Button(buttons, text="Delete Product", command=self.delete_product).pack(side="left", padx=7)
        ttk.Button(buttons, text="Clear Fields", command=self.clear_fields).pack(side="left", padx=7)

        # Search and low-stock controls
        controls = tk.Frame(body, bg="#f3f5f8")
        controls.pack(fill="x", pady=(0, 10))

        tk.Label(
            controls,
            text="Search by Product ID:",
            bg="#f3f5f8",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        self.search_entry = ttk.Entry(controls, width=18)
        self.search_entry.pack(side="left", padx=8)

        ttk.Button(controls, text="Search", command=self.search_product).pack(side="left")
        ttk.Button(controls, text="Show All", command=self.show_all).pack(side="left", padx=7)
        ttk.Button(controls, text="Low Stock Only", command=self.show_low_stock).pack(side="left")

        # Inventory table
        table_frame = tk.Frame(body, bg="white")
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "name", "price", "quantity", "minimum", "status")
        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = {
            "id": "Product ID",
            "name": "Product Name",
            "price": "Price",
            "quantity": "Quantity",
            "minimum": "Minimum Quantity",
            "status": "Stock Status"
        }

        widths = {
            "id": 100,
            "name": 240,
            "price": 130,
            "quantity": 130,
            "minimum": 160,
            "status": 150
        }

        for column in columns:
            self.table.heading(column, text=headings[column])
            self.table.column(column, width=widths[column], anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )
        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scrollbar.pack(side="right", fill="y", padx=(0, 8), pady=8)

        self.table.tag_configure("low", background="#fee2e2")
        self.table.tag_configure("normal", background="#ffffff")
        self.table.bind("<<TreeviewSelect>>", self.select_table_row)

        # Footer / status
        self.status_label = tk.Label(
            body,
            text="Ready",
            anchor="w",
            bg="#f3f5f8",
            fg="#4b5563",
            font=("Segoe UI", 9)
        )
        self.status_label.pack(fill="x", pady=(8, 0))

    def get_integer(self, key, label):
        value = self.entries[key].get().strip()
        if not value:
            raise ValueError(f"{label} is required.")
        try:
            number = int(value)
        except ValueError:
            raise ValueError(f"{label} must be a whole number.")
        return number

    def get_float(self, key, label):
        value = self.entries[key].get().strip()
        if not value:
            raise ValueError(f"{label} is required.")
        try:
            number = float(value)
        except ValueError:
            raise ValueError(f"{label} must be a number.")
        return number

    def add_product(self):
        try:
            product_id = self.get_integer("product_id", "Product ID")
            name = self.entries["name"].get().strip()
            price = self.get_float("price", "Price")
            quantity = self.get_integer("quantity", "Quantity")
            min_quantity = self.get_integer("min_quantity", "Minimum Quantity")

            if not name:
                raise ValueError("Product name is required.")
            if product_id <= 0:
                raise ValueError("Product ID must be greater than zero.")
            if price < 0 or quantity < 0 or min_quantity < 0:
                raise ValueError("Price and quantities cannot be negative.")

            added = self.inventory.add_product(
                product_id, name, price, quantity, min_quantity
            )

            if not added:
                messagebox.showwarning("Duplicate ID", "A product with this ID already exists.")
                return

            self.refresh_table()
            self.clear_fields()
            self.status_label.config(text=f"Product '{name}' added successfully.")
            messagebox.showinfo("Success", "Product added successfully.")

        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))

    def update_quantity(self):
        try:
            product_id = self.get_integer("product_id", "Product ID")
            new_quantity = self.get_integer("quantity", "New Quantity")

            if new_quantity < 0:
                raise ValueError("Quantity cannot be negative.")

            updated = self.inventory.update_quantity(product_id, new_quantity)

            if not updated:
                messagebox.showwarning("Not Found", "Product ID was not found.")
                return

            self.refresh_table()
            self.status_label.config(text=f"Quantity for product {product_id} updated.")
            messagebox.showinfo("Success", "Quantity updated successfully.")

        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))

    def delete_product(self):
        try:
            product_id = self.get_integer("product_id", "Product ID")
        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))
            return

        found_product = self.inventory.binary_search(product_id)
        if found_product is None:
            messagebox.showwarning("Not Found", "Product ID was not found.")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{found_product.name}'?"
        )
        if not confirm:
            return

        self.inventory.delete_product(product_id)
        self.refresh_table()
        self.clear_fields()
        self.status_label.config(text=f"Product {product_id} deleted.")
        messagebox.showinfo("Success", "Product deleted successfully.")

    def search_product(self):
        value = self.search_entry.get().strip()
        if not value:
            messagebox.showwarning("Missing ID", "Enter a Product ID to search.")
            return

        try:
            product_id = int(value)
        except ValueError:
            messagebox.showerror("Invalid ID", "Product ID must be a whole number.")
            return

        found_product = self.inventory.binary_search(product_id)

        self.clear_table()

        if found_product is None:
            self.status_label.config(text=f"No product found with ID {product_id}.")
            messagebox.showinfo("Search Result", "Product was not found.")
            return

        self.insert_product_row(found_product)
        self.status_label.config(text=f"Showing search result for product {product_id}.")

    def show_all(self):
        self.refresh_table()
        self.status_label.config(text="Showing all inventory products.")

    def show_low_stock(self):
        self.clear_table()
        low_products = self.inventory.show_low_stock()

        for item in low_products:
            self.insert_product_row(item)

        self.status_label.config(text=f"Low-stock products: {len(low_products)}")

    def refresh_table(self):
        self.clear_table()
        for item in self.inventory.list_inventory():
            self.insert_product_row(item)

    def insert_product_row(self, item):
        is_low = item.quantity <= item.min_quantity
        status = "LOW STOCK" if is_low else "Available"
        tag = "low" if is_low else "normal"

        self.table.insert(
            "",
            "end",
            values=(
                item.product_id,
                item.name,
                f"{item.price:g}",
                item.quantity,
                item.min_quantity,
                status
            ),
            tags=(tag,)
        )

    def clear_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

    def select_table_row(self, event=None):
        selected = self.table.selection()
        if not selected:
            return

        values = self.table.item(selected[0], "values")
        self.clear_fields()

        self.entries["product_id"].insert(0, values[0])
        self.entries["name"].insert(0, values[1])
        self.entries["price"].insert(0, values[2])
        self.entries["quantity"].insert(0, values[3])
        self.entries["min_quantity"].insert(0, values[4])

    def clear_fields(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryApp(root)
    root.mainloop()
# endregion
