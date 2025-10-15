from tabulate import tabulate


class Order:
    def __init__(self, order_id, customer_name, items):
        self.order_id = order_id
        self.customer_name = customer_name
        self.items = items

    def total_price(self):
        return sum(qty * price for _, qty, price in self.items)

    def display(self):
        print(f"🆔 ID: {self.order_id} | 🧑 {self.customer_name} | 💰 {self.total_price():,} VNĐ")

    @classmethod
    def create_from_input(cls):
        order_id = input("📌 Nhập ID đơn hàng: ").strip()
        if not order_id or order_id in orders:
            print("⚠ ID không hợp lệ hoặc đã tồn tại!\n")
            return None

        customer_name = input("👤 Nhập tên khách hàng: ").strip()
        if not customer_name:
            print("⚠ Tên khách hàng không được để trống!\n")
            return None

        items = input_items()
        if not items:
            print("⚠ Đơn hàng phải có ít nhất một sản phẩm!\n")
            return None

        return cls(order_id, customer_name, items)


orders = {}


def get_valid_number(prompt, number_type):
    while True:
        try:
            value = input(prompt).strip()
            if not value:
                return None
            return number_type(value)
        except ValueError:
            print("⚠ Giá trị không hợp lệ! Vui lòng nhập lại.")


def input_items():
    items = []
    while True:
        item_name = input("📦 Nhập tên mặt hàng (Enter để kết thúc): ").strip()
        if not item_name:
            break
        quantity = get_valid_number("🔢 Nhập số lượng: ", int)
        price = get_valid_number("💵 Nhập giá mỗi đơn vị: ", float)
        if quantity and price:
            items.append((item_name, quantity, price))
    return items


def add_order():
    order = Order.create_from_input()
    if order:
        orders[order.order_id] = order
        print("✅ Đã thêm đơn hàng thành công!\n")


def delete_order():
    order_id = input("❌ Nhập ID đơn hàng cần xóa: ").strip()
    if order_id in orders:
        confirm = input("⚠ Xác nhận xóa? (y/n): ").strip().lower()
        if confirm == 'y':
            del orders[order_id]
            print("✅ Đã xóa đơn hàng thành công!\n")
        else:
            print("❌ Hủy thao tác xóa.\n")
    else:
        print("⚠ Không tìm thấy đơn hàng!\n")


def edit_order():
    order_id = input("✏ Nhập ID đơn hàng cần sửa: ").strip()
    if order_id not in orders:
        print("⚠ Không tìm thấy đơn hàng!\n")
        return

    order = orders[order_id]
    print(f"📝 Đang sửa đơn hàng {order_id} của {order.customer_name}")

    new_name = input("👤 Nhập tên khách hàng mới (Enter để giữ nguyên): ").strip()
    if new_name:
        order.customer_name = new_name

    print("🔄 Nhập mặt hàng mới (hoặc nhấn Enter để giữ nguyên):")
    new_items = input_items()
    if new_items:
        order.items = new_items

    print("✅ Đã cập nhật đơn hàng thành công!\n")


def show_orders():
    if not orders:
        print("📭 Không có đơn hàng nào.\n")
        return

    print("\n📋 DANH SÁCH ĐƠN HÀNG:")
    headers = ["ID", "Khách hàng", "Tổng tiền (VNĐ)"]
    table = [[order.order_id, order.customer_name, f"{order.total_price():,}"] for order in orders.values()]
    print(tabulate(table, headers=headers, tablefmt="grid"))
    print("\n")


def generate_invoice():
    order_id = input("📄 Nhập ID đơn hàng để xuất hóa đơn: ").strip()
    if order_id not in orders:
        print("⚠ Không tìm thấy đơn hàng!\n")
        return

    order = orders[order_id]
    print("\n🧾 --- HÓA ĐƠN ---")
    print(f"👤 Khách hàng: {order.customer_name}")
    headers = ["Sản phẩm", "Số lượng", "Đơn giá (VNĐ)", "Thành tiền (VNĐ)"]
    table = [[item, qty, f"{price:,.0f}", f"{qty * price:,.0f}"] for item, qty, price in order.items]
    print(tabulate(table, headers=headers, tablefmt="grid"))
    print(f"💰 TỔNG TIỀN: {order.total_price():,.0f} VNĐ\n")


def main():
    menu_options = {
        "1": ("➕ Thêm đơn hàng", add_order),
        "2": ("🗑 Xóa đơn hàng", delete_order),
        "3": ("✏ Sửa đơn hàng", edit_order),
        "4": ("📜 Hiển thị danh sách đơn hàng", show_orders),
        "5": ("📄 Xuất hóa đơn", generate_invoice),
        "6": ("🚪 Thoát chương trình", exit)
    }

    while True:
        print("\n🚀 QUẢN LÝ ĐƠN HÀNG")
        for key, (desc, _) in menu_options.items():
            print(f"{key}️⃣ {desc}")
        choice = input("📌 Chọn chức năng: ").strip()

        action = menu_options.get(choice)
        if action:
            action[1]()
        else:
            print("⚠ Lựa chọn không hợp lệ, vui lòng thử lại!\n")


if __name__ == "__main__":
    main()