import os
import io
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QPushButton, QTableWidget,
    QHeaderView, QTableWidgetItem, QLabel, QGroupBox,
    QTextEdit, QFrame, QDialog, QFormLayout, QMessageBox,
    QTabWidget, QSpinBox, QDoubleSpinBox, QDialogButtonBox,
    QScrollArea, QGridLayout, QListWidget, QListWidgetItem,
    QMenu, QAbstractItemView, QSplitter, QToolBar, QFileDialog
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPixmap, QIcon, QAction
from client import ShopClient

# ================= AUTH DIALOG =================
class AuthDialog(QDialog):
    def __init__(self, client: ShopClient, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Shop Login")
        self.resize(350, 400)
        self.client = client
        self.auth_data = None 

        self.layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        self.layout.addWidget(self.tabs)
        
        # Login
        self.login_widget = QWidget()
        self.login_layout = QFormLayout(self.login_widget)
        self.login_email = QLineEdit()
        self.login_pass = QLineEdit()
        self.login_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.btn_login = QPushButton("Login")
        self.btn_login.clicked.connect(self.do_login)
        self.login_layout.addRow("Email:", self.login_email)
        self.login_layout.addRow("Password:", self.login_pass)
        self.login_layout.addRow(self.btn_login)
        self.tabs.addTab(self.login_widget, "Login")
        
        # Register
        self.reg_widget = QWidget()
        self.reg_layout = QFormLayout(self.reg_widget)
        self.reg_email = QLineEdit()
        self.reg_pass = QLineEdit()
        self.reg_first = QLineEdit()
        self.reg_last = QLineEdit()
        self.btn_reg = QPushButton("Register")
        self.btn_reg.clicked.connect(self.do_register)
        self.reg_layout.addRow("Email:", self.reg_email)
        self.reg_layout.addRow("Password:", self.reg_pass)
        self.reg_layout.addRow("First Name:", self.reg_first)
        self.reg_layout.addRow("Last Name:", self.reg_last)
        self.reg_layout.addRow(self.btn_reg)
        self.tabs.addTab(self.reg_widget, "Register")

    def do_login(self):
        email = self.login_email.text().strip()
        pwd = self.login_pass.text().strip()
        if not email or not pwd:
            QMessageBox.warning(self, "Error", "Please fill all fields")
            return
        data = self.client.login(email, pwd)
        if data:
            self.auth_data = data
            self.accept()
        else:
            QMessageBox.critical(self, "Login Failed", "Invalid credentials")

    def do_register(self):
        email = self.reg_email.text().strip()
        pwd = self.reg_pass.text().strip()
        first = self.reg_first.text().strip()
        last = self.reg_last.text().strip()
        if self.client.register(email, pwd, first, last):
            QMessageBox.information(self, "Success", "Registered! Please login.")
            self.tabs.setCurrentIndex(0)
            self.login_email.setText(email)
        else:
            QMessageBox.critical(self, "Error", "Registration failed.")

# ================= DIALOGS =================
class CategoryDialog(QDialog):
    def __init__(self, name="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Category")
        self.name_inp = QLineEdit(name)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Name:"))
        layout.addWidget(self.name_inp)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)
    def get_name(self): return self.name_inp.text().strip()

class CategoryManagerDialog(QDialog):
    def __init__(self, client: ShopClient, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Manage Categories")
        self.resize(400, 500)
        self.client = client
        self.layout = QVBoxLayout(self)
        self.list = QListWidget()
        self.layout.addWidget(self.list)
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Add")
        self.btn_edit = QPushButton("Edit")
        self.btn_del = QPushButton("Delete")
        self.btn_add.clicked.connect(self.on_add)
        self.btn_edit.clicked.connect(self.on_edit)
        self.btn_del.clicked.connect(self.on_del)
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_del)
        self.layout.addLayout(btn_layout)
        self.load_categories()

    def load_categories(self):
        self.list.clear()
        cats = self.client.get_categories()
        for c in cats:
            item = QListWidgetItem(f"{c['name']} (ID: {c['id']})")
            item.setData(Qt.ItemDataRole.UserRole, c)
            self.list.addItem(item)

    def on_add(self):
        dlg = CategoryDialog(parent=self)
        if dlg.exec() and dlg.get_name():
            if self.client.create_category(dlg.get_name()): self.load_categories()

    def on_edit(self):
        item = self.list.currentItem()
        if not item: return
        c = item.data(Qt.ItemDataRole.UserRole)
        dlg = CategoryDialog(name=c['name'], parent=self)
        if dlg.exec() and dlg.get_name():
            if self.client.update_category(c['id'], dlg.get_name()): self.load_categories()

    def on_del(self):
        item = self.list.currentItem()
        if not item: return
        c = item.data(Qt.ItemDataRole.UserRole)
        if QMessageBox.question(self, "Confirm", f"Delete {c['name']}?") == QMessageBox.StandardButton.Yes:
            if self.client.delete_category(c['id']): self.load_categories()

class CartDialog(QDialog):
    def __init__(self, client: ShopClient, parent=None):
        super().__init__(parent)
        self.setWindowTitle("My Cart")
        self.resize(500, 400)
        self.client = client
        self.layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Product", "Price", "Qty", "Subtotal"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.layout.addWidget(self.table)
        self.lbl_total = QLabel("Total: $0.00")
        self.layout.addWidget(self.lbl_total)
        btn_layout = QHBoxLayout()
        self.btn_checkout = QPushButton("Checkout")
        self.btn_remove = QPushButton("Remove Item")
        self.btn_checkout.clicked.connect(self.on_checkout)
        self.btn_remove.clicked.connect(self.on_remove)
        btn_layout.addWidget(self.btn_remove)
        btn_layout.addWidget(self.btn_checkout)
        self.layout.addLayout(btn_layout)
        self.load_cart()

    def load_cart(self):
        cart = self.client.get_cart()
        self.table.setRowCount(0)
        total = 0.0
        if cart:
            items = cart.get('items', []) or []
            total = cart.get('total', 0.0)
            for item in items:
                r = self.table.rowCount()
                self.table.insertRow(r)
                self.table.setItem(r, 0, QTableWidgetItem(item['product_title']))
                self.table.setItem(r, 1, QTableWidgetItem(f"${item['price']}"))
                self.table.setItem(r, 2, QTableWidgetItem(str(item['quantity'])))
                self.table.setItem(r, 3, QTableWidgetItem(f"${item['price'] * item['quantity']}"))
                self.table.item(r, 0).setData(Qt.ItemDataRole.UserRole, item['id'])
        self.lbl_total.setText(f"Total: ${total:.2f}")

    def on_remove(self):
        r = self.table.currentRow()
        if r < 0: return
        item_id = self.table.item(r, 0).data(Qt.ItemDataRole.UserRole)
        if self.client.remove_from_cart(item_id): self.load_cart()

    def on_checkout(self):
        order_id = self.client.checkout()
        if order_id:
            QMessageBox.information(self, "Success", f"Order #{order_id} placed successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Checkout failed.")

class OrdersDialog(QDialog):
    def __init__(self, client: ShopClient, parent=None):
        super().__init__(parent)
        self.setWindowTitle("My Orders")
        self.resize(600, 400)
        self.client = client
        self.layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Date", "Status", "Total"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.layout.addWidget(self.table)
        self.load_orders()

    def load_orders(self):
        orders = self.client.get_orders()
        self.table.setRowCount(0)
        for o in orders:
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(str(o['id'])))
            self.table.setItem(r, 1, QTableWidgetItem(o['created_at']))
            self.table.setItem(r, 2, QTableWidgetItem(o['status']))
            self.table.setItem(r, 3, QTableWidgetItem(f"${o['total']}"))

class ProductDialog(QDialog):
    def __init__(self, client: ShopClient, categories: dict, parent=None, product_data=None):
        super().__init__(parent)
        self.client = client
        self.categories = categories
        self.product_data = product_data 
        self.image_path = None
        mode = "Edit" if product_data else "Add"
        self.setWindowTitle(f"{mode} Product")
        self.resize(400, 450)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.title_inp = QLineEdit()
        self.desc_inp = QLineEdit()
        self.price_inp = QDoubleSpinBox()
        self.price_inp.setRange(0.01, 1000000)
        self.stock_inp = QSpinBox()
        self.stock_inp.setRange(0, 10000)
        self.cat_combo = QComboBox()
        for c_id, c_name in categories.items():
            self.cat_combo.addItem(c_name, c_id)
        self.btn_img = QPushButton("Select Image")
        self.lbl_img_path = QLabel("No image selected")
        self.btn_img.clicked.connect(self.select_image)
        form.addRow("Title:", self.title_inp)
        form.addRow("Description:", self.desc_inp)
        form.addRow("Price:", self.price_inp)
        form.addRow("Stock:", self.stock_inp)
        form.addRow("Category:", self.cat_combo)
        form.addRow("Image:", self.btn_img)
        form.addRow("", self.lbl_img_path)
        layout.addLayout(form)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.save)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)
        if self.product_data: self.populate_data()

    def populate_data(self):
        p = self.product_data
        self.title_inp.setText(p.get('title', ''))
        self.desc_inp.setText(p.get('description', ''))
        self.price_inp.setValue(float(p.get('price', 0)))
        self.stock_inp.setValue(int(p.get('stock_quantity', 0)))
        idx = self.cat_combo.findData(p.get('category_id'))
        if idx >= 0: self.cat_combo.setCurrentIndex(idx)
        self.lbl_img_path.setText("Current image kept")

    def select_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            self.image_path = path
            self.lbl_img_path.setText(os.path.basename(path))

    def save(self):
        title = self.title_inp.text()
        desc = self.desc_inp.text()
        price = self.price_inp.value()
        stock = self.stock_inp.value()
        cat_id = self.cat_combo.currentData()
        if self.product_data:
            if self.client.update_product(self.product_data['id'], title, desc, price, stock, cat_id, self.image_path): self.accept()
            else: QMessageBox.critical(self, "Error", "Failed to update")
        else:
            if self.client.create_product(title, desc, price, stock, cat_id, self.image_path): self.accept()
            else: QMessageBox.critical(self, "Error", "Failed to create")

# ================= WIDGETS =================
class ProductCard(QFrame):
    def __init__(self, product, client, is_admin, parent=None):
        super().__init__(parent)
        self.product = product
        self.client = client
        self.setFixedSize(220, 320)
        self.setStyleSheet("ProductCard { background-color: white; border: 1px solid #ddd; border-radius: 8px; } ProductCard:hover { border: 1px solid #0078d7; }")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        self.img_lbl = QLabel()
        self.img_lbl.setFixedSize(200, 150)
        self.img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_lbl.setStyleSheet("background-color: #f0f0f0; border-radius: 4px;")
        layout.addWidget(self.img_lbl)
        
        img_data = client.get_product_image(product['id'])
        if img_data:
            pix = QPixmap()
            pix.loadFromData(img_data)
            self.img_lbl.setPixmap(pix.scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio))
        else: self.img_lbl.setText("No Image")
        
        title = QLabel(product['title'])
        title.setWordWrap(True)
        title.setStyleSheet("font-weight: bold; font-size: 11pt;")
        layout.addWidget(title)
        
        price = QLabel(f"${product['price']}")
        price.setStyleSheet("color: #28a745; font-weight: bold; font-size: 12pt;")
        layout.addWidget(price)
        
        btn_layout = QHBoxLayout()
        # Even admins can add to cart if they want, but mainly for customers
        self.btn_cart = QPushButton("Add to Cart")
        self.btn_cart.setStyleSheet("background-color: #0078d7; color: white;")
        self.btn_cart.clicked.connect(self.add_to_cart)
        btn_layout.addWidget(self.btn_cart)
        layout.addLayout(btn_layout)
        
    def add_to_cart(self):
        if self.client.add_to_cart(self.product['id'], 1):
             QMessageBox.information(self, "Cart", f"Added {self.product['title']} to cart.")
        else: QMessageBox.critical(self, "Error", "Failed to add to cart.")

class StoreWidget(QWidget):
    def __init__(self, client, is_admin, parent=None):
        super().__init__(parent)
        self.client = client
        self.is_admin = is_admin
        self.layout = QVBoxLayout(self)
        
        # Filter
        filter_layout = QHBoxLayout()
        self.search_inp = QLineEdit()
        self.search_inp.setPlaceholderText("Search products...")
        self.search_inp.returnPressed.connect(self.load_products)
        self.cat_filter = QComboBox()
        self.cat_filter.addItem("All Categories", None)
        self.cat_filter.currentIndexChanged.connect(self.load_products)
        filter_layout.addWidget(self.search_inp)
        filter_layout.addWidget(self.cat_filter)
        self.layout.addLayout(filter_layout)

        # Grid
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.scroll.setWidget(self.grid_widget)
        self.layout.addWidget(self.scroll)
        
        self.category_map = {}
        self.load_data()

    def load_data(self):
        self.load_categories()
        self.load_products()

    def load_categories(self):
        cats = self.client.get_categories()
        self.category_map = {c['id']: c['name'] for c in cats}
        curr = self.cat_filter.currentData()
        self.cat_filter.clear()
        self.cat_filter.addItem("All Categories", None)
        for c in cats: self.cat_filter.addItem(c['name'], c['id'])
        if curr:
            idx = self.cat_filter.findData(curr)
            if idx >= 0: self.cat_filter.setCurrentIndex(idx)

    def load_products(self):
        for i in reversed(range(self.grid_layout.count())): 
            self.grid_layout.itemAt(i).widget().setParent(None)
        
        products = self.client.get_products(
            search_query=self.search_inp.text(),
            category_id=self.cat_filter.currentData()
        )
        
        cols = 4
        row = 0
        col = 0
        for p in products:
            card = ProductCard(p, self.client, self.is_admin)
            self.grid_layout.addWidget(card, row, col)
            col += 1
            if col >= cols:
                col = 0
                row += 1

class AdminProductWidget(QWidget):
    def __init__(self, client, parent=None):
        super().__init__(parent)
        self.client = client
        self.layout = QVBoxLayout(self)
        self.category_map = {}
        
        tools = QHBoxLayout()
        self.btn_add = QPushButton("Add Product")
        self.btn_edit = QPushButton("Edit Selected")
        self.btn_del = QPushButton("Delete Selected")
        self.btn_refresh = QPushButton("Refresh")
        tools.addWidget(self.btn_add)
        tools.addWidget(self.btn_edit)
        tools.addWidget(self.btn_del)
        tools.addWidget(self.btn_refresh)
        self.layout.addLayout(tools)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Title", "Category", "Price", "Stock"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.layout.addWidget(self.table)
        
        self.btn_add.clicked.connect(self.on_add)
        self.btn_edit.clicked.connect(self.on_edit)
        self.btn_del.clicked.connect(self.on_del)
        self.btn_refresh.clicked.connect(self.load_data)
        
        self.load_data()

    def load_data(self):
        cats = self.client.get_categories()
        self.category_map = {c['id']: c['name'] for c in cats}
        products = self.client.get_products()
        
        self.table.setRowCount(0)
        for p in products:
            r = self.table.rowCount()
            self.table.insertRow(r)
            cat_name = self.category_map.get(p.get('category_id'), "-")
            
            id_item = QTableWidgetItem(str(p['id']))
            id_item.setData(Qt.ItemDataRole.UserRole, p)
            
            self.table.setItem(r, 0, id_item)
            self.table.setItem(r, 1, QTableWidgetItem(p['title']))
            self.table.setItem(r, 2, QTableWidgetItem(cat_name))
            self.table.setItem(r, 3, QTableWidgetItem(str(p['price'])))
            self.table.setItem(r, 4, QTableWidgetItem(str(p['stock_quantity'])))

    def on_add(self):
        dlg = ProductDialog(self.client, self.category_map, self)
        if dlg.exec(): self.load_data()

    def on_edit(self):
        items = self.table.selectedItems()
        if not items: return
        p = items[0].data(Qt.ItemDataRole.UserRole)
        dlg = ProductDialog(self.client, self.category_map, self, product_data=p)
        if dlg.exec(): self.load_data()

    def on_del(self):
        items = self.table.selectedItems()
        if not items: return
        p = items[0].data(Qt.ItemDataRole.UserRole)
        if QMessageBox.question(self, "Confirm", f"Delete {p['title']}?") == QMessageBox.StandardButton.Yes:
            if self.client.delete_product(p['id']): self.load_data()

# ================= MAIN WINDOW =================
class ShopMainWindow(QMainWindow):
    logout_signal = pyqtSignal()

    def __init__(self, user_data, client):
        super().__init__()
        self.client = client
        self.user = user_data.get("user", {})
        self.role_name = self.user.get("role_name", "").lower()
        self.is_admin = "admin" in self.role_name
        
        self.setWindowTitle(f"Shop - {self.user.get('first_name')} ({self.role_name})")
        self.resize(1200, 800)

        # Toolbar
        self.toolbar = QToolBar("Main Toolbar")
        self.addToolBar(self.toolbar)
        
        self.act_logout = QAction("Logout", self)
        self.act_logout.triggered.connect(self.logout)
        self.toolbar.addAction(self.act_logout)
        
        self.toolbar.addSeparator()
        
        self.act_refresh = QAction("Refresh All", self)
        self.act_refresh.triggered.connect(self.refresh_all)
        self.toolbar.addAction(self.act_refresh)
        
        self.toolbar.addSeparator()
        self.act_cart = QAction("My Cart", self)
        self.act_cart.triggered.connect(self.open_cart)
        self.toolbar.addAction(self.act_cart)
        self.act_orders = QAction("My Orders", self)
        self.act_orders.triggered.connect(self.open_orders)
        self.toolbar.addAction(self.act_orders)
        
        if self.is_admin:
            self.toolbar.addSeparator()
            self.act_cats = QAction("Manage Categories", self)
            self.act_cats.triggered.connect(self.manage_categories)
            self.toolbar.addAction(self.act_cats)

        # Central Tabs
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        self.store_tab = StoreWidget(self.client, self.is_admin)
        self.tabs.addTab(self.store_tab, "Store")
        
        if self.is_admin:
            self.admin_tab = AdminProductWidget(self.client)
            self.tabs.addTab(self.admin_tab, "Manage Products")

    def logout(self):
        self.client.set_token(None) # Clear token
        self.logout_signal.emit()
        self.close()

    def refresh_all(self):
        self.store_tab.load_data()
        if self.is_admin:
            self.admin_tab.load_data()

    def open_cart(self): CartDialog(self.client, self).exec()
    def open_orders(self): OrdersDialog(self.client, self).exec()
    def manage_categories(self): 
        CategoryManagerDialog(self.client, self).exec()
        self.refresh_all()