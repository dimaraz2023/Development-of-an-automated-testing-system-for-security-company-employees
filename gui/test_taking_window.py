"""
Окно прохождения теста
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models import Database, Test, Question, TestAttempt
from datetime import datetime
import json
import random


class TestTakingWindow:
    """Окно прохождения теста"""
    
    def __init__(self, parent, db, test_id, employee_id):
        self.db = db
        self.test_id = test_id
        self.employee_id = employee_id
        self.test_model = Test(db)
        self.question_model = Question(db)
        self.attempt_model = TestAttempt(db)
        self.answer_vars = {}

        self.test = self.test_model.get_test(test_id)
        if not self.test:
            messagebox.showerror("Ошибка", "Тест не найден")
            return
        
        # Начать прохождение
        self.attempt_id = self.attempt_model.start_attempt(test_id, employee_id)
        self.start_time = datetime.now()
        
        # Загрузить все вопросы
        random_order = self.test.get('random_order', True)
        all_questions = self.question_model.get_questions(test_id, random_order=False)  # Сначала все вопросы
        print("Загружаем тест:", test_id)
        print("Вопросы из базы:", all_questions)

        # Применить настройки количества вопросов
        total_questions = self.test.get('total_questions')
        show_questions = self.test.get('show_questions')

        
        # Если установлено общее количество вопросов, выбрать случайные из всех
        if total_questions and len(all_questions) > total_questions:
            all_questions = random.sample(all_questions, min(total_questions, len(all_questions)))
        
        # Если установлено количество показываемых вопросов, выбрать случайные
        if show_questions and len(all_questions) > show_questions:
            self.questions = random.sample(all_questions, show_questions)
        else:
            self.questions = all_questions
        
        # Применить случайный порядок, если включен
        if random_order:
            random.shuffle(self.questions)
        
        # Добавить вводной вопрос в начало, если включен параметр уверенности и есть текст вопроса
        enable_confidence = self.test.get('enable_confidence', False)
        intro_question_text = self.test.get('intro_question_text')
        if enable_confidence and intro_question_text:
            # Создать специальный вопрос для вводного текста
            intro_question = {
                'id': -1,  # Специальный ID для вводного вопроса
                'question_text': intro_question_text,
                'question_type': 'open',
                'is_intro': True
            }
            self.questions.insert(0, intro_question)
        
        self.current_question_index = 0
        self.answers = {}  # {question_id: answer_data}
        self.question_start_times = {}  # {question_id: start_time}
        self.answer_changes = {}  # {question_id: count}
        self.video_views = {}  # {question_id: count}
        self.input_start_times = {}  # {question_id: input_start_time}
        self.input_end_times = {}  # {question_id: input_end_time}
        self.char_counts = {}  # {question_id: char_count}
        
        self.window = tk.Toplevel(parent)
        self.window.title(f"Прохождение теста: {self.test['title']}")
        # Использовать большую часть экрана для модального окна
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        # Если первый вопрос — вводный, не загружаем сразу обычный вопрос
        first_question = self.questions[0]
        if first_question.get('is_intro'):
            self.show_intro_screen(first_question)
        else:
            self.load_question(0)


    
    def create_widgets(self):
        """Создать элементы интерфейса"""
        # Заголовок
        header_frame = tk.Frame(self.window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(header_frame, text=self.test['title'], font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        
        self.progress_label = tk.Label(header_frame, text="", font=("Arial", 10))
        self.progress_label.pack(side=tk.RIGHT)
        
        # Описание теста
        if self.test['description']:
            desc_label = tk.Label(self.window, text=self.test['description'], 
                                 font=("Arial", 9), wraplength=800, justify=tk.LEFT)
            desc_label.pack(padx=10, pady=5)
        
        # Фрейм для вопроса
        self.question_frame = tk.LabelFrame(self.window, text="Вопрос", font=("Arial", 11, "bold"))
        self.question_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Фрейм для ответов
        self.answer_frame = tk.Frame(self.question_frame)
        self.answer_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Кнопки навигации
        nav_frame = tk.Frame(self.window)
        nav_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(nav_frame, text="← Предыдущий", command=self.prev_question,
                 font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(nav_frame, text="Следующий →", command=self.next_question,
                 font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(nav_frame, text="Пропустить", command=self.skip_question,
                 font=("Arial", 10), bg="#ffa500", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(nav_frame, text="Завершить тест", command=self.complete_test,
                 font=("Arial", 10, "bold"), bg="#ff6b6b", fg="white").pack(side=tk.RIGHT, padx=5)

    def show_intro_screen(self, intro_question):
        """Показ вводного сообщения с кнопкой 'Начать тест' и таймером"""
        for widget in self.answer_frame.winfo_children():
            widget.destroy()

        self.current_intro_question = intro_question
        self.intro_start_time = datetime.now()

        label = tk.Label(
            self.answer_frame,
            text=intro_question.get('question_text', ''),
            font=("Arial", 11),
            wraplength=800,
            justify=tk.LEFT
        )
        label.pack(anchor=tk.W, pady=20)

        start_btn = tk.Button(
            self.answer_frame,
            text="Начать тест",
            font=("Arial", 11, "bold"),
            command=self.finish_intro_and_start_test
        )
        start_btn.pack(pady=20)

        self.progress_label.config(text="Инструкция")

    def finish_intro_and_start_test(self):
        """Зафиксировать время чтения вводного сообщения и перейти к первому вопросу"""
        intro = self.current_intro_question
        intro_end_time = datetime.now()
        intro_text = intro.get('question_text', '')

        # Сохраняем данные для question_id = -1
        self.input_start_times[-1] = self.intro_start_time.isoformat()
        self.input_end_times[-1] = intro_end_time.isoformat()
        self.char_counts[-1] = len(intro_text)

        # Переходим к первому реальному вопросу
        self.load_question(1)

    def load_question(self, index):
        """Загрузить вопрос"""
        if index < 0 or index >= len(self.questions):
            return

        self.current_question_index = index
        question = self.questions[index]

        for widget in self.answer_frame.winfo_children():
            widget.destroy()

        if question['id'] not in self.question_start_times:
            self.question_start_times[question['id']] = datetime.now()
            self.answer_changes[question['id']] = 0
            self.video_views[question['id']] = 0

        question_label = tk.Label(self.answer_frame, text=question.get('question_text', ''),
                                  font=("Arial", 11), wraplength=800, justify=tk.LEFT)
        question_label.pack(anchor=tk.W, pady=10)
        self.question_start_times[question['id']] = datetime.now()
        # ---- СЧЁТЧИК СИМВОЛОВ (ОБЯЗАТЕЛЬНО) ----
        total_symbols = len(question.get('question_text', ''))

        base_text = question.get('question_text', '')
        total_symbols = len(base_text)

        # Изображение
        if question.get('image_path'):
            self.has_image = self.has_image if hasattr(self, 'has_image') else {}
            self.has_image[question['id']] = True
            try:
                import os
                if os.path.exists(question['image_path']):
                    from PIL import Image, ImageTk
                    img = Image.open(question['image_path'])
                    img.thumbnail((400, 300))
                    photo = ImageTk.PhotoImage(img)
                    img_label = tk.Label(self.answer_frame, image=photo)
                    img_label.image = photo  # Сохраняем ссылку
                    img_label.pack(pady=10)
                else:
                    tk.Label(self.answer_frame, text=f"Изображение не найдено: {question['image_path']}",
                             font=("Arial", 9), fg="red").pack(pady=5)
            except Exception as e:
                tk.Label(self.answer_frame, text=f"Ошибка загрузки изображения: {str(e)}",
                         font=("Arial", 9), fg="red").pack(pady=5)

        # Видео
        if question.get('video_path'):
            self.video_durations = self.video_durations if hasattr(self, 'video_durations') else {}
            self.video_durations[question['id']] = question.get('video_duration', 0)
            video_frame = tk.Frame(self.answer_frame)
            video_frame.pack(pady=10)

            tk.Label(video_frame, text="Видеофайл: " + question['video_path'],
                     font=("Arial", 9)).pack(side=tk.LEFT, padx=5)

            def play_video():
                self.video_views[question['id']] = self.video_views.get(question['id'], 0) + 1
                import os
                try:
                    if os.path.exists(question['video_path']):
                        os.startfile(question['video_path'])
                    else:
                        messagebox.showerror("Ошибка", f"Видеофайл не найден: {question['video_path']}")
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Не удалось открыть видео: {str(e)}")

            tk.Button(video_frame, text="Просмотреть видео", command=play_video,
                      font=("Arial", 9)).pack(side=tk.LEFT, padx=5)

        # Варианты ответов
        question_type = question['question_type']

        if question_type in ['single', 'multiple']:
            random_order = self.test.get('random_order', True)
            if question['id'] == -1:
                options = []
            else:
                options = self.question_model.get_answer_options(question['id'], random_order=random_order)
                for opt in options:
                    total_symbols += len(opt.get('option_text', ''))
                print("Текущий вопрос:", question)
                print("Варианты ответа:", options)
            self.answer_vars = {}

            if question_type == 'single':
                var = tk.StringVar()
                if question['id'] in self.answers:
                    var.set(str(self.answers[question['id']]))
                else:
                    var.set("")

                if options:
                    for option in options:
                        rb = tk.Radiobutton(self.answer_frame, text=option['option_text'],
                                            variable=var, value=str(option['id']),
                                            font=("Arial", 10),
                                            command=lambda qid=question['id']: self.save_answer(qid))
                        rb.pack(anchor=tk.W, padx=20, pady=5)
                else:
                    tk.Label(self.answer_frame, text="Нет вариантов ответов для этого вопроса",
                             font=("Arial", 10), fg="red").pack(anchor=tk.W, padx=20, pady=5)

                self.answer_vars[question['id']] = var
            else:  # multiple
                if options:
                    for option in options:
                        var = tk.BooleanVar()
                        if question['id'] in self.answers:
                            if str(option['id']) in self.answers[question['id']]:
                                var.set(True)

                        cb = tk.Checkbutton(self.answer_frame, text=option['option_text'],
                                            variable=var, font=("Arial", 10),
                                            command=lambda qid=question['id']: self.save_answer(qid))
                        cb.pack(anchor=tk.W, padx=20, pady=5)

                        if question['id'] not in self.answer_vars:
                            self.answer_vars[question['id']] = []
                        self.answer_vars[question['id']].append((var, option['id']))
                else:
                    tk.Label(self.answer_frame, text="Нет вариантов ответов для этого вопроса",
                             font=("Arial", 10), fg="red").pack(anchor=tk.W, padx=20, pady=5)
                    self.answer_vars[question['id']] = []
        else:  # open
            text_widget = tk.Text(self.answer_frame, width=70, height=10, font=("Arial", 10))
            text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            if question['id'] in self.answers:
                text_widget.insert("1.0", self.answers[question['id']])

            def on_focus_in(event=None):
                if question['id'] not in self.input_start_times:
                    self.input_start_times[question['id']] = datetime.now().isoformat()

            def on_text_change(event=None):
                current_text = text_widget.get("1.0", tk.END).strip()
                self.answers[question['id']] = current_text
                self.input_end_times[question['id']] = datetime.now().isoformat()
                self.char_counts[question['id']] = len(current_text)
                self.answer_changes[question['id']] = self.answer_changes.get(question['id'], 0) + 1

            def on_focus_out(event=None):
                if question['id'] in self.input_start_times:
                    self.input_end_times[question['id']] = datetime.now().isoformat()
                    current_text = text_widget.get("1.0", tk.END).strip()
                    self.char_counts[question['id']] = len(current_text)

            text_widget.bind('<FocusIn>', on_focus_in)
            text_widget.bind('<KeyRelease>', on_text_change)
            text_widget.bind('<FocusOut>', on_focus_out)
            text_widget.bind('<Button-1>', lambda e: on_focus_in() if question['id'] not in self.input_start_times else None)

            self.setup_text_bindings(text_widget)
            self.answer_vars[question['id']] = text_widget

        self.char_counts[question['id']] = total_symbols
        self.update_progress()

    
    def save_answer(self, question_id):
        """Сохранить ответ на вопрос"""
        question = None
        for q in self.questions:
            if q['id'] == question_id:
                question = q
                break
        
        if not question:
            return
        
        # Увеличить счетчик изменений
        self.answer_changes[question_id] = self.answer_changes.get(question_id, 0) + 1

        start_time = self.question_start_times.get(question_id)
        end_time = datetime.now()

        if question['question_type'] == 'single':
            if question_id in self.answer_vars:
                var = self.answer_vars[question_id]
                self.answers[question_id] = var.get()
        elif question['question_type'] == 'multiple':
            selected = []
            if question_id in self.answer_vars:
                for var, option_id in self.answer_vars[question_id]:
                    if var.get():
                        selected.append(str(option_id))
            self.answers[question_id] = selected
        # Для open ответ уже сохранен в on_text_change
    
    def prev_question(self):
        """Перейти к предыдущему вопросу"""
        if self.current_question_index > 0:
            # Сохранить текущий ответ перед переходом
            if self.current_question_index < len(self.questions):
                current_question = self.questions[self.current_question_index]
                self.save_answer(current_question['id'])
            self.load_question(self.current_question_index - 1)
    
    def next_question(self):
        """Перейти к следующему вопросу"""
        if self.current_question_index < len(self.questions) - 1:
            # Сохранить текущий ответ перед переходом
            current_question = self.questions[self.current_question_index]
            self.save_answer(current_question['id'])
            self.load_question(self.current_question_index + 1)
    
    def skip_question(self):
        """Пропустить вопрос (переместить в конец)"""
        if len(self.questions) <= 1:
            # Если остался один вопрос, нельзя его пропустить
            return
        
        # Сохранить текущий ответ (если есть)
        current_question = self.questions[self.current_question_index]
        self.save_answer(current_question['id'])
        
        # Переместить текущий вопрос в конец списка
        skipped_question = self.questions.pop(self.current_question_index)
        self.questions.append(skipped_question)
        
        # Если мы были на последнем вопросе, перейти к предыдущему
        # Иначе остаться на том же индексе (который теперь указывает на следующий вопрос)
        if self.current_question_index >= len(self.questions):
            self.current_question_index = len(self.questions) - 1
        
        # Загрузить текущий вопрос (который теперь на месте пропущенного)
        self.load_question(self.current_question_index)
    
    def update_progress(self):
        """Обновить индикатор прогресса"""
        current = self.current_question_index + 1
        total = len(self.questions)
        self.progress_label.config(text=f"Вопрос {current} из {total}")
    
    def complete_test(self):
        """Завершить тест"""
        if not messagebox.askyesno("Подтверждение", "Вы уверены, что хотите завершить тест?"):
            return
        
        # Сохранить все ответы
        score = 0
        max_score = 0
        
        for question in self.questions:
            question_id = question['id']
            question_type = question['question_type']
            
            # Вычислить время на вопрос
            start_time = self.question_start_times.get(question_id, self.start_time)
            time_spent = int((datetime.now() - start_time).total_seconds())
            
            # Сохранить ответ
            answer_data = self.answers.get(question_id, None)
            if answer_data is None:
                answer_data = "" if question_type == 'open' else []
            
            # Получить данные о времени ввода и количестве символов
            input_start_time = self.input_start_times.get(question_id)
            input_end_time = self.input_end_times.get(question_id)
            char_count = self.char_counts.get(question_id, 0)

            # Если пользователь не отвечал — считаем пропуск
            if question_id not in self.answers or self.answers.get(question_id) in ("", [], None):
                self.answer_changes[question_id] = self.answer_changes.get(question_id, 0)
            
            # Если время окончания не зафиксировано, зафиксировать сейчас
            if input_start_time and not input_end_time:
                input_end_time = datetime.now().isoformat()
            
            # Если время начала не зафиксировано, использовать время начала вопроса
            if not input_start_time:
                input_start_time = self.question_start_times.get(question_id, self.start_time)
                if isinstance(input_start_time, datetime):
                    input_start_time = input_start_time.isoformat()

            start_time = self.question_start_times.get(question_id, self.start_time)
            end_time = datetime.now()

            # Приводим к ISO, чтобы не было None
            started_at = start_time.isoformat() if isinstance(start_time, datetime) else str(start_time)
            answered_at = end_time.isoformat()

            self.attempt_model.save_answer(
                self.attempt_id,
                question_id,
                answer_data,
                time_spent,
                self.answer_changes.get(question_id, 0),
                self.video_views.get(question_id, 0),
                started_at,  # <-- здесь используем новую переменную
                answered_at,  # <-- здесь используем новую переменную
                char_count
            )
            
            # Подсчитать баллы (только для тестов с правильными ответами и не для вводного вопроса)
            if question_id != -1 and not self.test['is_behavioral'] and question_type in ['single', 'multiple']:
                max_score += 1
                options = self.question_model.get_answer_options(question_id)
                correct_options = [str(opt['id']) for opt in options if opt['is_correct']]
                
                if question_type == 'single':
                    if answer_data in correct_options:
                        score += 1
                else:  # multiple
                    if set(answer_data) == set(correct_options):
                        score += 1
        
        # Завершить прохождение
        if not self.test['is_behavioral']:
            self.attempt_model.complete_attempt(self.attempt_id, score, max_score)
        else:
            self.attempt_model.complete_attempt(self.attempt_id, None, None)

        # Вычислить метрики уверенности только если параметр включен
        confidence_score = None
        if self.test.get('enable_confidence', False):
            confidence_metrics = self.attempt_model.get_confidence_metrics(self.attempt_id)
            confidence_score = confidence_metrics.get('FinalScore')

        # Показать результат
        if self.test['is_behavioral']:
            message = "Спасибо за прохождение теста!"
            if self.test.get('enable_confidence', False) and confidence_score is not None:
                message += f"\n\nДополнительная оценка уверенности: {confidence_score:.1f} из 10"
            messagebox.showinfo("Тест завершен", message)
        else:
            percentage = (score / max_score * 100) if max_score > 0 else 0
            message = f"Ваш результат: {score:.1f} из {max_score:.1f} ({percentage:.1f}%)"
            if self.test.get('enable_confidence', False) and confidence_score is not None:
                message += f"\n\nДополнительная оценка уверенности: {confidence_score:.1f} из 10"
            messagebox.showinfo("Тест завершен", message)

        self.window.destroy()
    
    def setup_text_bindings(self, text_widget):
        """Настроить стандартные горячие клавиши для текстового поля"""
        # Ctrl+V - Вставить
        text_widget.bind('<Control-v>', lambda e: self.paste_text(text_widget))
        text_widget.bind('<Control-V>', lambda e: self.paste_text(text_widget))
        
        # Ctrl+C - Копировать
        text_widget.bind('<Control-c>', lambda e: self.copy_text(text_widget))
        text_widget.bind('<Control-C>', lambda e: self.copy_text(text_widget))
        
        # Ctrl+X - Вырезать
        text_widget.bind('<Control-x>', lambda e: self.cut_text(text_widget))
        text_widget.bind('<Control-X>', lambda e: self.cut_text(text_widget))
        
        # Ctrl+A - Выделить все
        text_widget.bind('<Control-a>', lambda e: self.select_all(text_widget))
        text_widget.bind('<Control-A>', lambda e: self.select_all(text_widget))
    
    def paste_text(self, text_widget):
        """Вставить текст из буфера обмена"""
        try:
            text_widget.event_generate("<<Paste>>")
        except:
            try:
                # Альтернативный способ
                clipboard_text = self.window.clipboard_get()
                if clipboard_text:
                    text_widget.insert(tk.INSERT, clipboard_text)
            except:
                pass
        return "break"
    
    def copy_text(self, text_widget):
        """Копировать выделенный текст"""
        try:
            text_widget.event_generate("<<Copy>>")
        except:
            pass
        return "break"
    
    def cut_text(self, text_widget):
        """Вырезать выделенный текст"""
        try:
            text_widget.event_generate("<<Cut>>")
        except:
            pass
        return "break"
    
    def select_all(self, text_widget):
        """Выделить весь текст"""
        text_widget.tag_add(tk.SEL, "1.0", tk.END)
        text_widget.mark_set(tk.INSERT, "1.0")
        text_widget.see(tk.INSERT)
        return "break"

