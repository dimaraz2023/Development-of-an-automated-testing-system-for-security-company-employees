"""
Окно редактирования вопроса
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from models import Database, Question
import os
import shutil


class QuestionEditorWindow:
    """Окно редактирования вопроса"""

    def __init__(self, parent, db, test_id, question_id):
        self.db = db
        self.test_id = test_id
        self.question_id = question_id
        self.question_model = Question(db)

        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование вопроса" if question_id else "Создание вопроса")
        self.window.state('zoomed')
        self.window.transient(parent)
        self.window.grab_set()

        self.media_dir = "media"
        if not os.path.exists(self.media_dir):
            os.makedirs(self.media_dir)

        self.create_widgets()
        self.load_question_data()

    def create_widgets(self):
        """Создать элементы интерфейса"""
        # Тип вопроса
        type_frame = tk.LabelFrame(self.window, text="Тип вопроса", font=("Arial", 10, "bold"))
        type_frame.pack(fill=tk.X, padx=10, pady=10)

        self.question_type_var = tk.StringVar(value="single")

        tk.Radiobutton(type_frame, text="Один правильный ответ", variable=self.question_type_var,
                       value="single", font=("Arial", 10), command=self.on_type_change).pack(anchor=tk.W, padx=10, pady=5)
        tk.Radiobutton(type_frame, text="Несколько правильных ответов", variable=self.question_type_var,
                       value="multiple", font=("Arial", 10), command=self.on_type_change).pack(anchor=tk.W, padx=10, pady=5)
        tk.Radiobutton(type_frame, text="Видеовопрос", variable=self.question_type_var,
                       value="video", font=("Arial", 10), command=self.on_type_change).pack(anchor=tk.W, padx=10, pady=5)
        tk.Radiobutton(type_frame, text="Вопрос без правильного ответа", variable=self.question_type_var,
                       value="open", font=("Arial", 10), command=self.on_type_change).pack(anchor=tk.W, padx=10, pady=5)

        # Текст вопроса
        text_frame = tk.LabelFrame(self.window, text="Текст вопроса", font=("Arial", 10, "bold"))
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.question_text = tk.Text(text_frame, width=60, height=5, font=("Arial", 10))
        self.question_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.setup_text_bindings(self.question_text)

        # Медиафайлы
        media_frame = tk.LabelFrame(self.window, text="Медиафайлы", font=("Arial", 10, "bold"))
        media_frame.pack(fill=tk.X, padx=10, pady=10)

        image_frame = tk.Frame(media_frame)
        image_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(image_frame, text="Изображение:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.image_path_label = tk.Label(image_frame, text="Не выбрано", font=("Arial", 9), fg="gray")
        self.image_path_label.pack(side=tk.LEFT, padx=5)
        tk.Button(image_frame, text="Выбрать", command=self.select_image, font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        self.image_path = None

        video_frame = tk.Frame(media_frame)
        video_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(video_frame, text="Видео:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.video_path_label = tk.Label(video_frame, text="Не выбрано", font=("Arial", 9), fg="gray")
        self.video_path_label.pack(side=tk.LEFT, padx=5)
        tk.Button(video_frame, text="Выбрать", command=self.select_video, font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        self.video_path = None

        # Варианты ответов
        self.options_frame = tk.LabelFrame(self.window, text="Варианты ответов", font=("Arial", 10, "bold"))
        self.options_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        table_frame = tk.Frame(self.options_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.options_tree = ttk.Treeview(table_frame, columns=("id", "text", "correct"),
                                         show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.options_tree.yview)

        self.options_tree.heading("id", text="ID")
        self.options_tree.heading("text", text="Текст варианта")
        self.options_tree.heading("correct", text="Правильный")

        self.options_tree.column("id", width=50)
        self.options_tree.column("text", width=400)
        self.options_tree.column("correct", width=100)

        self.options_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        option_buttons = tk.Frame(self.options_frame)
        option_buttons.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(option_buttons, text="Добавить вариант", command=self.add_option, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(option_buttons, text="Редактировать", command=self.edit_option, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Button(option_buttons, text="Удалить", command=self.delete_option, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        save_frame = tk.Frame(self.window)
        save_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(save_frame, text="Сохранить", command=self.save_question, font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(save_frame, text="Закрыть", command=self.window.destroy, font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)

        self.options_tree.bind("<Double-1>", lambda e: self.edit_option())

    def on_type_change(self):
        """Обработка изменения типа вопроса"""
        qtype = self.question_type_var.get()
        if qtype in ['single', 'multiple']:
            self.options_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        else:
            self.options_frame.pack_forget()

    def select_image(self):
        filename = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[("Изображения", "*.jpg *.jpeg *.png *.gif *.bmp"), ("Все файлы", "*.*")]
        )
        if filename:
            dest_filename = f"image_{self.question_id or 'new'}_{os.path.basename(filename)}"
            dest_path = os.path.join(self.media_dir, dest_filename)
            shutil.copy2(filename, dest_path)
            self.image_path = dest_path
            self.image_path_label.config(text=os.path.basename(dest_path), fg="black")

    def select_video(self):
        filename = filedialog.askopenfilename(
            title="Выберите видео",
            filetypes=[("Видео", "*.mp4 *.avi *.mov *.mkv"), ("Все файлы", "*.*")]
        )
        if filename:
            dest_filename = f"video_{self.question_id or 'new'}_{os.path.basename(filename)}"
            dest_path = os.path.join(self.media_dir, dest_filename)
            shutil.copy2(filename, dest_path)
            self.video_path = dest_path
            self.video_path_label.config(text=os.path.basename(dest_path), fg="black")

    def load_question_data(self):
        if self.question_id:
            questions = self.question_model.get_questions(self.test_id)
            question = next((q for q in questions if q['id'] == self.question_id), None)
            if question:
                self.question_text.insert("1.0", question['question_text'])
                self.question_type_var.set(question['question_type'])
                self.on_type_change()

                if question['image_path']:
                    self.image_path = question['image_path']
                    self.image_path_label.config(text=os.path.basename(question['image_path']), fg="black")

                if question['video_path']:
                    self.video_path = question['video_path']
                    self.video_path_label.config(text=os.path.basename(question['video_path']), fg="black")

                self.load_options()

    def load_options(self):
        if not self.question_id:
            return
        for item in self.options_tree.get_children():
            self.options_tree.delete(item)
        options = self.question_model.get_answer_options(self.question_id)
        for option in options:
            self.options_tree.insert("", tk.END, values=(
                option['id'],
                option['option_text'],
                "Да" if option['is_correct'] else "Нет"
            ))

    def add_option(self):
        """Добавляем вариант. Сохраняем вопрос, если ещё не создан."""
        if not self.question_id:
            question_text = self.question_text.get("1.0", tk.END).strip()
            if not question_text:
                messagebox.showerror("Ошибка", "Введите текст вопроса")
                return
            question_type = self.question_type_var.get()
            self.question_id = self.question_model.create_question(
                self.test_id, question_text, question_type, self.image_path, self.video_path
            )
            if not self.question_id:
                messagebox.showerror("Ошибка", "Не удалось создать вопрос")
                return

        #text = simpledialog.askstring("Добавить вариант", "Введите текст варианта ответа:")
        #if text:
            #is_correct = messagebox.askyesno("Правильный ответ", "Это правильный ответ?")
            #option_id = self.question_model.add_answer_option(self.question_id, text, is_correct)
            #if option_id:
                #self.load_options()
        # Создаем своё окно вместо simpledialog
        top = tk.Toplevel(self.window)
        top.title("Добавить вариант")
        top.transient(self.window)
        top.grab_set()

        # Размер окна
        width, height = 600, 300
        top.geometry(f"{width}x{height}")

        # Центрирование окна
        top.update_idletasks()
        x = (top.winfo_screenwidth() // 2) - (width // 2)
        y = (top.winfo_screenheight() // 2) - (height // 2)
        top.geometry(f"+{x}+{y}")

        # Текстовое поле с прокруткой
        text_frame = tk.Frame(top)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Arial", 10), height=8)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)

        self.setup_text_bindings(text_widget)



        # Кнопки ОК и Отмена
        button_frame = tk.Frame(top)
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        def on_ok():
            text = text_widget.get("1.0", tk.END).strip()
            if not text:
                messagebox.showerror("Ошибка", "Введите текст варианта")
                return
            is_correct = messagebox.askyesno("Правильный ответ", "Это правильный ответ?")
            option_id = self.question_model.add_answer_option(self.question_id, text, is_correct)
            if option_id:
                self.load_options()
            top.destroy()

        tk.Button(button_frame, text="ОК", command=on_ok, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Отмена", command=top.destroy, width=15).pack(side=tk.LEFT, padx=5)

    def edit_option(self):
        selection = self.options_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите вариант для редактирования")
            return
        item = self.options_tree.item(selection[0])
        option_id = item['values'][0]
        current_text = item['values'][1]
        is_correct = item['values'][2] == "Да"

        text = simpledialog.askstring("Редактировать вариант", "Введите текст варианта ответа:",
                                      initialvalue=current_text)
        if text:
            is_correct_new = messagebox.askyesno("Правильный ответ", "Это правильный ответ?",
                                                 default=is_correct)
            if self.question_model.update_answer_option(option_id, text, is_correct_new):
                self.load_options()

    def delete_option(self):
        selection = self.options_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите вариант для удаления")
            return
        if not messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот вариант?"):
            return
        item = self.options_tree.item(selection[0])
        option_id = item['values'][0]
        if self.question_model.delete_answer_option(option_id):
            self.load_options()

    def save_question(self):
        question_text = self.question_text.get("1.0", tk.END).strip()
        if not question_text:
            messagebox.showerror("Ошибка", "Введите текст вопроса")
            return
        question_type = self.question_type_var.get()

        if self.question_id:
            if self.question_model.update_question(self.question_id, question_text, question_type,
                                                   self.image_path, self.video_path):
                messagebox.showinfo("Успех", "Вопрос обновлен")
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить вопрос")
        else:
            question_id = self.question_model.create_question(
                self.test_id, question_text, question_type, self.image_path, self.video_path
            )
            if question_id:
                self.question_id = question_id
                self.window.title("Редактирование вопроса")
                messagebox.showinfo("Успех", "Вопрос создан")
                self.load_options()
            else:
                messagebox.showerror("Ошибка", "Не удалось создать вопрос")

    # Горячие клавиши Ctrl+C/X/V/A
    def setup_text_bindings(self, widget):
        # Ctrl+C - копировать
        widget.bind("<Control-c>", lambda e: self.copy_text(widget))
        widget.bind("<Control-C>", lambda e: self.copy_text(widget))

        # Ctrl+X - вырезать
        widget.bind("<Control-x>", lambda e: self.cut_text(widget))
        widget.bind("<Control-X>", lambda e: self.cut_text(widget))
    
        # Ctrl+V - вставить
        widget.bind("<Control-v>", lambda e: self.paste_text(widget))
        widget.bind("<Control-V>", lambda e: self.paste_text(widget))
    
        # Ctrl+A - выделить всё
        widget.bind("<Control-a>", lambda e: self.select_all(widget))
        widget.bind("<Control-A>", lambda e: self.select_all(widget))

    def paste_text(self, widget):
        try:
            widget.event_generate("<<Paste>>")
        except:
            pass
        return "break"

    def copy_text(self, widget):
        try:
            widget.event_generate("<<Copy>>")
        except:
            pass
        return "break"

    def cut_text(self, widget):
        try:
            widget.event_generate("<<Cut>>")
        except:
            pass
        return "break"

    def select_all(self, widget):
        widget.tag_add(tk.SEL, "1.0", tk.END)
        widget.mark_set(tk.INSERT, "1.0")
        widget.see(tk.INSERT)
        return "break"
