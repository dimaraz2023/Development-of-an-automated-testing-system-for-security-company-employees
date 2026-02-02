"""
Главный файл приложения - точка входа
"""
from gui.login_window import LoginWindow
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()




