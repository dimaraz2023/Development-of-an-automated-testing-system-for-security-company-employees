"""
Окно редактирования сотрудника
"""
import tkinter as tk
from tkinter import messagebox
from models import Database, User
from datetime import datetime


class EmployeeEditorWindow:
    """Окно редактирования сотрудника"""

    def __init__(self, parent, db, employee_id=None):
        self.db = db
        self.employee_id = employee_id
        self.user_model = User(db)

        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование сотрудника" if employee_id else "Добавление сотрудника")
        self.window.state('zoomed')  # использовать большую часть экрана
        self.window.transient(parent)
        self.window.grab_set()

        self.create_widgets()
        self.load_employee_data()

    def create_widgets(self):
        """Создать элементы интерфейса"""
        input_frame = tk.Frame(self.window)
        input_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        # Логин
        tk.Label(input_frame, text="Логин:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.username_entry = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.username_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # Пароль
        tk.Label(input_frame, text="Пароль:", font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.password_entry = tk.Entry(input_frame, width=30, font=("Arial", 10), show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        tk.Label(input_frame, text="(оставьте пустым, если не менять)", font=("Arial", 8), fg="gray").grid(
            row=1, column=1, padx=(250, 10), pady=10, sticky="w"
        )

        # ФИО
        tk.Label(input_frame, text="ФИО:", font=("Arial", 10)).grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.full_name_entry = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.full_name_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        # Должность
        tk.Label(input_frame, text="Должность:", font=("Arial", 10)).grid(row=3, column=0, padx=10, pady=10, sticky="e")
        self.position_entry = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.position_entry.grid(row=3, column=1, padx=10, pady=10, sticky="w")

        # Дата принятия на работу
        tk.Label(input_frame, text="Дата принятия:", font=("Arial", 10)).grid(row=4, column=0, padx=10, pady=10, sticky="e")
        self.hire_date_entry = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.hire_date_entry.grid(row=4, column=1, padx=10, pady=10, sticky="w")
        tk.Label(input_frame, text="(ДД.ММ.ГГГГ)", font=("Arial", 8), fg="gray").grid(
            row=4, column=1, padx=(150, 10), pady=10, sticky="w"
        )

        # Дата рождения
        tk.Label(input_frame, text="Дата рождения:", font=("Arial", 10)).grid(row=5, column=0, padx=10, pady=10, sticky="e")
        self.birth_date_entry = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.birth_date_entry.grid(row=5, column=1, padx=10, pady=10, sticky="w")
        tk.Label(input_frame, text="(ДД.ММ.ГГГГ)", font=("Arial", 8), fg="gray").grid(
            row=5, column=1, padx=(150, 10), pady=10, sticky="w"
        )

        # Кнопки
        buttons_frame = tk.Frame(self.window)
        buttons_frame.pack(pady=20)
        tk.Button(buttons_frame, text="Сохранить", command=self.save_employee, font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Отмена", command=self.window.destroy, font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)

        if not self.employee_id:
            self.username_entry.focus()

    def load_employee_data(self):
        """Загрузить данные сотрудника"""
        if self.employee_id:
            employee = self.user_model.get_employee_by_id(self.employee_id)
            if employee:
                self.username_entry.insert(0, employee.get('username', ''))
                self.full_name_entry.insert(0, employee.get('full_name', ''))
                self.position_entry.insert(0, employee.get('position', ''))
                self.hire_date_entry.insert(0, employee.get('hire_date', ''))
                self.birth_date_entry.insert(0, employee.get('birth_date', ''))

    def validate_date(self, date_str):
        """Проверить формат даты ДД.ММ.ГГГГ"""
        if not date_str:
            return True, None
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
            return True, date_str
        except ValueError:
            return False, None

    def save_employee(self):
        """Сохранить данные сотрудника"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()  # пароль может быть пустым
        full_name = self.full_name_entry.get().strip()
        position = self.position_entry.get().strip() or None
        hire_date_str = self.hire_date_entry.get().strip()
        birth_date_str = self.birth_date_entry.get().strip()

        # Валидация дат
        valid, hire_date = self.validate_date(hire_date_str)
        if not valid:
            messagebox.showerror("Ошибка", "Неверный формат даты принятия на работу")
            return
        valid, birth_date = self.validate_date(birth_date_str)
        if not valid:
            messagebox.showerror("Ошибка", "Неверный формат даты рождения")
            return

        if not username:
            messagebox.showerror("Ошибка", "Введите логин")
            return
        if not self.employee_id and not password:
            messagebox.showerror("Ошибка", "Введите пароль для нового сотрудника")
            return

        if not self.employee_id:
            # Создание нового сотрудника
            success = self.user_model.create_user(username, password, "employee", full_name, position, hire_date, birth_date)
        else:
            # Обновление существующего сотрудника
            success = self.user_model.update_employee(
                self.employee_id,
                username=username,
                password=password if password else None,
                full_name=full_name,
                position=position,
                hire_date=hire_date,
                birth_date=birth_date
            )

        if success:
            messagebox.showinfo("Успех", "Данные сотрудника сохранены")
            self.window.destroy()
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить данные сотрудника")
