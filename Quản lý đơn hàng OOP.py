import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import uuid

class Product:
    def __init__(self, name, quantity, unit_price):
        self.name = name
        self.quantity = quantity
        self.unit_price = unit_price

    def get_total_price(self):
        return self.quantity * self.unit_price

class Order:
    def __init__(self, order_id, customer_name, phone, address, products, status="Chờ xử lý"):
        self.order_id = order_id
        self.customer_name = customer_name
        self.phone = phone
        self.address = address
        self.products = products
        self.status = status
        self.total_price = self.calculate_total_price()

    def calculate_total_price(self):
        return sum(product.get_total_price() for product in self.products)

    def update_status(self, new_status):
        self.status = new_status

class ManageOrder:
    def __init__(self):
        self.orders = {}

    def add_order(self, order):
        self.orders[order.order_id] = order

    def update_order_status(self, order_id, new_status):
        if order_id in self.orders:
            self.orders[order_id].update_status(new_status)
        else:
            raise ValueError("Không tìm thấy đơn hàng!")

    def delete_order(self, order_id):
        if order_id in self.orders:
            del self.orders[order_id]
        else:
            raise ValueError(f"Không tìm thấy đơn hàng {order_id} để xóa!")

    def get_orders(self):
        return list(self.orders.values())

class OrderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Quản lý đơn hàng")
        self.root.geometry("750x500")
        self.manager = ManageOrder()

        self.setup_ui()

    def setup_ui(self):
        self.frame = tk.Frame(self.root)
        self.frame.pack(pady=10, fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(
            self.frame, columns=("ID", "Khách hàng", "SĐT", "Địa chỉ", "Tổng tiền", "Trạng thái"), show="headings"
        )
        for col in ("ID", "Khách hàng", "SĐT", "Địa chỉ", "Tổng tiền", "Trạng thái"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(self.frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.button_frame = tk.Frame(self.root)
        self.button_frame.pack(pady=10)

        buttons = [
            ("Thêm đơn hàng", self.add_order, "lightblue"),
            ("Chỉnh sửa đơn hàng", self.edit_order, "lightgreen"),
            ("Cập nhật trạng thái", self.update_status, "orange"),
            ("Xóa đơn hàng", self.delete_order, "red"),
            ("Xem sản phẩm", self.view_products, "gray")
        ]

        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(self.button_frame, text=text, command=command, bg=color, width=15)
            btn.grid(row=0, column=i, padx=5)

    def add_order(self):
        order_id = str(uuid.uuid4())[:8]
        customer_name = simpledialog.askstring("Nhập tên khách hàng", "Tên khách hàng:")
        phone = simpledialog.askstring("Nhập số điện thoại", "SĐT:")
        address = simpledialog.askstring("Nhập địa chỉ", "Địa chỉ:")

        if not all([customer_name, phone, address]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return

        products = self.input_products()
        if not products:
            messagebox.showerror("Lỗi", "Đơn hàng phải có ít nhất một sản phẩm!")
            return

        order = Order(order_id, customer_name, phone, address, products)
        self.manager.add_order(order)
        self.refresh_orders()

    def delete_order(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showerror("Lỗi", "Vui lòng chọn đơn hàng cần xóa")
            return

        order_id = self.tree.item(selected_item)["values"][0]
        confirm = messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn xóa đơn hàng này không?")
        if confirm:
            self.manager.delete_order(order_id)
            self.refresh_orders()

    def update_status(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showerror("Lỗi", "Vui lòng chọn đơn hàng cần cập nhật")
            return

        order_id = self.tree.item(selected_item)["values"][0]
        status_options = ["Chờ xử lý", "Đang giao", "Hoàn thành", "Hủy đơn"]
        new_status = simpledialog.askstring("Cập nhật trạng thái", f"Chọn trạng thái mới:\n{', '.join(status_options)}", initialvalue="Chờ xử lý")

        if new_status not in status_options:
            messagebox.showerror("Lỗi", "Trạng thái không hợp lệ!")
            return

        self.manager.update_order_status(order_id, new_status)
        self.refresh_orders()

    def edit_order(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showerror("Lỗi", "Vui lòng chọn đơn hàng để chỉnh sửa")
            return

        order_id = self.tree.item(selected_item)["values"][0]
        order = self.manager.orders.get(order_id)

        if not order:
            messagebox.showerror("Lỗi", "Không tìm thấy đơn hàng!")
            return

        new_customer_name = simpledialog.askstring("Chỉnh sửa", "Nhập tên khách hàng:", initialvalue=order.customer_name)
        new_phone = simpledialog.askstring("Chỉnh sửa", "Nhập số điện thoại:", initialvalue=order.phone)
        new_address = simpledialog.askstring("Chỉnh sửa", "Nhập địa chỉ:", initialvalue=order.address)

        if new_customer_name and new_phone and new_address:
            order.customer_name = new_customer_name
            order.phone = new_phone
            order.address = new_address
            self.refresh_orders()
        else:
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")

    def input_products(self):
        products = []
        while True:
            product_info = simpledialog.askstring("Thêm sản phẩm", "Nhập sản phẩm (Tên, Số lượng, Đơn giá) hoặc Hủy để dừng:")
            if not product_info:
                break

            try:
                name, quantity, price = product_info.split(",")
                products.append(Product(name.strip(), int(quantity), float(price)))
            except:
                messagebox.showerror("Lỗi", "Định dạng không hợp lệ! (Tên, Số lượng, Đơn giá)")

        return products

    def view_products(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showerror("Lỗi", "Vui lòng chọn đơn hàng để xem sản phẩm")
            return

        order_id = self.tree.item(selected_item)["values"][0]
        order = self.manager.orders.get(order_id)

        if not order:
            messagebox.showerror("Lỗi", "Không tìm thấy đơn hàng!")
            return

        products_info = "\n".join([f"{p.name} - SL: {p.quantity} - Giá: {p.unit_price}" for p in order.products])
        messagebox.showinfo("Danh sách sản phẩm", products_info)

    def refresh_orders(self):
        self.tree.delete(*self.tree.get_children())
        for order in self.manager.get_orders():
            self.tree.insert("", "end", values=(order.order_id, order.customer_name, order.phone, order.address, order.total_price, order.status))

if __name__ == "__main__":
    root = tk.Tk()
    app = OrderApp(root)
    root.mainloop()
