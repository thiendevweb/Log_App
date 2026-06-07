"""
main.py — Entry point cho CSV Scope Viewer.
"""

import sys
import os
import tkinter as tk

# Đảm bảo import đúng thư mục hiện tại
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import App


def main():
    root = tk.Tk()
    root.tk.call("tk", "scaling", 1.25)  # DPI scaling cho Windows

    app = App(root)

    # Căn giữa cửa sổ
    root.update_idletasks()
    w = root.winfo_width()
    h = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (w // 2)
    y = (root.winfo_screenheight() // 2) - (h // 2)
    root.geometry(f"+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()
