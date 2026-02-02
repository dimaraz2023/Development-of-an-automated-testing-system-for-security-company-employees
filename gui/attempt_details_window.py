"""
Окно деталей прохождения теста
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models import Database, TestAttempt, Question
from datetime import datetime


class AttemptDetailsWindow:
    """Окно деталей прохождения"""
    
    def __init__(self, parent, db, attempt_id):
        self.db = db
        self.attempt_id = attempt_id
        self.attempt_model = TestAttempt(db)
        self.question_model = Question(db)
        
        self.attempt = self.attempt_model.get_attempt(attempt_id)
        if not self.attempt:
            messagebox.showerror("Ошибка", "Прохождение не найдено")
            return
        
        self.window = tk.Toplevel(parent)
        self.window.title("Детали прохождения теста")
        # Использовать большую часть экрана для модального окна
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_details()
    
    def create_widgets(self):
        """Создать элементы интерфейса"""
        # Информация о прохождении
        info_frame = tk.LabelFrame(self.window, text="Информация о прохождении", font=("Arial", 10, "bold"))
        info_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.info_text = tk.Text(info_frame, height=4, font=("Arial", 10))
        self.info_text.pack(fill=tk.X, padx=10, pady=10)
        self.info_text.config(state=tk.DISABLED)
        
        # Детали по вопросам
        details_frame = tk.LabelFrame(self.window, text="Ответы на вопросы", font=("Arial", 10, "bold"))
        details_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Таблица ответов
        table_frame = tk.Frame(details_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.details_tree = ttk.Treeview(table_frame, 
                                        columns=("question", "answer", "time", "changes", "video_views"),
                                        show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.details_tree.yview)
        
        self.details_tree.heading("question", text="Вопрос")
        self.details_tree.heading("answer", text="Ответ")
        self.details_tree.heading("time", text="Время (сек)")
        self.details_tree.heading("changes", text="Изменений")
        self.details_tree.heading("video_views", text="Просмотров видео")
        
        self.details_tree.column("question", width=300)
        self.details_tree.column("answer", width=300)
        self.details_tree.column("time", width=100)
        self.details_tree.column("changes", width=100)
        self.details_tree.column("video_views", width=120)
        
        self.details_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Кнопка закрытия
        tk.Button(self.window, text="Закрыть", command=self.window.destroy,
                 font=("Arial", 10), width=15).pack(pady=10)
    
    def load_details(self):
        """Загрузить детали прохождения"""
        # Информация о прохождении
        info_lines = []
        info_lines.append(f"Тест ID: {self.attempt['test_id']}")
        
        if self.attempt['started_at']:
            started = datetime.fromisoformat(self.attempt['started_at'])
            info_lines.append(f"Начало: {started.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if self.attempt['completed_at']:
            completed = datetime.fromisoformat(self.attempt['completed_at'])
            info_lines.append(f"Завершение: {completed.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if self.attempt['started_at']:
                duration = completed - started
                info_lines.append(f"Длительность: {duration}")
        
        if self.attempt['score'] is not None and self.attempt['max_score'] is not None:
            info_lines.append(f"Оценка: {self.attempt['score']:.1f} / {self.attempt['max_score']:.1f}")
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert("1.0", "\n".join(info_lines))
        self.info_text.config(state=tk.DISABLED)
        
        # Ответы на вопросы
        answers = self.attempt_model.get_attempt_answers(self.attempt_id)
        
        for answer in answers:
            # Получить правильные ответы для сравнения
            question_id = answer['question_id']
            # Пропустить вводной вопрос (question_id = -1), у него нет вариантов ответов
            if question_id == -1:
                options = []
                correct_options = []
            else:
                options = self.question_model.get_answer_options(question_id)
                correct_options = [opt['option_text'] for opt in options if opt['is_correct']]
            
            # Форматировать ответ
            answer_text = ""
            if answer['answer_data']:
                if isinstance(answer['answer_data'], list):
                    # Несколько ответов
                    selected_texts = []
                    for opt_id in answer['answer_data']:
                        for opt in options:
                            if str(opt['id']) == str(opt_id):
                                selected_texts.append(opt['option_text'])
                                break
                    answer_text = ", ".join(selected_texts)
                else:
                    # Один ответ или открытый
                    if isinstance(answer['answer_data'], str) and answer['answer_data'].isdigit():
                        # ID варианта
                        for opt in options:
                            if str(opt['id']) == answer['answer_data']:
                                answer_text = opt['option_text']
                                break
                    else:
                        # Текст ответа
                        answer_text = str(answer['answer_data'])
            
            if not answer_text:
                answer_text = "Нет ответа"
            
            # Обрезать текст вопроса
            question_text = answer['question_text']
            if len(question_text) > 50:
                question_text = question_text[:50] + "..."
            
            self.details_tree.insert("", tk.END, values=(
                question_text,
                answer_text[:50] + "..." if len(answer_text) > 50 else answer_text,
                answer['time_spent'] or 0,
                answer['answer_changes'] or 0,
                answer['video_views'] or 0
            ))


