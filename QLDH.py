import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

CSV_FILE = "don_hang.csv"
db_orders = []

def load_orders():
    """Đọc dữ liệu từ CSV nếu có và cập nhật danh sách đơn hàng."""
    global db_orders
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader, None)  # Bỏ qua tiêu đề
            db_orders = [(int(row[0]), row[1], int(row[2]), row[3]) for row in reader if row]
    update_treeview()

def save_orders():
    """Lưu danh sách đơn hàng vào CSV."""
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Sản phẩm", "Giá", "Trạng thái"])
        writer.writerows(db_orders)

def update_treeview():
    """Cập nhật bảng đơn hàng trong giao diện."""
    tree.delete(*tree.get_children())
    for order in db_orders:
        tag = {"Chờ xử lý": "pending", "Đang giao": "shipping", "Đã giao": "delivered"}.get(order[3], "")
        tree.insert('', 'end', values=order, tags=(tag,))
    tree.tag_configure("pending", background="lightyellow")
    tree.tag_configure("shipping", background="lightblue")
    tree.tag_configure("delivered", background="lightgreen")
    update_summary()

def update_summary():
    """Hiển thị tổng số đơn hàng và doanh thu."""
    total_orders = len(db_orders)
    total_revenue = sum(order[2] for order in db_orders)
    summary_label.config(text=f"Tổng đơn hàng: {total_orders} | Doanh thu: {total_revenue:,} VND")

def generate_new_id():
    """Tạo ID mới không trùng."""
    return max([order[0] for order in db_orders], default=0) + 1

def add_order():
    """Thêm đơn hàng mới."""
    product_name = product_entry.get().strip()
    price = price_entry.get().strip()
    try:
        price = int(price)
        if product_name and price > 0:
            new_order = (generate_new_id(), product_name, price, "Chờ xử lý")
            db_orders.append(new_order)
            update_treeview()
            save_orders()
            clear_inputs()
            messagebox.showinfo("Thành công", "Đã thêm đơn hàng!")
        else:
            raise ValueError
    except ValueError:
        messagebox.showerror("Lỗi", "Vui lòng nhập tên sản phẩm và giá hợp lệ!")

def clear_inputs():
    """Xóa nội dung ô nhập liệu."""
    product_entry.delete(0, tk.END)
    price_entry.delete(0, tk.END)
    product_entry.focus()

def edit_order():
    """Chỉnh sửa trạng thái đơn hàng."""
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Chỉnh Sửa", "Vui lòng chọn đơn hàng!")
        return
    item_index = tree.index(selected_item[0])
    current_status = db_orders[item_index][3]
    new_status = {"Chờ xử lý": "Đang giao", "Đang giao": "Đã giao", "Đã giao": "Chờ xử lý"}[current_status]
    if messagebox.askyesno("Xác nhận", f"Chuyển trạng thái thành '{new_status}'?"):
        db_orders[item_index] = (*db_orders[item_index][:3], new_status)
        update_treeview()
        save_orders()
        messagebox.showinfo("Cập Nhật", "Trạng thái đơn hàng đã được cập nhật!")

def delete_order():
    """Xóa đơn hàng đã chọn."""
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Xóa Đơn Hàng", "Vui lòng chọn đơn hàng!")
        return
    if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa đơn hàng này?"):
        item_index = tree.index(selected_item[0])
        del db_orders[item_index]
        update_treeview()
        save_orders()
        messagebox.showinfo("Xóa Thành Công", "Đơn hàng đã bị xóa!")

def export_report():
    """Xuất báo cáo CSV."""
    save_orders()
    messagebox.showinfo("Xuất Báo Cáo", "Báo cáo đã được xuất ra 'don_hang.csv'!")

root = tk.Tk()
root.title("Quản Lý Đơn Hàng")
root.geometry("800x600")

ttk.Label(root, text="Hệ Thống Quản Lý Đơn Hàng", font=("Arial", 14, "bold")).pack(pady=5)
summary_label = ttk.Label(root, text="Tổng đơn hàng: 0 | Doanh thu: 0 VND", font=("Arial", 10, "bold"))
summary_label.pack(pady=5)

input_frame = ttk.Frame(root)
input_frame.pack(pady=5)

ttk.Label(input_frame, text="Tên sản phẩm:").grid(row=0, column=0, padx=5)
product_entry = ttk.Entry(input_frame)
product_entry.grid(row=0, column=1, padx=5)

ttk.Label(input_frame, text="Giá:").grid(row=0, column=2, padx=5)
price_entry = ttk.Entry(input_frame)
price_entry.grid(row=0, column=3, padx=5)

ttk.Button(input_frame, text="Thêm Đơn Hàng", command=add_order).grid(row=0, column=4, padx=5)

frame = ttk.Frame(root)
frame.pack(pady=5)
columns = ("ID", "Sản phẩm", "Giá", "Trạng thái")
tree = ttk.Treeview(frame, columns=columns, show='headings', height=10)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor='center', width=150)

tree.pack()

btn_frame = ttk.Frame(root)
btn_frame.pack(pady=10)

ttk.Button(btn_frame, text="Chỉnh Sửa", command=edit_order).pack(side=tk.LEFT, padx=5)
ttk.Button(btn_frame, text="Xóa Đơn Hàng", command=delete_order).pack(side=tk.LEFT, padx=5)
ttk.Button(btn_frame, text="Xuất Báo Cáo", command=export_report).pack(side=tk.LEFT, padx=5)

load_orders()
root.mainloop()
