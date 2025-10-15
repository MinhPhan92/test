# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.


def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    print_hi('PyCharm')

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
# Nhập nhiệt độ theo độ C từ người dùng
do_c = float(input("Nhập nhiệt độ (°C): "))

# Chuyển đổi nhiệt độ sang độ F
do_f = do_c * 9/5 + 32

# In kết quả
print(f"{do_c}°C bằng {do_f}°F")
