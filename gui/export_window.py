"""
Окно экспорта и импорта данных
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from models import Database, Test, TestAttempt, Question
import json
from datetime import datetime
try:
    from openpyxl import Workbook
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


class ExportWindow:
    """Окно экспорта"""
    
    def __init__(self, parent, db, export_type):
        self.db = db
        self.export_type = export_type  # "tests" or "results"
        self.test_model = Test(db)
        self.attempt_model = TestAttempt(db)
        self.question_model = Question(db)
        
        self.window = tk.Toplevel(parent)
        self.window.title("Экспорт данных")
        # Использовать большую часть экрана для модального окна
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()


class ImportWindow:
    """Окно импорта тестов"""
    
    def __init__(self, parent, db, user_id):
        self.db = db
        self.user_id = user_id
        self.test_model = Test(db)
        
        self.window = tk.Toplevel(parent)
        self.window.title("Импорт тестов")
        # Использовать большую часть экрана для модального окна
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Создать элементы интерфейса"""
        # Заголовок
        title_label = tk.Label(self.window, 
                             text="Импорт тестов",
                             font=("Arial", 14, "bold"))
        title_label.pack(pady=20)
        
        # Информация
        info_frame = tk.LabelFrame(self.window, text="Информация", font=("Arial", 10, "bold"))
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        info_text = tk.Text(info_frame, height=4, wrap=tk.WORD, font=("Arial", 9))
        info_text.pack(fill=tk.X, padx=10, pady=10)
        info_text.insert("1.0", 
            "Импорт тестов из JSON файла, созданного функцией экспорта.\n"
            "Все тесты будут импортированы с новыми ID. "
            "Если тест с таким названием уже существует, будет создан новый тест.")
        info_text.config(state=tk.DISABLED)
        
        # Кнопки
        buttons_frame = tk.Frame(self.window)
        buttons_frame.pack(pady=20)
        
        tk.Button(buttons_frame, text="Выбрать файл и импортировать", command=self.import_tests,
                 font=("Arial", 10), width=25).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Отмена", command=self.window.destroy,
                 font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
    
    def import_tests(self):
        """Выполнить импорт тестов"""
        # Выбрать файл
        filename = filedialog.askopenfilename(
            title="Выбрать файл для импорта",
            filetypes=[("JSON", "*.json"), ("Все файлы", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            # Загрузить данные из JSON
            with open(filename, 'r', encoding='utf-8') as f:
                tests_data = json.load(f)
            
            if not isinstance(tests_data, list):
                messagebox.showerror("Ошибка", "Неверный формат файла. Ожидается массив тестов.")
                return
            
            if len(tests_data) == 0:
                messagebox.showwarning("Предупреждение", "Файл не содержит тестов для импорта.")
                return
            
            # Подтверждение
            result = messagebox.askyesno(
                "Подтверждение",
                f"Импортировать {len(tests_data)} тест(ов)?\n\n"
                "Все тесты будут созданы заново с новыми ID."
            )
            
            if not result:
                return
            
            # Импортировать тесты
            import_result = self.test_model.import_tests(tests_data, self.user_id)
            
            # Показать результат
            message = (f"Импорт завершен!\n\n"
                      f"Успешно импортировано: {import_result['imported']}\n"
                      f"Ошибок: {import_result['errors']}")
            
            if import_result['errors'] > 0:
                messagebox.showwarning("Импорт завершен с ошибками", message)
            else:
                messagebox.showinfo("Успех", message)
            
            self.window.destroy()
        except json.JSONDecodeError:
            messagebox.showerror("Ошибка", "Неверный формат JSON файла.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка импорта: {str(e)}")


class ExportWindow:
    """Окно экспорта"""
    
    def __init__(self, parent, db, export_type):
        self.db = db
        self.export_type = export_type  # "tests" or "results"
        self.test_model = Test(db)
        self.attempt_model = TestAttempt(db)
        self.question_model = Question(db)
        
        self.window = tk.Toplevel(parent)
        self.window.title("Экспорт данных")
        # Использовать большую часть экрана для модального окна
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Создать элементы интерфейса"""
        # Тип экспорта
        type_label = tk.Label(self.window, 
                             text="Экспорт тестов" if self.export_type == "tests" else "Экспорт результатов",
                             font=("Arial", 12, "bold"))
        type_label.pack(pady=20)
        
        # Формат экспорта
        format_frame = tk.LabelFrame(self.window, text="Формат экспорта", font=("Arial", 10, "bold"))
        format_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.format_var = tk.StringVar(value="json")
        
        tk.Radiobutton(format_frame, text="JSON", variable=self.format_var,
                      value="json", font=("Arial", 10)).pack(anchor=tk.W, padx=10, pady=5)
        
        if HAS_OPENPYXL:
            tk.Radiobutton(format_frame, text="Excel", variable=self.format_var,
                          value="excel", font=("Arial", 10)).pack(anchor=tk.W, padx=10, pady=5)
        else:
            tk.Label(format_frame, text="Excel (требуется openpyxl)", 
                    font=("Arial", 9), fg="gray").pack(anchor=tk.W, padx=10, pady=5)
        
        # Кнопки
        buttons_frame = tk.Frame(self.window)
        buttons_frame.pack(pady=20)
        
        tk.Button(buttons_frame, text="Экспортировать", command=self.export,
                 font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Отмена", command=self.window.destroy,
                 font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
    
    def export(self):
        """Выполнить экспорт"""
        format_type = self.format_var.get()
        
        # Выбрать файл для сохранения
        if format_type == "json":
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
            if self.export_type == "tests":
                self.export_tests(filename, format_type)
            else:
                self.export_results(filename, format_type)
            
            messagebox.showinfo("Успех", "Экспорт выполнен успешно")
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка экспорта: {str(e)}")
    
    def export_tests(self, filename, format_type):
        """Экспорт тестов"""
        tests = self.test_model.get_all_tests()
        data = []
        
        for test in tests:
            test_data = {
                'id': test['id'],
                'title': test['title'],
                'description': test['description'],
                'is_behavioral': test['is_behavioral'],
                'random_order': test.get('random_order', True),
                'total_questions': test.get('total_questions'),
                'show_questions': test.get('show_questions'),
                'min_pass_score': test.get('min_pass_score', 50.0),
                'intro_question_text': test.get('intro_question_text'),
                'enable_confidence': test.get('enable_confidence', False),
                'created_at': test['created_at'],
                'questions': []
            }
            
            questions = self.question_model.get_questions(test['id'])
            for question in questions:
                q_data = {
                    'id': question['id'],
                    'text': question['question_text'],
                    'type': question['question_type'],
                    'image_path': question['image_path'],
                    'video_path': question['video_path'],
                    'options': []
                }
                
                options = self.question_model.get_answer_options(question['id'])
                for option in options:
                    q_data['options'].append({
                        'id': option['id'],
                        'text': option['option_text'],
                        'is_correct': option['is_correct']
                    })
                
                test_data['questions'].append(q_data)
            
            data.append(test_data)
        
        if format_type == "json":
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        else:  # excel
            if not HAS_OPENPYXL:
                raise Exception("openpyxl не установлен")
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Тесты"
            
            # Заголовки
            ws.append(['ID', 'Название', 'Описание', 'Тип', 'Дата создания', 'Кол-во вопросов'])
            
            for test in data:
                ws.append([
                    test['id'],
                    test['title'],
                    test['description'] or '',
                    'Поведенческий' if test['is_behavioral'] else 'Обычный',
                    test['created_at'],
                    len(test['questions'])
                ])
            
            wb.save(filename)
    
    def export_results(self, filename, format_type):
        """Экспорт результатов"""
        attempts = self.attempt_model.get_all_attempts()
        data = []
        
        for attempt in attempts:
            attempt_data = {
                'id': attempt['id'],
                'test_id': attempt['test_id'],
                'test_title': attempt['test_title'],
                'employee_username': attempt['employee_username'],
                'employee_full_name': attempt['employee_full_name'],
                'started_at': attempt['started_at'],
                'completed_at': attempt['completed_at'],
                'score': attempt['score'],
                'max_score': attempt['max_score'],
                'answers': []
            }
            
            answers = self.attempt_model.get_attempt_answers(attempt['id'])
            for answer in answers:
                attempt_data['answers'].append({
                    'question_text': answer['question_text'],
                    'answer_data': answer['answer_data'],
                    'time_spent': answer['time_spent'],
                    'answer_changes': answer['answer_changes'],
                    'video_views': answer['video_views']
                })
            
            data.append(attempt_data)
        
        if format_type == "json":
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        else:  # excel
            if not HAS_OPENPYXL:
                raise Exception("openpyxl не установлен")
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Результаты"
            
            # Заголовки
            ws.append(['ID', 'Тест', 'Сотрудник', 'Начало', 'Завершение', 'Оценка', 'Макс. оценка'])
            
            for attempt in data:
                score_text = ""
                if attempt['score'] is not None and attempt['max_score'] is not None:
                    score_text = f"{attempt['score']:.1f} / {attempt['max_score']:.1f}"
                
                employee_name = attempt['employee_full_name'] or attempt['employee_username']
                
                ws.append([
                    attempt['id'],
                    attempt['test_title'],
                    employee_name,
                    attempt['started_at'] or '',
                    attempt['completed_at'] or '',
                    attempt['score'] or '',
                    attempt['max_score'] or ''
                ])
            
            wb.save(filename)


