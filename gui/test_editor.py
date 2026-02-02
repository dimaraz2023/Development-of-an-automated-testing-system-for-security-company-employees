"""
Окно редактирования теста
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models import Database, Test, Question


class TestEditorWindow:
    """Окно редактирования теста"""

    def __init__(self, parent, db, test_id, user_id):
        self.db = db
        self.test_id = test_id
        self.user_id = user_id
        self.test_model = Test(db)
        self.question_model = Question(db)

        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование теста" if test_id else "Создание теста")
        self.window.geometry("1000x700")
        self.window.minsize(800, 600)
        self.window.transient(parent)
        self.window.grab_set()

        self.create_widgets()
        self.load_test_data()

    def wrap_text(self, text, max_chars):
        words = text.split()
        lines = []
        line = ""
        for w in words:
            if len(line) + len(w) + 1 <= max_chars:
                line += (" " if line else "") + w
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)
        return "\n".join(lines), len(lines)

    def update_treeview_rowheight(self, max_lines):
        style = ttk.Style()
        style.configure("Treeview", rowheight=max(30, max_lines * 20))



    def create_widgets(self):
        """Создать элементы интерфейса"""
        info_frame = tk.LabelFrame(self.window, text="Информация о тесте", font=("Arial", 10, "bold"))
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(info_frame, text="Название:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.title_entry = tk.Entry(info_frame, width=50, font=("Arial", 10))
        self.title_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        tk.Label(info_frame, text="Описание:", font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=10, sticky="ne")
        self.description_text = tk.Text(info_frame, width=50, height=3, font=("Arial", 10))
        self.description_text.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        self.setup_text_bindings(self.description_text)

        self.is_behavioral_var = tk.BooleanVar()
        tk.Checkbutton(info_frame, text="Поведенческий тест (без правильных ответов)",
                       variable=self.is_behavioral_var, font=("Arial", 10)).grid(
            row=2, column=0, columnspan=2, padx=10, pady=10, sticky="w")

        self.random_order_var = tk.BooleanVar(value=True)
        tk.Checkbutton(info_frame, text="Случайное чередование вопросов и ответов",
                       variable=self.random_order_var, font=("Arial", 10)).grid(
            row=3, column=0, columnspan=2, padx=10, pady=10, sticky="w")

        tk.Label(info_frame, text="Показывать вопросов:", font=("Arial", 10)).grid(
            row=4, column=0, padx=10, pady=10, sticky="e")
        self.show_questions_entry = tk.Entry(info_frame, width=20, font=("Arial", 10))
        self.show_questions_entry.grid(row=4, column=1, padx=10, pady=10, sticky="w")
        tk.Label(info_frame, text="(оставьте пустым, чтобы показать все)",
                 font=("Arial", 8), fg="gray").grid(row=4, column=1, padx=(150, 10), pady=10, sticky="w")

        tk.Label(info_frame, text="Минимальный порог сдачи (%):", font=("Arial", 10)).grid(
            row=5, column=0, padx=10, pady=10, sticky="e")
        self.min_pass_score_entry = tk.Entry(info_frame, width=20, font=("Arial", 10))
        self.min_pass_score_entry.insert(0, "50.0")
        self.min_pass_score_entry.grid(row=5, column=1, padx=10, pady=10, sticky="w")
        tk.Label(info_frame, text="(минимальный процент для успешной сдачи теста)",
                 font=("Arial", 8), fg="gray").grid(row=5, column=1, padx=(150, 10), pady=10, sticky="w")

        self.enable_confidence_var = tk.BooleanVar()
        tk.Checkbutton(info_frame, text="Включить параметр уверенности",
                       variable=self.enable_confidence_var, font=("Arial", 10)).grid(
            row=6, column=0, columnspan=2, padx=10, pady=10, sticky="w")

        tk.Label(info_frame, text="Вводной вопрос:", font=("Arial", 10)).grid(
            row=7, column=0, padx=10, pady=10, sticky="ne")
        self.intro_question_text = tk.Text(info_frame, width=50, height=4, font=("Arial", 10))
        self.intro_question_text.grid(row=7, column=1, padx=10, pady=10, sticky="w")
        tk.Label(info_frame,
                 text="(первый вопрос, поясняющий тест - используется для вычисления коэффициента уверенности)",
                 font=("Arial", 8), fg="gray").grid(row=7, column=1, padx=(365, 10), pady=10, sticky="w")
        self.setup_text_bindings(self.intro_question_text)

        # Кнопки управления тестом
        buttons_frame = tk.Frame(self.window)
        buttons_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(buttons_frame, text="Сохранить тест", command=self.save_test,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons_frame, text="Добавить вопрос", command=self.add_question,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        # Список вопросов
        questions_frame = tk.LabelFrame(self.window, text="Вопросы", font=("Arial", 10, "bold"))
        questions_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                # Кнопки управления вопросами
        question_buttons = tk.Frame(questions_frame)
        question_buttons.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(question_buttons, text="Редактировать", command=self.edit_question,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(question_buttons, text="Удалить", command=self.delete_question,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        close_button = tk.Button(self.window, text="Закрыть", command=self.window.destroy,
                                 font=("Arial", 10), width=15)
        close_button.pack(pady=10)
        
        table_frame = tk.Frame(questions_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # ❌ ID не отображаем, но будем хранить его в iid строки
        self.questions_tree = ttk.Treeview(
            table_frame,
            columns=("text", "type"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.questions_tree.yview)

        self.questions_tree.heading("text", text="Текст вопроса")
        self.questions_tree.heading("type", text="Тип")

        self.questions_tree.column("text", width=650, anchor="w")
        self.questions_tree.column("type", width=200, anchor="center")

        self.questions_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)



        self.questions_tree.bind("<Double-1>", lambda e: self.edit_question())

    def load_test_data(self):
        """Загрузить данные теста"""
        if self.test_id:
            test = self.test_model.get_test(self.test_id)
            if test:
                self.title_entry.insert(0, test['title'])
                self.description_text.insert("1.0", test['description'] or "")
                self.is_behavioral_var.set(test['is_behavioral'])
                self.random_order_var.set(test.get('random_order', True))

                if test.get('show_questions'):
                    self.show_questions_entry.insert(0, str(test['show_questions']))

                min_pass_score = test.get('min_pass_score', 50.0)
                self.min_pass_score_entry.delete(0, tk.END)
                self.min_pass_score_entry.insert(0, str(min_pass_score))
                self.enable_confidence_var.set(test.get('enable_confidence', False))

                intro_question = test.get('intro_question_text', '')
                self.intro_question_text.delete("1.0", tk.END)
                if intro_question:
                    self.intro_question_text.insert("1.0", intro_question)

                self.load_questions()

    def load_questions(self):
        if not self.test_id:
            return

        for item in self.questions_tree.get_children():
            self.questions_tree.delete(item)

        questions = self.question_model.get_questions(self.test_id)

        type_names = {
            'single': 'Один ответ',
            'multiple': 'Несколько ответов',
            'video': 'Видеовопрос',
            'open': 'Без ответа'
        }

        max_lines = 1

        for q in questions:
            wrapped_text, lines = self.wrap_text(q['question_text'], 80)
            max_lines = max(max_lines, lines)

            type_name = type_names.get(q['question_type'], q['question_type'])

            self.questions_tree.insert("", tk.END, iid=str(q['id']), values=(
                wrapped_text,
                type_name
            ))

        self.update_treeview_rowheight(max_lines)


    def save_test(self):
        """Сохранить тест"""
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showerror("Ошибка", "Введите название теста")
            return

        description = self.description_text.get("1.0", tk.END).strip()
        is_behavioral = self.is_behavioral_var.get()
        random_order = self.random_order_var.get()

        show_questions = None
        try:
            show_text = self.show_questions_entry.get().strip()
            if show_text:
                show_questions = int(show_text)
                if show_questions <= 0:
                    messagebox.showerror("Ошибка", "Количество показываемых вопросов должно быть больше 0")
                    return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число для показываемых вопросов")
            return

        min_pass_score = 50.0
        try:
            min_pass_text = self.min_pass_score_entry.get().strip()
            if min_pass_text:
                min_pass_score = float(min_pass_text)
                if min_pass_score < 0 or min_pass_score > 100:
                    messagebox.showerror("Ошибка", "Минимальный порог сдачи должен быть от 0 до 100")
                    return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число для минимального порога сдачи")
            return

        intro_question_text = self.intro_question_text.get("1.0", tk.END).strip()
        enable_confidence = self.enable_confidence_var.get()

        if self.test_id:
            if self.test_model.update_test(
                self.test_id,
                title,
                description,
                is_behavioral,
                random_order,
                None,
                show_questions,
                min_pass_score,
                intro_question_text,
                enable_confidence
            ):
                messagebox.showinfo("Успех", "Тест обновлен")
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить тест")
        else:
            test_id = self.test_model.create_test(
                title,
                description,
                self.user_id,
                is_behavioral,
                random_order,
                None,
                show_questions,
                min_pass_score,
                intro_question_text,
                enable_confidence
            )
            if test_id:
                self.test_id = test_id
                self.window.title("Редактирование теста")
                messagebox.showinfo("Успех", "Тест создан")
                self.load_questions()
            else:
                messagebox.showerror("Ошибка", "Не удалось создать тест")

    def add_question(self):
        """Добавить вопрос"""
        if not self.test_id:
            messagebox.showwarning("Предупреждение", "Сначала сохраните тест")
            return

        from gui.question_editor import QuestionEditorWindow
        editor = QuestionEditorWindow(self.window, self.db, self.test_id, None)
        self.window.wait_window(editor.window)
        self.load_questions()

    def edit_question(self):
        """Редактировать вопрос"""
        if not self.test_id:
            return

        selection = self.questions_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите вопрос для редактирования")
            return

        # ✅ Теперь тут реальный ID вопроса из БД
        question_id = int(selection[0])

        from gui.question_editor import QuestionEditorWindow
        editor = QuestionEditorWindow(self.window, self.db, self.test_id, question_id)
        self.window.wait_window(editor.window)
        self.load_questions()

    def delete_question(self):
        """Удалить вопрос"""
        selection = self.questions_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите вопрос для удаления")
            return

        if not messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот вопрос?"):
            return

        # ✅ Реальный ID из iid
        question_id = int(selection[0])

        if self.question_model.delete_question(question_id):
            messagebox.showinfo("Успех", "Вопрос удален")
            self.load_questions()
        else:
            messagebox.showerror("Ошибка", "Не удалось удалить вопрос")

    def setup_text_bindings(self, text_widget):
        """Настроить стандартные горячие клавиши для текстового поля"""
        text_widget.bind('<Control-v>', lambda e: self.paste_text(text_widget))
        text_widget.bind('<Control-V>', lambda e: self.paste_text(text_widget))
        text_widget.bind('<Control-c>', lambda e: self.copy_text(text_widget))
        text_widget.bind('<Control-C>', lambda e: self.copy_text(text_widget))
        text_widget.bind('<Control-x>', lambda e: self.cut_text(text_widget))
        text_widget.bind('<Control-X>', lambda e: self.cut_text(text_widget))
        text_widget.bind('<Control-a>', lambda e: self.select_all(text_widget))
        text_widget.bind('<Control-A>', lambda e: self.select_all(text_widget))

    def paste_text(self, text_widget):
        try:
            text_widget.event_generate("<<Paste>>")
        except:
            try:
                clipboard_text = self.window.clipboard_get()
                if clipboard_text:
                    text_widget.insert(tk.INSERT, clipboard_text)
            except:
                pass
        return "break"

    def copy_text(self, text_widget):
        try:
            text_widget.event_generate("<<Copy>>")
        except:
            pass
        return "break"

    def cut_text(self, text_widget):
        try:
            text_widget.event_generate("<<Cut>>")
        except:
            pass
        return "break"

    def select_all(self, text_widget):
        text_widget.tag_add(tk.SEL, "1.0", tk.END)
        text_widget.mark_set(tk.INSERT, "1.0")
        text_widget.see(tk.INSERT)
        return "break"
