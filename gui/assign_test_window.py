"""
Окно назначения теста сотрудникам
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models import Database, Test, User


class AssignTestWindow:
    """Окно назначения теста"""
    
    def __init__(self, parent, db, test_id):
        self.db = db
        self.test_id = test_id
        self.test_model = Test(db)
        self.user_model = User(db)
        
        self.window = tk.Toplevel(parent)
        self.window.title("Назначение теста сотрудникам")
        # Использовать большую часть экрана для модального окна
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_employees()
    
    def create_widgets(self):
        """Создать элементы интерфейса"""
        # Информация о тесте
        test = self.test_model.get_test(self.test_id)
        if test:
            info_label = tk.Label(self.window, text=f"Тест: {test['title']}", 
                                 font=("Arial", 12, "bold"))
            info_label.pack(pady=10)
        
        # Список сотрудников
        list_frame = tk.LabelFrame(self.window, text="Сотрудники", font=("Arial", 10, "bold"))
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Таблица сотрудников
        table_frame = tk.Frame(list_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.employees_tree = ttk.Treeview(table_frame, columns=("id", "username", "full_name"),
                                          show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.employees_tree.yview)
        
        self.employees_tree.heading("id", text="ID")
        self.employees_tree.heading("username", text="Логин")
        self.employees_tree.heading("full_name", text="ФИО")
        
        self.employees_tree.column("id", width=50)
        self.employees_tree.column("username", width=150)
        self.employees_tree.column("full_name", width=250)
        
        self.employees_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Кнопки
        buttons_frame = tk.Frame(self.window)
        buttons_frame.pack(pady=10)
        
        tk.Button(buttons_frame, text="Назначить выбранным", command=self.assign_selected,
                 font=("Arial", 10), width=20).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Назначить всем", command=self.assign_all,
                 font=("Arial", 10), width=20).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Закрыть", command=self.window.destroy,
                 font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
    
    def load_employees(self):
        """Загрузить список сотрудников"""
        # Очистить таблицу
        for item in self.employees_tree.get_children():
            self.employees_tree.delete(item)
        
        # Загрузить сотрудников
        employees = self.user_model.get_all_employees()
        for emp in employees:
            self.employees_tree.insert("", tk.END, values=(
                emp['id'],
                emp['username'],
                emp['full_name'] or ""
            ))
    
    def assign_selected(self):
        """Назначить тест выбранным сотрудникам"""
        selection = self.employees_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите сотрудников")
            return
        
        count = 0
        for item_id in selection:
            item = self.employees_tree.item(item_id)
            employee_id = item['values'][0]
            if self.test_model.assign_test(self.test_id, employee_id):
                count += 1
        
        if count > 0:
            messagebox.showinfo("Успех", f"Тест назначен {count} сотрудникам")
        else:
            messagebox.showwarning("Предупреждение", "Не удалось назначить тест")
    
    def assign_all(self):
        """Назначить тест всем сотрудникам"""
        employees = self.user_model.get_all_employees()
        count = 0
        
        for emp in employees:
            if self.test_model.assign_test(self.test_id, emp['id']):
                count += 1
        
        if count > 0:
            messagebox.showinfo("Успех", f"Тест назначен {count} сотрудникам")
        else:
            messagebox.showwarning("Предупреждение", "Не удалось назначить тест")


