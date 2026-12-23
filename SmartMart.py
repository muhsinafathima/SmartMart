
"""
~SmartMart~
Requirements:
 - Python 3.8+
 - tkinter (included with standard Python on most platforms)
 - mysql-connector-python (pip install mysql-connector-python)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector as ms
import datetime
import random
import traceback
import os

DB_CONFIG = dict(host="localhost", user="root", password=os.getenv("SMARTMART_DB_PASSWORD"), database="shopdb")

# ---------- DB CONNECTION ----------
con = ms.connect(**DB_CONFIG)
cur = con.cursor(buffered=True)

# ---------- Helper utilities ----------

def safe_fetchall(query, params=()):
    cur.execute(query, params)
    return cur.fetchall()

def safe_fetchone(query, params=()):
    cur.execute(query, params)
    return cur.fetchone()

def commit():
    try:
        con.commit()
    except Exception:
        con.rollback()
        raise

def parse_date(dstr):
    try:
        return datetime.datetime.strptime(dstr, "%Y-%m-%d").date()
    except Exception:
        return None

# ---------- GUI Application ----------
class ShopApp(tk.Tk):
    def delete_expired_announcements(self):
        try:
            cur.execute("DELETE FROM announcements WHERE expires_at IS NOT NULL AND expires_at < NOW()")
            commit()
        except Exception as e:
            print("Error deleting expired announcements:", e)

    def __init__(self):
        super().__init__()
        self.title("SmartMart")
        self.geometry("1100x700")
        self.logged_in_owner = None
        self.logged_in_customer = None
        self.customer_id = None

        self.create_widgets()

    def create_widgets(self):
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill=tk.BOTH, expand=True)

        # Tabs
        self.tab_login = ttk.Frame(self.nb)
        self.tab_owner = ttk.Frame(self.nb)
        self.tab_customer = ttk.Frame(self.nb)

        self.nb.add(self.tab_login, text="Login / Register")
        self.nb.add(self.tab_owner, text="Owner Dashboard")
        self.nb.add(self.tab_customer, text="Customer Dashboard")

        self.build_login_tab()
        self.build_owner_tab()
        self.build_customer_tab()

        # start with owner and customer tabs disabled
        self.nb.tab(self.tab_owner, state="disabled")
        self.nb.tab(self.tab_customer, state="disabled")

    # ===== Login/Register Tab =====
    def build_login_tab(self):
        frame = self.tab_login
        frm = ttk.Frame(frame, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        # Owner section
        owner_label = ttk.Label(frm, text="Owner", font=(None, 14, 'bold'))
        owner_label.grid(row=0, column=0, sticky=tk.W)

        ttk.Label(frm, text="Username:").grid(row=1, column=0, sticky=tk.W)
        self.owner_user = ttk.Entry(frm)
        self.owner_user.grid(row=1, column=1)

        ttk.Label(frm, text="Password:").grid(row=2, column=0, sticky=tk.W)
        self.owner_pass = ttk.Entry(frm, show="*")
        self.owner_pass.grid(row=2, column=1)

        ttk.Button(frm, text="Owner Login", command=self.owner_login).grid(row=3, column=0, pady=6)
        ttk.Button(frm, text="Register Owner", command=self.owner_register).grid(row=3, column=1)

        # Separator
        ttk.Separator(frm, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)

        # Customer section
        cust_label = ttk.Label(frm, text="Customer", font=(None, 14, 'bold'))
        cust_label.grid(row=5, column=0, sticky=tk.W)

        ttk.Label(frm, text="Username:").grid(row=6, column=0, sticky=tk.W)
        self.cust_user = ttk.Entry(frm)
        self.cust_user.grid(row=6, column=1)

        ttk.Label(frm, text="Password:").grid(row=7, column=0, sticky=tk.W)
        self.cust_pass = ttk.Entry(frm, show="*")
        self.cust_pass.grid(row=7, column=1)

        ttk.Button(frm, text="Customer Login", command=self.customer_login).grid(row=8, column=0, pady=6)
        ttk.Button(frm, text="Register Customer", command=self.customer_register).grid(row=8, column=1)

    # ===== Owner Tab =====
    def build_owner_tab(self):
        frame = self.tab_owner
        # Layout: left controls, right tabs for tables
        left = ttk.Frame(frame, width=280, padding=8)
        left.pack(side=tk.LEFT, fill=tk.Y)
        right = ttk.Frame(frame, padding=8)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Owner actions
        ttk.Label(left, text="Owner Controls", font=(None, 12, 'bold')).pack(anchor=tk.W, pady=(0, 8))
        actions = [("Add Product", self.gui_add_product),
                   ("Update Product", self.gui_update_product),
                   ("Delete Product", self.gui_delete_product),
                   ("View Products", self.refresh_products_table),
                   ("Stock Alerts", self.show_stock_alerts),
                   ("Expiry Alerts", self.show_expiry_alerts),
                   ("View Messages", self.refresh_messages_table),
                   ("View Orders", self.refresh_orders_table),
                   ("Modify Discounts", self.gui_modify_discount),
                   ("View Reviews", self.refresh_reviews_table),
                   ("Sales Analytics", self.gui_sales_analytics),
                   ("Post Announcement", self.gui_post_announcement),
                   ("Logout", self.owner_logout)]
        for t, cmd in actions:
            ttk.Button(left, text=t, command=cmd).pack(fill=tk.X, pady=3)

        # Right: Notebook for data tables
        self.owner_nb = ttk.Notebook(right)
        self.owner_nb.pack(fill=tk.BOTH, expand=True)

        # Products Tab
        self.prod_tab = ttk.Frame(self.owner_nb)
        self.owner_nb.add(self.prod_tab, text="Products")
        self.products_tree = self.make_tree(self.prod_tab, ["ID", "Name", "Price", "Qty", "MinQty", "Expiry"])

        # Messages Tab
        self.msg_tab = ttk.Frame(self.owner_nb)
        self.owner_nb.add(self.msg_tab, text="Messages")
        self.messages_tree = self.make_tree(self.msg_tab, ["ID", "From", "Message", "Reply"])
        ttk.Button(self.msg_tab, text="Reply Selected", command=self.gui_reply_message).pack(side=tk.BOTTOM, pady=6)

        # Orders Tab
        self.ord_tab = ttk.Frame(self.owner_nb)
        self.owner_nb.add(self.ord_tab, text="Orders")
        self.orders_tree = self.make_tree(self.ord_tab, ["OrderID", "Customer", "ProductID", "Qty", "Total", "OrderDate", "Status"])
        ttk.Button(self.ord_tab, text="Mark Shipped", command=self.gui_ship_order).pack(side=tk.BOTTOM, pady=6)

        # Discounts Tab
        self.disc_tab = ttk.Frame(self.owner_nb)
        self.owner_nb.add(self.disc_tab, text="Discounts")
        self.disc_tree = self.make_tree(self.disc_tab, ["Code", "Percent"])

        # Reviews Tab
        self.rev_tab = ttk.Frame(self.owner_nb)
        self.owner_nb.add(self.rev_tab, text="Reviews")
        self.reviews_tree = self.make_tree(self.rev_tab, ["ID", "Product", "Customer", "Rating", "Review", "Date"])

    # ===== Customer Tab =====
    def build_customer_tab(self):
        frame = self.tab_customer
        left = ttk.Frame(frame, width=320, padding=8)
        left.pack(side=tk.LEFT, fill=tk.Y)
        right = ttk.Frame(frame, padding=8)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        ttk.Label(left, text="Customer Actions", font=(None, 12, 'bold')).pack(anchor=tk.W, pady=(0, 8))
        cust_actions = [("List Products", self.refresh_products_table),
                        ("Add to Cart", self.gui_add_to_cart),
                        ("View Cart", self.gui_view_cart),
                        ("Checkout", self.gui_checkout),
                        ("Send Message", self.gui_send_message),
                        ("View Replies", self.gui_check_replies),
                        ("Order History", self.gui_view_history),
                        ("Search Products", self.gui_search_products),
                        ("Add Review", self.gui_add_review),
                        ("View Product Reviews", self.gui_view_product_reviews),
                        ("Cancel Order", self.gui_cancel_order),
                        ("Logout", self.customer_logout)]
        for t, cmd in cust_actions:
            ttk.Button(left, text=t, command=cmd).pack(fill=tk.X, pady=3)

        # Right: product browse + cart
        self.cust_nb = ttk.Notebook(right)
        self.cust_nb.pack(fill=tk.BOTH, expand=True)

        self.cust_products_tab = ttk.Frame(self.cust_nb)
        self.cust_nb.add(self.cust_products_tab, text="Products")
        self.cust_products_tree = self.make_tree(self.cust_products_tab, ["ID", "Name", "Price", "Qty"])

        self.cart_tab = ttk.Frame(self.cust_nb)
        self.cust_nb.add(self.cart_tab, text="Cart")
        self.cart_tree = self.make_tree(self.cart_tab, ["ProductID", "Name", "Price", "Quantity"])

        self.cust_history_tab = ttk.Frame(self.cust_nb)
        self.cust_nb.add(self.cust_history_tab, text="Order History")
        # bind tab changed for customer notebook -> auto-refresh history when its tab is selected
        self.cust_nb.bind("<<NotebookTabChanged>>", self._on_cust_tab_change)
        self.history_tree = self.make_tree(self.cust_history_tab, ["OrderID", "Total", "Date", "Product", "Qty", "Status"])

        def on_cust_tab_change(event):
            selected = event.widget.select()
            tab_text = event.widget.tab(selected, "text")
            if tab_text == "Order History" and self.logged_in_customer:
                self.gui_view_history()

        self.cust_nb.bind("<<NotebookTabChanged>>", on_cust_tab_change)

    # ===== Utility to build a Treeview table =====
    def make_tree(self, parent, columns):
        cols = columns
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True)
        tree = ttk.Treeview(frame, columns=cols, show='headings')
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, anchor=tk.W, width=100)
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        return tree

    def _on_cust_tab_change(self, event):
        """Called when the customer notebook tab changes. If Order History selected, refresh it."""
        try:
            # get active tab text
            selected = event.widget.select()
            tab_text = event.widget.tab(selected, "text")
        except Exception:
            return

        # If the user opened the Order History inner tab, refresh it (only if logged in)
        if tab_text == "Order History":
            if self.logged_in_customer:
                try:
                    self.gui_view_history()
                except Exception as e:
                    # swallow exceptions but print for debugging
                    print("Error auto-loading order history:", e)
            else:
                # ensure table is empty if not logged in
                for iid in self.history_tree.get_children():
                    self.history_tree.delete(iid)

    # ===== Owner actions implementations (GUI wrappers around your functions) =====
    def owner_register(self):
        u = self.owner_user.get().strip()
        p = self.owner_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Input needed", "Please provide username and password.")
            return
        try:
            cur.execute("INSERT INTO owners (username,password) VALUES (%s,%s)", (u, p))
            commit()
            messagebox.showinfo("Success", "Owner registered successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not register owner.\n{e}")

    def owner_login(self):
        u = self.owner_user.get().strip()
        p = self.owner_pass.get().strip()
        cur.execute("SELECT * FROM owners WHERE username=%s AND password=%s", (u, p))
        r = cur.fetchone()
        if r:
            self.logged_in_owner = u
            messagebox.showinfo("Welcome", "Owner login successful")
            # enable owner tab and switch
            self.nb.tab(self.tab_owner, state="normal")
            self.nb.select(self.tab_owner)
            self.refresh_products_table()
            self.refresh_messages_table()
            self.refresh_orders_table()
            self.refresh_discounts_table()
            self.refresh_reviews_table()
            self.delete_expired_announcements()
            self.owner_nb.select(self.prod_tab)
        else:
            messagebox.showerror("Invalid", "Invalid credentials")

    def owner_logout(self):
        self.logged_in_owner = None
        self.nb.tab(self.tab_owner, state="disabled")
        self.nb.select(self.tab_login)

    def gui_add_product(self):
        try:
            dlg = tk.Toplevel(self)
            dlg.title("Add Product")
            entries = {}
            labels = [("Name", "name"), ("Price", "price"), ("Quantity", "qty"), ("Min Qty", "min_qty"), ("Expiry YYYY-MM-DD", "expiry")]
            for i, (lab, key) in enumerate(labels):
                ttk.Label(dlg, text=lab).grid(row=i, column=0, sticky=tk.W, padx=4, pady=2)
                e = ttk.Entry(dlg)
                e.grid(row=i, column=1, padx=4, pady=2)
                entries[key] = e

            def submit():
                name = entries['name'].get().strip()
                price = float(entries['price'].get())
                qty = int(entries['qty'].get())
                minq = int(entries['min_qty'].get())
                expiry = parse_date(entries['expiry'].get())
                cur.execute("INSERT INTO products (name, price, qty, min_qty, expiry_date) VALUES (%s,%s,%s,%s,%s)",
                            (name, price, qty, minq, expiry))
                commit()
                messagebox.showinfo("Added", f"Product '{name}' added")
                dlg.destroy()
                self.refresh_products_table()

            ttk.Button(dlg, text="Add", command=submit).grid(row=len(labels), column=0, columnspan=2, pady=6)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def gui_update_product(self):
        sel = self.products_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a product from the Products table")
            return
        item = self.products_tree.item(sel[0])['values']
        pid = item[0]
        dlg = tk.Toplevel(self)
        dlg.title("Update Product")
        cur.execute("SELECT name,price,qty,min_qty,expiry_date FROM products WHERE id=%s", (pid,))
        row = cur.fetchone()
        labels = [("Name", "name"), ("Price", "price"), ("Quantity", "qty"), ("Min Qty", "min_qty"), ("Expiry YYYY-MM-DD", "expiry")]
        entries = {}
        for i, (lab, key) in enumerate(labels):
            ttk.Label(dlg, text=lab).grid(row=i, column=0, sticky=tk.W, padx=4, pady=2)
            e = ttk.Entry(dlg)
            e.grid(row=i, column=1, padx=4, pady=2)
            entries[key] = e
        entries['name'].insert(0, row[0])
        entries['price'].insert(0, str(row[1]))
        entries['qty'].insert(0, str(row[2]))
        entries['min_qty'].insert(0, str(row[3]))
        entries['expiry'].insert(0, str(row[4]) if row[4] else '')

        def submit():
            try:
                n = entries['name'].get().strip()
                pr = float(entries['price'].get())
                q = int(entries['qty'].get())
                m = int(entries['min_qty'].get())
                e = parse_date(entries['expiry'].get().strip())
                cur.execute("""
                    UPDATE products SET name=%s, price=%s, qty=%s, min_qty=%s, expiry_date=%s WHERE id=%s
                """, (n, pr, q, m, e, pid))
                commit()
                messagebox.showinfo("Updated", "Product updated")
                dlg.destroy()
                self.refresh_products_table()
            except Exception as ex:
                messagebox.showerror("Error", str(ex))
        ttk.Button(dlg, text="Update", command=submit).grid(row=len(labels), column=0, columnspan=2, pady=6)

    def gui_delete_product(self):
        sel = self.products_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a product in Products tab")
            return
        item = self.products_tree.item(sel[0])['values']
        pid = item[0]
        if messagebox.askyesno("Confirm", "Delete product ID %s?" % pid):
            cur.execute("DELETE FROM products WHERE id=%s", (pid,))
            commit()
            messagebox.showinfo("Deleted", "Product deleted")
            self.refresh_products_table()

    def refresh_products_table(self):
        # owner and customer view slightly different; both call this
        for t in (self.products_tree, self.cust_products_tree):
            for i in t.get_children():
                t.delete(i)
        rows = safe_fetchall("SELECT id,name,price,qty,min_qty,expiry_date FROM products")
        for r in rows:
            self.products_tree.insert('', 'end', values=r)
            # customer products: show only qty>0
            if r[3] and r[3] > 0:
                self.cust_products_tree.insert('', 'end', values=(r[0], r[1], r[2], r[3]))
        # make sure correct tab is visible
        if self.logged_in_owner:
            self.owner_nb.select(self.prod_tab)
        elif self.logged_in_customer:
            self.cust_nb.select(self.cust_products_tab)

    def show_stock_alerts(self):
        rows = safe_fetchall("SELECT name, qty, min_qty FROM products")
        alerts = []
        for r in rows:
            if r[1] == 0:
                alerts.append(f"{r[0]} OUT OF STOCK")
            elif r[1] <= r[2]:
                alerts.append(f"{r[0]} LOW STOCK (Qty: {r[1]})")
        if alerts:
            messagebox.showwarning("Stock Alerts", "\n".join(alerts))
        else:
            messagebox.showinfo("Stock Alerts", "No Stock Alerts.")

    def show_expiry_alerts(self):
        rows = safe_fetchall("SELECT name, expiry_date FROM products")
        alerts = []
        today = datetime.date.today()
        for r in rows:
            if r[1]:
                days_left = (r[1] - today).days
                if days_left < 0:
                    alerts.append(f"{r[0]} EXPIRED on {r[1]}")
                elif days_left <= 3:
                    alerts.append(f"{r[0]} About to expire in {days_left} days (Expiry: {r[1]})")
        if alerts:
            messagebox.showwarning("Expiry Alerts", "\n".join(alerts))
        else:
            messagebox.showinfo("Expiry Alerts", "No Expiry Alerts.")

    # Messages
    def refresh_messages_table(self):
        t = self.messages_tree
        for i in t.get_children():
            t.delete(i)
        rows = safe_fetchall("SELECT id, customer, message, reply FROM messages")
        for r in rows:
            t.insert('', 'end', values=r)
        if self.logged_in_owner:
            self.owner_nb.select(self.msg_tab)

    def gui_reply_message(self):
        sel = self.messages_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a message")
            return
        item = self.messages_tree.item(sel[0])['values']
        mid = item[0]
        reply = self.ask_string("Reply", "Reply message:")
        if reply is None:
            return
        cur.execute("UPDATE messages SET reply=%s WHERE id=%s", (reply, mid))
        commit()
        messagebox.showinfo("Sent", "Reply saved")
        self.refresh_messages_table()

    # Orders
    def refresh_orders_table(self):
        t = self.orders_tree
        for i in t.get_children():
            t.delete(i)
        rows = safe_fetchall('''SELECT orders.id AS order_id, customer, product_id, qty, total, order_date, status
                                FROM order_items,orders
                                WHERE order_id=orders.id''')
        for r in rows:
            t.insert('', 'end', values=r)
        if self.logged_in_owner:
            self.owner_nb.select(self.ord_tab)

    def gui_ship_order(self):
        sel = self.orders_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an order row")
            return
        item = self.orders_tree.item(sel[0])['values']
        oid = item[0]
        cur.execute("UPDATE orders SET status='shipped' WHERE id=%s", (oid,))
        commit()
        messagebox.showinfo("Shipped", "Order marked as shipped")
        self.refresh_orders_table()

    # Discounts
    def refresh_discounts_table(self):
        t = self.disc_tree
        for i in t.get_children():
            t.delete(i)
        rows = safe_fetchall("SELECT code, discount FROM discounts")
        for r in rows:
            t.insert('', 'end', values=r)

    def gui_modify_discount(self):
        # Switch to Discounts tab
        self.owner_nb.select(self.disc_tab)

        # Popup window
        dlg = tk.Toplevel(self)
        dlg.title("Manage Discounts")
        dlg.geometry("350x250")
        dlg.transient(self)
        dlg.grab_set()

        ttk.Label(dlg, text="Discount Code:").grid(row=0, column=0, sticky=tk.W, padx=4, pady=4)
        code_entry = ttk.Entry(dlg)
        code_entry.grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(dlg, text="Discount Percent:").grid(row=1, column=0, sticky=tk.W, padx=4, pady=4)
        percent_entry = ttk.Entry(dlg)
        percent_entry.grid(row=1, column=1, padx=4, pady=4)

        # Auto-fill fields when selecting a discount
        def on_select(event):
            sel = self.disc_tree.selection()
            if sel:
                values = self.disc_tree.item(sel[0])['values']
                code_entry.delete(0, tk.END)
                code_entry.insert(0, values[0])
                percent_entry.delete(0, tk.END)
                percent_entry.insert(0, str(values[1]))

        self.disc_tree.bind("<<TreeviewSelect>>", on_select)

        def add_discount():
            code = code_entry.get().strip()
            try:
                disc = float(percent_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Enter valid discount percent")
                return
            if not code:
                messagebox.showwarning("Input", "Enter a discount code")
                return
            try:
                cur.execute("INSERT INTO discounts (code, discount) VALUES (%s,%s)", (code, disc))
                commit()
                messagebox.showinfo("Added", f"Discount '{code}' added")
                self.refresh_discounts_table()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def modify_discount():
            code = code_entry.get().strip()
            try:
                disc = float(percent_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Enter valid discount percent")
                return
            if not code:
                messagebox.showwarning("Input", "Enter a discount code")
                return
            cur.execute("UPDATE discounts SET discount=%s WHERE code=%s", (disc, code))
            if cur.rowcount:
                commit()
                messagebox.showinfo("Modified", f"Discount '{code}' modified")
            else:
                messagebox.showwarning("Not found", f"No discount with code '{code}' found")
            self.refresh_discounts_table()

        def delete_discount():
            code = code_entry.get().strip()
            if not code:
                messagebox.showwarning("Input", "Enter a discount code")
                return
            cur.execute("DELETE FROM discounts WHERE code=%s", (code,))
            if cur.rowcount:
                commit()
                messagebox.showinfo("Deleted", f"Discount '{code}' deleted")
            else:
                messagebox.showwarning("Not found", f"No discount with code '{code}' found")
            self.refresh_discounts_table()

        ttk.Button(dlg, text="Add", command=add_discount).grid(row=2, column=0, padx=4, pady=8, sticky="ew")
        ttk.Button(dlg, text="Modify", command=modify_discount).grid(row=2, column=1, padx=4, pady=8, sticky="ew")
        ttk.Button(dlg, text="Delete", command=delete_discount).grid(row=3, column=0, columnspan=2, padx=4, pady=8, sticky="ew")

    # Reviews
    def refresh_reviews_table(self):
        t = self.reviews_tree
        for i in t.get_children():
            t.delete(i)
        cur.execute("""
            SELECT r.id, p.name, r.customer, r.rating, r.review, r.review_date
            FROM reviews r JOIN products p ON r.product_id = p.id
            ORDER BY r.review_date DESC
        """)
        rows = cur.fetchall()
        for r in rows:
            t.insert('', 'end', values=r)
        if self.logged_in_owner:
            self.owner_nb.select(self.rev_tab)

    # Sales analytics (simple)
    def gui_sales_analytics(self):
        try:
            cur.execute("SELECT SUM(total) FROM orders")
            total_sales = cur.fetchone()[0] or 0
            cur.execute("SELECT COUNT(*) FROM orders")
            total_orders = cur.fetchone()[0] or 0
            avg_order = total_sales / total_orders if total_orders else 0

            # Top products
            cur.execute('''SELECT p.name, SUM(oi.qty) AS total_qty, SUM(oi.qty * p.price) AS total_sales
                           FROM order_items oi
                           JOIN products p ON oi.product_id=p.id
                           GROUP BY p.id ORDER BY total_sales DESC LIMIT 5''')
            rows = cur.fetchall()

            # --- UI Window ---
            dlg = tk.Toplevel(self)
            dlg.title("\U0001F4CA Sales Analytics")
            dlg.geometry("500x400")
            dlg.configure(bg="#f8f9fa")
            dlg.resizable(False, False)

            ttk.Label(dlg, text="Sales Summary", font=("Segoe UI", 14, "bold"), background="#f8f9fa").pack(pady=(10, 4))

            summary_frame = ttk.Frame(dlg, padding=10)
            summary_frame.pack(fill=tk.X)

            ttk.Label(summary_frame, text=f"\U0001F4B0 Total Sales: \u20b9{total_sales:.2f}", font=("Segoe UI", 11)).pack(anchor="w")
            ttk.Label(summary_frame, text=f"\U0001F4E6 Total Orders: {total_orders}", font=("Segoe UI", 11)).pack(anchor="w")
            ttk.Label(summary_frame, text=f"\U0001F4C8 Average Order Value: \u20b9{avg_order:.2f}", font=("Segoe UI", 11)).pack(anchor="w")

            ttk.Separator(dlg, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10)

            ttk.Label(dlg, text="Top Products", font=("Segoe UI", 13, "bold"), background="#f8f9fa").pack(pady=(10, 5))

            # Table for top products
            table_frame = ttk.Frame(dlg)
            table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

            columns = ("Product", "Units Sold", "Sales (\u20b9)")
            tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=5)
            for c in columns:
                tree.heading(c, text=c)
                tree.column(c, anchor="w", width=140)
            for r in rows:
                tree.insert("", "end", values=(r[0], int(r[1]), f"\u20b9{r[2]:.2f}"))
            tree.pack(fill=tk.BOTH, expand=True)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def gui_post_announcement(self):
        dlg = tk.Toplevel(self)
        dlg.title("\U0001F4E3 Post New Announcement")
        dlg.geometry("450x380")
        dlg.resizable(False, False)
        dlg.configure(bg="#f8fafc")
        dlg.transient(self)
        dlg.grab_set()

        ttk.Label(dlg, text="Post Announcement", font=("Segoe UI", 14, "bold")).pack(pady=(15, 10))

        form = ttk.Frame(dlg, padding=12)
        form.pack(fill=tk.BOTH, expand=True)

        # --- Title ---
        ttk.Label(form, text="Title:").grid(row=0, column=0, sticky=tk.W, pady=4)
        title_entry = ttk.Entry(form, width=45)
        title_entry.grid(row=0, column=1, pady=4)

        # --- Message Body ---
        ttk.Label(form, text="Message:").grid(row=1, column=0, sticky=tk.NW, pady=4)
        body_text = tk.Text(form, width=40, height=8, wrap="word", relief="solid", borderwidth=1)
        body_text.grid(row=1, column=1, pady=4)

        # --- Duration ---
        ttk.Label(form, text="Visible for (hours):").grid(row=2, column=0, sticky=tk.W, pady=(8, 4))
        duration_spin = ttk.Spinbox(form, from_=1, to=168, width=10)
        duration_spin.grid(row=2, column=1, sticky=tk.W, pady=(8, 4))
        duration_spin.set(24)

        # --- Buttons ---
        btn_frame = ttk.Frame(dlg)
        btn_frame.pack(pady=12)

        def post_announcement():
            title = title_entry.get().strip()
            body = body_text.get("1.0", tk.END).strip()
            try:
                duration = int(duration_spin.get())
            except ValueError:
                messagebox.showwarning("Invalid Input", "Please enter a valid number of hours.")
                return

            if not title or not body:
                messagebox.showwarning("Missing Info", "Please fill in both title and message.")
                return

            now = datetime.datetime.now()
            expires = now + datetime.timedelta(hours=duration)

            try:
                cur.execute(
                    "INSERT INTO announcements (title, body, expires_at) VALUES (%s, %s, %s)",
                    (title, body, expires)
                )
                commit()
                messagebox.showinfo("Success", f"\u2705 Announcement posted!\nExpires at {expires.strftime('%Y-%m-%d %H:%M')}")
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Could not post announcement:\n{e}")

        ttk.Button(btn_frame, text="Post Announcement", command=post_announcement).pack(side=tk.LEFT, padx=8)
        ttk.Button(btn_frame, text="Cancel", command=dlg.destroy).pack(side=tk.LEFT, padx=8)

    # ===== Customer actions =====
    def customer_register(self):
        u = self.cust_user.get().strip()
        p = self.cust_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Input needed", "Please provide username and password")
            return
        try:
            cur.execute("INSERT INTO customers (username,password) VALUES (%s,%s)", (u, p))
            commit()
            messagebox.showinfo("OK", "Customer registered")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def customer_login(self):
        u = self.cust_user.get().strip()
        p = self.cust_pass.get().strip()
        cur.execute("SELECT * FROM customers WHERE username=%s AND password=%s", (u, p))
        r = cur.fetchone()
        if r:
            self.logged_in_customer = u
            self.customer_id = r[0]
            messagebox.showinfo("Welcome", "Customer login successful")
            self.nb.tab(self.tab_customer, state="normal")
            self.nb.select(self.tab_customer)
            self.refresh_products_table()
            self.refresh_cart()
            self.delete_expired_announcements()
            self.gui_view_announcements()
        else:
            messagebox.showerror("Invalid", "Invalid credentials")

    def customer_logout(self):
        self.logged_in_customer = None
        self.customer_id = None
        self.nb.tab(self.tab_customer, state="disabled")
        self.nb.select(self.tab_login)

    def ask_input(self, title, prompt, kind="string", initialvalue="", minvalue=None, maxvalue=None):
        """Cross-platform replacement for tkinter.simpledialog prompts."""
        dlg = tk.Toplevel(self)
        dlg.title(title)
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.grab_set()
        result = {"value": None}

        ttk.Label(dlg, text=prompt, font=(None, 11), wraplength=360).pack(
            padx=20, pady=(18, 8)
        )
        entry = ttk.Entry(dlg, width=38)
        entry.pack(padx=20, pady=5)
        if initialvalue is not None:
            entry.insert(0, str(initialvalue))

        def submit():
            raw = entry.get()
            try:
                if kind == "integer":
                    value = int(raw)
                elif kind == "float":
                    value = float(raw)
                else:
                    value = raw
                if kind in ("integer", "float"):
                    if minvalue is not None and value < minvalue:
                        raise ValueError
                    if maxvalue is not None and value > maxvalue:
                        raise ValueError
            except ValueError:
                limits = ""
                if minvalue is not None and maxvalue is not None:
                    limits = f" Enter a value from {minvalue} to {maxvalue}."
                elif minvalue is not None:
                    limits = f" Enter a value of at least {minvalue}."
                elif maxvalue is not None:
                    limits = f" Enter a value no greater than {maxvalue}."
                messagebox.showwarning("Invalid Input", "Please enter a valid value." + limits, parent=dlg)
                entry.focus_set()
                entry.selection_range(0, tk.END)
                return
            result["value"] = value
            dlg.destroy()

        def cancel():
            dlg.destroy()

        buttons = ttk.Frame(dlg)
        buttons.pack(pady=14)
        ttk.Button(buttons, text="OK", command=submit).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons, text="Cancel", command=cancel).pack(side=tk.LEFT, padx=5)
        dlg.bind("<Return>", lambda event: submit())
        dlg.bind("<Escape>", lambda event: cancel())
        dlg.protocol("WM_DELETE_WINDOW", cancel)
        entry.focus_set()
        self.wait_window(dlg)
        return result["value"]

    def ask_string(self, title, prompt, initialvalue=""):
        return self.ask_input(title, prompt, "string", initialvalue)

    def ask_integer(self, title, prompt, initialvalue=None, minvalue=None, maxvalue=None):
        return self.ask_input(title, prompt, "integer", "" if initialvalue is None else initialvalue, minvalue, maxvalue)

    def ask_float(self, title, prompt, initialvalue=None, minvalue=None, maxvalue=None):
        return self.ask_input(title, prompt, "float", "" if initialvalue is None else initialvalue, minvalue, maxvalue)

    def ask_quantity(self):
        dlg = tk.Toplevel(self)
        dlg.title("Enter Quantity")
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.grab_set()

        result = {"value": None}

        ttk.Label(dlg, text="Enter quantity:", font=(None, 11)).pack(
            padx=20, pady=(20, 8)
        )

        entry = ttk.Entry(dlg, width=15)
        entry.pack(padx=20, pady=5)
        entry.insert(0, "1")

        def submit():
            try:
                qty = int(entry.get())
                if qty < 1:
                    raise ValueError
            except ValueError:
                messagebox.showwarning(
                    "Invalid Quantity",
                    "Please enter a whole number greater than zero.",
                    parent=dlg
                )
                entry.focus_set()
                entry.selection_range(0, tk.END)
                return

            result["value"] = qty
            dlg.destroy()

        def cancel():
            dlg.destroy()

        buttons = ttk.Frame(dlg)
        buttons.pack(pady=15)
        ttk.Button(buttons, text="Add", command=submit).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons, text="Cancel", command=cancel).pack(side=tk.LEFT, padx=5)

        dlg.bind("<Return>", lambda event: submit())
        dlg.bind("<Escape>", lambda event: cancel())
        dlg.protocol("WM_DELETE_WINDOW", cancel)

        entry.focus_set()
        self.wait_window(dlg)
        return result["value"]

    def gui_add_to_cart(self):
        if not self.logged_in_customer:
            messagebox.showwarning("Login", "Please login as customer")
            return
        sel = self.cust_products_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a product")
            return
        item = self.cust_products_tree.item(sel[0])['values']
        pid = item[0]
        qty = self.ask_quantity()
        if qty is None:
            return
        # check stock
        cur.execute("SELECT qty, name FROM products WHERE id=%s", (pid,))
        prod = cur.fetchone()
        if not prod:
            messagebox.showerror("Error", "Product not found")
            return
        if qty > prod[0]:
            messagebox.showwarning("Stock", "Not enough stock")
            return
        # upsert into carts
        cur.execute("SELECT quantity FROM carts WHERE customer=%s AND product_id=%s", (self.logged_in_customer, pid))
        exists = cur.fetchone()
        if exists:
            newq = exists[0] + qty
            cur.execute("UPDATE carts SET quantity=%s WHERE customer=%s AND product_id=%s", (newq, self.logged_in_customer, pid))
        else:
            cur.execute("INSERT INTO carts (customer, product_id, quantity) VALUES (%s,%s,%s)", (self.logged_in_customer, pid, qty))
        commit()
        messagebox.showinfo("Added", "Added to cart")
        self.refresh_cart()

    def refresh_cart(self):
        for i in self.cart_tree.get_children():
            self.cart_tree.delete(i)
        if not self.logged_in_customer:
            return
        cur.execute("""SELECT c.product_id, p.name, p.price, c.quantity
                       FROM carts c JOIN products p ON c.product_id=p.id WHERE c.customer=%s""", (self.logged_in_customer,))
        rows = cur.fetchall()
        for r in rows:
            self.cart_tree.insert('', 'end', values=r)

    def gui_view_cart(self):
        self.refresh_cart()
        # select cart tab
        self.cust_nb.select(self.cart_tab)

    def apply_discount_gui(self, total):
        # apply pending discount if present
        cur.execute("SELECT discount_percent FROM pending_discounts WHERE customer=%s", (self.logged_in_customer,))
        pending = cur.fetchone()
        if pending:
            discount_percent = pending[0]
            discount_amount = total * discount_percent / 100
            total -= discount_amount
            cur.execute("DELETE FROM pending_discounts WHERE customer=%s", (self.logged_in_customer,))
            commit()
            messagebox.showinfo("Pending Discount Applied", f"{discount_percent}% OFF (-\u20b9{discount_amount:.2f})")
        # ask for code
        code = self.ask_string("Discount code", "Enter discount code (or leave blank):")
        if not code:
            return total
        cur.execute("SELECT discount FROM discounts WHERE code=%s", (code,))
        rc = cur.fetchone()
        if rc:
            discount_rate = rc[0]
            discount_amount = total * discount_rate / 100
            messagebox.showinfo("Discount Applied", f"{discount_rate}% OFF (-\u20b9{discount_amount:.2f})")
            return total - discount_amount
        else:
            messagebox.showwarning("Invalid", "Invalid code")
            return total

    def gui_checkout(self):
        if not self.logged_in_customer:
            messagebox.showwarning("Login", "Please login as customer")
            return
        # compute total
        cur.execute("""SELECT c.product_id, p.name, p.price, c.quantity
FROM carts c JOIN products p ON c.product_id=p.id WHERE c.customer=%s""", (self.logged_in_customer,))
        items = cur.fetchall()
        if not items:
            messagebox.showwarning("Empty", "Cart is empty")
            return
        total = sum([r[2] * r[3] for r in items])
        # apply discount
        new_total = self.apply_discount_gui(total)
        # create order row
        cur.execute("""INSERT INTO orders (customer, total, order_date)
VALUES (%s,%s,%s)""", (self.logged_in_customer, new_total, datetime.datetime.now()))
        order_id = cur.lastrowid
        # move items
        for pid, name, price, qty in items:
            cur.execute("INSERT INTO order_items (order_id, product_id, qty) VALUES (%s,%s,%s)", (order_id, pid, qty))
            cur.execute("UPDATE products SET qty = qty - %s WHERE id = %s", (qty, pid))
        # clear cart
        cur.execute("DELETE FROM carts WHERE customer=%s", (self.logged_in_customer,))
        commit()
        messagebox.showinfo("Order Placed", f"Order placed! Total: \u20b9{new_total:.2f}")
        # prize logic: exactly as original (free prize or discount)
        if new_total >= 500:
            prize = random.choice(["Free Chocolate", "10% Discount Next Order", "Surprise Gift"])
            if prize == 'Free Chocolate':
                cur.execute("SELECT id FROM products WHERE name=%s", ("chocolate",))
                r = cur.fetchone()
                if r:
                    pid = r[0]
                    cur.execute("INSERT INTO order_items (order_id, product_id, qty) VALUES (%s,%s,%s)", (order_id, pid, 1))
                    cur.execute("UPDATE products SET qty = qty - 1 WHERE id=%s", (pid,))
                    commit()
                    messagebox.showinfo("Lucky Prize", "You won a Free Chocolate!")
            elif prize == 'Surprise Gift':
                cur.execute("SELECT id FROM products WHERE name=%s", ("Surprise Gift",))
                r = cur.fetchone()
                if r:
                    pid = r[0]
                    cur.execute("INSERT INTO order_items (order_id, product_id, qty) VALUES (%s,%s,%s)", (order_id, pid, 1))
                    cur.execute("UPDATE products SET qty = qty - 1 WHERE id=%s", (pid,))
                    commit()
                    messagebox.showinfo("Lucky Prize", "You won a Surprise Gift!")
            else:
                # pending 10% discount for next order (one time)
                cur.execute("REPLACE INTO pending_discounts (customer, discount_percent) VALUES (%s,%s)", (self.logged_in_customer, 10))
                commit()
                messagebox.showinfo("Lucky Prize", "You won 10% OFF on next order!")
        # Orders can only be cancelled within 30 minutes (handled in cancel)
        self.refresh_cart()
        self.refresh_products_table()
        self.refresh_orders_table()

    def gui_send_message(self):
        if not self.logged_in_customer:
            messagebox.showwarning("Login", "Please login as customer")
            return
        msg = self.ask_string("Message", "Enter message to owner:")
        if not msg:
            return
        cur.execute("INSERT INTO messages (customer, message) VALUES (%s,%s)", (self.logged_in_customer, msg))
        commit()
        messagebox.showinfo("Sent", "Message sent")
        self.refresh_messages_table()

    def gui_check_replies(self):
        if not self.logged_in_customer:
            messagebox.showwarning("Login", "Please login as customer")
            return
        cur.execute("SELECT message, reply FROM messages WHERE customer=%s", (self.logged_in_customer,))
        rows = cur.fetchall()
        if not rows:
            messagebox.showinfo("No messages", "You have not sent messages yet")
            return
        text = "\n".join([f"Q: {r[0]}\nA: {r[1] if r[1] else 'No reply yet'}\n" for r in rows])
        messagebox.showinfo("Messages & Replies", text)

    def gui_view_history(self):
        for i in self.history_tree.get_children():
            self.history_tree.delete(i)
        cur.execute("""
            SELECT orders.id, total, order_date, products.name, order_items.qty, status
            FROM orders JOIN order_items ON orders.id=order_items.order_id JOIN products ON order_items.product_id=products.id
            WHERE customer=%s ORDER BY order_date DESC
        """, (self.logged_in_customer,))
        rows = cur.fetchall()
        for r in rows:
            self.history_tree.insert('', 'end', values=r)
        self.cust_nb.select(self.cust_history_tab)

    def gui_search_products(self):
        choice = (self.ask_string("Search", "Search by (name/price):") or "").lower()
        if choice == 'name':
            keyword = self.ask_string("Name", "Enter product name:")
            cur.execute("SELECT * FROM products WHERE name LIKE %s", ("%" + keyword + "%",))
            rows = cur.fetchall()
        elif choice == 'price':
            mn = self.ask_float("Min", "Min price:")
            mx = self.ask_float("Max", "Max price:")
            cur.execute("SELECT * FROM products WHERE price BETWEEN %s AND %s", (mn, mx))
            rows = cur.fetchall()
        else:
            messagebox.showwarning("Invalid", "Invalid choice")
            return
        if not rows:
            messagebox.showinfo("No results", "No products found")
            return
        # show in a temporary dialog
        dlg = tk.Toplevel(self)
        dlg.title("Search Results")
        tr = self.make_tree(dlg, ["ID", "Name", "Price", "Qty", "MinQty", "Expiry"])
        for r in rows:
            tr.insert('', 'end', values=r)

    def gui_add_review(self):
        if not self.logged_in_customer:
            messagebox.showwarning("Login", "Please login")
            return
        # select product from product tree
        sel = self.cust_products_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a product to review")
            return
        item = self.cust_products_tree.item(sel[0])['values']
        pid = item[0]
        # check if customer ordered this product before
        cur.execute("""SELECT id FROM order_items
WHERE product_id=%s AND order_id
IN (SELECT id FROM orders WHERE customer=%s)""", (pid, self.logged_in_customer))
        if not cur.fetchone():
            messagebox.showwarning("Not eligible", "You have not ordered this item before")
            return
        rating = self.ask_integer("Rating", "Enter rating (1-5):", minvalue=1, maxvalue=5)
        review = self.ask_string("Review", "Enter optional review:")
        cur.execute("""INSERT INTO reviews (product_id, customer, rating, review, review_date)
VALUES (%s,%s,%s,%s,%s)""", (pid, self.logged_in_customer, rating, review, datetime.datetime.now()))
        commit()
        messagebox.showinfo("Thanks", "Review added")

    def gui_view_product_reviews(self):
        sel = self.cust_products_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a product")
            return
        item = self.cust_products_tree.item(sel[0])['values']
        pid = item[0]
        cur.execute("SELECT customer, rating, review, review_date FROM reviews WHERE product_id=%s ORDER BY review_date DESC", (pid,))
        rows = cur.fetchall()
        if not rows:
            messagebox.showinfo("No reviews", "No reviews yet")
            return
        text = "\n\n".join([f"{r[0]} rated {r[1]}\u2606 on {r[3].strftime('%Y-%m-%d %H:%M')}\n{'Review: ' + r[2] if r[2] else ''}" for r in rows])
        messagebox.showinfo("Reviews", text)

    def gui_cancel_order(self):
        if not self.logged_in_customer:
            messagebox.showwarning("Login", "Please login")
            return
        cur.execute("SELECT id, total, order_date, status FROM orders WHERE customer=%s ORDER BY order_date DESC", (self.logged_in_customer,))
        rows = cur.fetchall()
        if not rows:
            messagebox.showinfo("No orders", "You have no orders")
            return
        # show selection dialog
        options = [f"{r[0]}: \u20b9{r[1]} - {r[2]} - {r[3]}" for r in rows]
        choice = self.ask_string("Cancel Order", "Enter Order ID to cancel (see console/list):")
        if not choice:
            return
        try:
            oid = int(choice)
        except Exception:
            messagebox.showerror("Invalid", "Invalid ID")
            return
        cur.execute("SELECT status, order_date FROM orders WHERE id=%s AND customer=%s", (oid, self.logged_in_customer))
        ok = cur.fetchone()
        if not ok:
            messagebox.showerror("Not found", "Order not found")
            return
        status, od = ok
        if status != 'placed':
            messagebox.showwarning("Cannot", "Cannot cancel - already being processed")
            return
        time_diff = datetime.datetime.now() - od
        if time_diff.total_seconds() > 60 * 30:
            messagebox.showwarning("Too late", "Cancellation window passed (30 minutes)")
            return
        # revert stock
        cur.execute("SELECT product_id, qty FROM order_items WHERE order_id=%s", (oid,))
        items = cur.fetchall()
        for pid, qty in items:
            cur.execute("UPDATE products SET qty = qty + %s WHERE id=%s", (qty, pid))
        cur.execute("UPDATE orders SET status='cancelled' WHERE id=%s", (oid,))
        commit()
        messagebox.showinfo("Cancelled", "Order cancelled and stock restored")
        self.refresh_products_table()
        self.refresh_orders_table()

    def gui_view_announcements(self):
        self.delete_expired_announcements()
        cur.execute("SELECT title, body, created_at FROM announcements WHERE active=TRUE ORDER BY created_at DESC")
        rows = cur.fetchall()
        if rows:
            text = "\n\n".join([f"{r[2]} - {r[0]}: {r[1]}" for r in rows])
            messagebox.showinfo("Announcements", text)


if __name__ == '__main__':
    try:
        app = ShopApp()
        app.mainloop()
    except Exception as e:
        traceback.print_exc()
        messagebox.showerror("Fatal Error", str(e))
