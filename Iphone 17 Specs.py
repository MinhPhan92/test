import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class IPhone17:
    def __init__(self, name, thickness, screen_size, camera, chipset, extra_features, camera_layout):
        self.name = name
        self.thickness = thickness if thickness != "--" else "Chưa cập nhật"
        self.screen_size = screen_size if screen_size != "--" else "Chưa cập nhật"
        self.camera = camera
        self.chipset = chipset
        self.extra_features = extra_features
        self.camera_layout = camera_layout  # Định dạng camera hợp lệ

class IPhoneApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Thiết kế iPhone 17")
        self.root.geometry("700x600")
        self.root.configure(bg="#1e1e1e")

        # Tiêu đề
        ttk.Label(root, text="Chọn mô hình iPhone 17:", background="#1e1e1e",
                  foreground="white", font=("Arial", 14, "bold")).grid(row=0, column=0, pady=10, columnspan=2)

        # Frame chứa các nút chọn
        self.button_frame = tk.Frame(root, bg="#1e1e1e")
        self.button_frame.grid(row=1, column=0, padx=20, sticky="nw")

        # Canvas hiển thị iPhone
        self.canvas_frame = tk.Frame(root, bg="#1e1e1e")
        self.canvas_frame.grid(row=1, column=1, padx=20, pady=10)
        self.fig, self.ax = plt.subplots(figsize=(5, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.canvas_frame)
        self.canvas.get_tk_widget().pack()
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_frame_on(False)

        # Label hiển thị thông tin
        self.info_label = ttk.Label(root, text="", background="#1e1e1e", foreground="white", font=("Arial", 10))
        self.info_label.grid(row=2, column=0, columnspan=2, pady=10)

        # Danh sách iPhone
        self.models = [
            IPhone17("iPhone 17 Air", "5.5mm", "6.6 inch OLED, 90Hz", "Camera đơn", "Modem 5G Apple", "Siêu mỏng", "single"),
            IPhone17("iPhone 17", "--", "--", "Camera kép đặt dọc", "A19 3nm", "Camera trước 24MP", "dual"),
            IPhone17("iPhone 17 Pro", "--", "--", "Cụm camera chữ nhật", "A19 Pro, RAM 12GB", "Ống kính tele 48MP", "triple"),
            IPhone17("iPhone 17 Pro Max", "--", "--", "Cụm camera chữ nhật", "A19 Pro, RAM 12GB", "Ống kính tele 48MP", "triple")
        ]

        # Tạo các nút chọn model
        for model in self.models:
            ttk.Button(self.button_frame, text=model.name, command=lambda m=model: self.display_model(m))\
                .pack(pady=5, padx=10, ipadx=10, fill="x")

    def draw_iphone(self, camera_layout):
        """Vẽ mô hình iPhone với layout camera"""
        self.ax.clear()
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 10)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_frame_on(False)

        x, y, width, height = 4, 2, 2, 5  # Kích thước mặc định

        # Vẽ thân máy
        self.ax.add_patch(plt.Rectangle((x, y), width, height, color='#FFD700', ec='black', lw=2, zorder=1))

        # Vẽ camera theo layout
        camera_positions = {
            "single": [(0.5, 0.9)],
            "dual": [(0.4, 0.9), (0.6, 0.9)],
            "triple": [(0.3, 0.9), (0.5, 0.9), (0.7, 0.9)]
        }
        for px, py in camera_positions.get(camera_layout, []):
            self.ax.add_patch(plt.Circle((x + width * px, y + height * py), width * 0.1, color='blue', ec='black', lw=2))

        # Vẽ màn hình
        self.ax.add_patch(plt.Rectangle((x + width * 0.1, y + height * 0.2), width * 0.8, height * 0.3, color='brown', ec='black', lw=2))

        self.canvas.draw_idle()  # Vẽ lại nhanh hơn

    def display_model(self, model):
        """Cập nhật hình vẽ và thông tin khi chọn model"""
        self.draw_iphone(model.camera_layout)
        self.info_label.config(
            text=f"{model.name}\n"
                 f"Độ dày: {model.thickness}\n"
                 f"Màn hình: {model.screen_size}\n"
                 f"Camera: {model.camera}\n"
                 f"Chipset: {model.chipset}\n"
                 f"Tính năng: {model.extra_features}"
        )

# Khởi chạy ứng dụng
if __name__ == "__main__":
    root = tk.Tk()
    app = IPhoneApp(root)
    root.mainloop()
