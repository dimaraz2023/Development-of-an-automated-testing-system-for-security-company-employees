"""
Окно импорта и экспорта сотрудников
"""
import tkinter as tk
from tkinter import filedialog, messagebox
import json
from models import User

try:
    from openpyxl import Workbook, load_workbook
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


class EmployeeTransferWindow:
    """Окно импорта и экспорта сотрудников"""

    def __init__(self, parent, db, mode):
        """
        mode: "import" или "export"
        """
        self.db = db
        self.mode = mode
        self.user_model = User(db)

        self.window = tk.Toplevel(parent)
        self.window.title("Импорт сотрудников" if mode == "import" else "Экспорт сотрудников")
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()

        self.create_widgets()

    # ---------- Интерфейс ----------

    def create_widgets(self):
        title = tk.Label(
            self.window,
            text="Импорт сотрудников" if self.mode == "import" else "Экспорт сотрудников",
            font=("Arial", 14, "bold")
        )
        title.pack(pady=20)

        if self.mode == "export":
            self.create_export_ui()
        else:
            self.create_import_ui()

        buttons = tk.Frame(self.window)
        buttons.pack(pady=20)

        main_text = "Экспортировать" if self.mode == "export" else "Импортировать"
        tk.Button(buttons, text=main_text, width=20, command=self.run_action).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons, text="Отмена", width=20, command=self.window.destroy).pack(side=tk.LEFT, padx=5)

    def create_export_ui(self):
        format_frame = tk.LabelFrame(self.window, text="Формат экспорта", font=("Arial", 10, "bold"))
        format_frame.pack(fill=tk.X, padx=20, pady=10)

        self.format_var = tk.StringVar(value="json")
        tk.Radiobutton(format_frame, text="JSON", variable=self.format_var, value="json").pack(anchor=tk.W, padx=10, pady=5)

        if HAS_OPENPYXL:
            tk.Radiobutton(format_frame, text="Excel", variable=self.format_var, value="excel").pack(anchor=tk.W, padx=10, pady=5)
        else:
            tk.Label(format_frame, text="Excel (требуется openpyxl)", fg="gray").pack(anchor=tk.W, padx=10, pady=5)

    def create_import_ui(self):
        info_frame = tk.LabelFrame(self.window, text="Информация", font=("Arial", 10, "bold"))
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        text = tk.Text(info_frame, height=4, wrap=tk.WORD)
        text.pack(fill=tk.X, padx=10, pady=10)
        text.insert("1.0",
                    "Импорт сотрудников из JSON или Excel файла.\n"
                    "Если логин уже существует — сотрудник будет пропущен.\n"
                    "Пароль по умолчанию: 123456")
        text.config(state=tk.DISABLED)

    # ---------- Логика ----------

    def run_action(self):
        if self.mode == "export":
            self.export_employees()
        else:
            self.import_employees()

    # ---------- Экспорт ----------

    def export_employees(self):
        fmt = self.format_var.get()

        if fmt == "json":
            filename = filedialog.asksaveasfilename(
                title="Сохранить как",
                defaultextension=".json",
                filetypes=[("JSON", "*.json"), ("Все файлы", "*.*")]
            )
        else:
            filename = filedialog.asksaveasfilename(
                title="Сохранить как",
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx"), ("Все файлы", "*.*")]
            )

        if not filename:
            return

        try:
            employees = self.user_model.get_all_employees()

            if fmt == "json":
                with open(filename, "w", encoding="utf-8") as f:
                    json.dump(employees, f, ensure_ascii=False, indent=2)
            else:
                if not HAS_OPENPYXL:
                    raise Exception("openpyxl не установлен")

                wb = Workbook()
                ws = wb.active
                ws.title = "Сотрудники"
                ws.append(["ID", "Логин", "ФИО", "Должность", "Дата приема", "Дата рождения", "Создан"])

                for e in employees:
                    ws.append([
                        e.get("id"),
                        e.get("username"),
                        e.get("full_name"),
                        e.get("position"),
                        e.get("hire_date"),
                        e.get("birth_date"),
                        e.get("created_at")
                    ])

                wb.save(filename)

            messagebox.showinfo("Успех", "Экспорт сотрудников выполнен")
            self.window.destroy()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка экспорта:\n{e}")

    # ---------- Импорт ----------

    def import_employees(self):
        filename = filedialog.askopenfilename(
            title="Выбрать файл",
            filetypes=[("JSON", "*.json"), ("Excel", "*.xlsx"), ("Все файлы", "*.*")]
        )

        if not filename:
            return

        try:
            if filename.lower().endswith(".json"):
                with open(filename, "r", encoding="utf-8") as f:
                    employees = json.load(f)
            else:
                if not HAS_OPENPYXL:
                    raise Exception("openpyxl не установлен")

                wb = load_workbook(filename)
                ws = wb.active
                employees = []

                for row in ws.iter_rows(min_row=2, values_only=True):
                    employees.append({
                        "username": row[1],
                        "full_name": row[2],
                        "position": row[3],
                        "hire_date": row[4],
                        "birth_date": row[5]
                    })

            if not isinstance(employees, list):
                raise Exception("Неверный формат файла")

            confirm = messagebox.askyesno(
                "Подтверждение",
                f"Импортировать {len(employees)} сотрудников?\n\n"
                "Существующие логины будут пропущены."
            )

            if not confirm:
                return

            imported = 0
            skipped = 0

            for emp in employees:
                success = self.user_model.create_user(
                    username=emp.get("username"),
                    password="123456",
                    role="employee",
                    full_name=emp.get("full_name", ""),
                    position=emp.get("position"),
                    hire_date=emp.get("hire_date"),
                    birth_date=emp.get("birth_date")
                )

                if success:
                    imported += 1
                else:
                    skipped += 1

            messagebox.showinfo(
                "Готово",
                f"Импорт завершён:\n\n"
                f"Добавлено: {imported}\n"
                f"Пропущено: {skipped}"
            )
            self.window.destroy()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка импорта:\n{e}")
