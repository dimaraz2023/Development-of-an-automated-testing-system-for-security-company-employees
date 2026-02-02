"""
Главное окно руководителя
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from models import Database, User, Test, Question, TestAttempt
from datetime import datetime
import json
import os
from gui.styles import COLORS, FONTS, apply_modern_theme, create_modern_button, create_modern_label, create_modern_frame, create_modern_label_frame


class ManagerWindow:
    """Окно руководителя"""
    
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
        return "\n".join(lines)


    def update_treeview_rowheight(self, max_lines):
        style = ttk.Style()
        style.configure("Tests.Treeview", rowheight=max(20, max_lines * 20))


    def on_test_select(self, event):
        selection = self.tests_tree.selection()
        if not selection:
            return

        item = self.tests_tree.item(selection[0])
        description = item["values"][2] or ""

        self.test_description_text.config(state=tk.NORMAL)
        self.test_description_text.delete("1.0", tk.END)
        self.test_description_text.insert(tk.END, description)
        self.test_description_text.config(state=tk.DISABLED)

    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.root.title(f"Система тестирования - Руководитель ({user['full_name'] or user['username']})")
        
        # Применить современную тему
        apply_modern_theme(self.root)
        style = ttk.Style()
        style.configure("TNotebook.Tab",
                        padding=[20, 10],
                        font=("Segoe UI", 11, "bold"))
        style.map("TNotebook.Tab",
                padding=[("selected", [20, 10]),
                        ("active", [20, 10])])
        
        # Полноэкранный режим
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)  # Для Windows - максимизировать окно
        
        self.db = Database()
        self.user_model = User(self.db)
        self.test_model = Test(self.db)
        self.question_model = Question(self.db)
        self.attempt_model = TestAttempt(self.db)
        
        # Создание интерфейса
        self.create_menu()
        self.create_notebook()
        
        # Загрузить данные
        self.load_main_tab()
        self.load_tests()
        self.load_employees()
        self.load_statistics()

    def create_tooltip(self, widget, text):
        """Показывает подсказку при наведении мыши на виджет"""
        tooltip = tk.Toplevel(widget)
        tooltip.withdraw()
        tooltip.overrideredirect(True)
        label = tk.Label(tooltip, text=text, background="lightyellow", relief='solid', borderwidth=1, justify='left', wraplength=300)
        label.pack()

        def show(event):
            tooltip.deiconify()
            tooltip.geometry(f"+{event.x_root+10}+{event.y_root+10}")

        def hide(event):
            tooltip.withdraw()

        widget.bind("<Enter>", show)
        widget.bind("<Leave>", hide)    
    
    def create_menu(self):
        """Создать меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Импорт тестов", command=self.import_tests)
        file_menu.add_command(label="Экспорт тестов", command=self.export_tests)
        file_menu.add_command(label="Экспорт результатов", command=self.export_results)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.logout)
        
        # Меню Помощь
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)
    
    def create_notebook(self):
        """Создать вкладки"""
        self.notebook = ttk.Notebook(self.root, style='TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Вкладка Главное (первая)
        self.main_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.main_frame, text="Новости")
        self.create_main_tab()
        
        # Обработчик переключения вкладок для автообновления главной
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
        # Вкладка Тесты
        self.tests_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.tests_frame, text="Тесты")
        self.create_tests_tab()
        
        # Вкладка Сотрудники
        self.employees_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.employees_frame, text="Сотрудники")
        self.create_employees_tab()
        
        # Вкладка Статистика
        self.statistics_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.statistics_frame, text="Статистика")
        self.create_statistics_tab()
        
        # Вкладка Настройки
        self.settings_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.settings_frame, text="Настройки")
        self.create_settings_tab()

    from tkinter import ttk

    def create_main_tab(self):
        """Создать вкладку Новости/Внимание"""
        main_container = create_modern_frame(self.main_frame, bg=COLORS['bg_main'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Панель поиска
        search_frame = create_modern_frame(main_container, bg=COLORS['bg_light'])
        search_frame.pack(fill=tk.X, pady=(0, 10))

        create_modern_label(search_frame, "Поиск по ФИО, тестам и дате:", font_type='body', bg=COLORS['bg_light']).pack(side=tk.LEFT,
                                                                                                  padx=(0, 5))
        self.main_search_entry = tk.Entry(search_frame, width=40, font=FONTS['body'])
        self.main_search_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.main_search_entry.bind("<KeyRelease>", lambda e: self.filter_main_trees())

        clear_button = create_modern_button(search_frame, "Очистить", self.clear_main_search, style_type='secondary',
                                            width=10)
        clear_button.pack(side=tk.LEFT)

        # --- Новости ---
        news_frame = create_modern_label_frame(main_container, "📰 Новости")
        news_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("news", "date")
        self.news_tree = ttk.Treeview(news_frame, columns=columns, show="headings")
        self.news_tree.heading("news", text="Новость")
        self.news_tree.heading("date", text="Дата")
        self.news_tree.column("news", width=400, anchor=tk.W)
        self.news_tree.column("date", width=150, anchor=tk.CENTER)
        self.news_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        news_scrollbar = ttk.Scrollbar(news_frame, orient="vertical", command=self.news_tree.yview)
        self.news_tree.configure(yscrollcommand=news_scrollbar.set)
        news_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --- Внимание ---
        attention_frame = create_modern_label_frame(main_container, "⚠️ Внимание")
        attention_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.attention_tree = ttk.Treeview(attention_frame, columns=columns, show="headings")
        self.attention_tree.heading("news", text="Предупреждение")
        self.attention_tree.heading("date", text="Дата")
        self.attention_tree.column("news", width=400, anchor=tk.W)
        self.attention_tree.column("date", width=150, anchor=tk.CENTER)
        self.attention_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        attention_scrollbar = ttk.Scrollbar(attention_frame, orient="vertical", command=self.attention_tree.yview)
        self.attention_tree.configure(yscrollcommand=attention_scrollbar.set)
        attention_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопка Обновить
        refresh_button = create_modern_button(self.main_frame, "🔄 Обновить", self.load_main_tab,
                                              style_type='secondary')
        refresh_button.pack(pady=15)

        # Списки для фильтрации
        self.all_news_items = []
        self.all_attention_items = []

    # --- Метод для очистки ---
    def clear_main_search(self):
        """Очистить поле поиска и восстановить все строки"""
        self.main_search_entry.delete(0, tk.END)
        self.filter_main_trees()

    def load_main_tab(self):
        """Загрузить данные для главной вкладки"""
        attempts = self.attempt_model.get_recent_completed_attempts(limit=50)

        # Очистить таблицы и списки
        self.news_tree.delete(*self.news_tree.get_children())
        self.attention_tree.delete(*self.attention_tree.get_children())
        self.all_news_items.clear()
        self.all_attention_items.clear()

        for attempt in attempts:
            employee_name = attempt['employee_full_name'] or attempt['employee_username']
            test_title = attempt['test_title']

            test = self.test_model.get_test(attempt['test_id'])
            min_pass_score = test.get('min_pass_score', 50.0) if test else 50.0

            is_passed = False
            score_text = "N/A"
            if attempt['score'] is not None and attempt['max_score'] is not None and attempt['max_score'] > 0:
                percentage = (attempt['score'] / attempt['max_score']) * 100
                score_points = percentage / 10
                score_text = f"{score_points:.1f}"
                is_passed = percentage >= min_pass_score
            elif attempt['score'] is None:
                is_passed = True
                score_text = "Пройден"
            else:
                percentage = 0
                score_points = percentage / 10
                score_text = f"{score_points:.1f}"
                is_passed = percentage >= min_pass_score

            completed_date = ""
            if attempt['completed_at']:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(attempt['completed_at'])
                    completed_date = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    completed_date = attempt['completed_at'][:16] if len(attempt['completed_at']) > 16 else attempt[
                        'completed_at']

            message = f"{employee_name} {'не ' if not is_passed else ''}прошел тест \"{test_title}\" с оценкой {score_text}"

            if is_passed:
                self.news_tree.insert("", tk.END, values=(message, completed_date))
                self.all_news_items.append((message, completed_date))
            else:
                self.attention_tree.insert("", tk.END, values=(message, completed_date))
                self.all_attention_items.append((message, completed_date))

    def filter_main_trees(self):
        """Фильтровать обе таблицы по общему поиску"""
        query = self.main_search_entry.get().lower()

        # Новости
        self.news_tree.delete(*self.news_tree.get_children())
        for news, date in self.all_news_items:
            if query in news.lower() or query in date.lower():
                self.news_tree.insert("", tk.END, values=(news, date))

        # Предупреждения
        self.attention_tree.delete(*self.attention_tree.get_children())
        for attention, date in self.all_attention_items:
            if query in attention.lower() or query in date.lower():
                self.attention_tree.insert("", tk.END, values=(attention, date))

    def on_tab_changed(self, event):
        """Обработчик переключения вкладок"""
        selected_tab = self.notebook.index(self.notebook.select())
        # Если выбрана вкладка "Главное" (индекс 0), обновить данные
        if selected_tab == 0:
            self.load_main_tab()
    
    def create_tests_tab(self):
        """Создать вкладку тестов"""
        # Кнопки управления
        buttons_frame = create_modern_frame(self.tests_frame, bg=COLORS['bg_main'])
        buttons_frame.pack(fill=tk.X, padx=15, pady=15)
        
        create_modern_button(buttons_frame, "➕ Создать тест", self.create_test,
                            style_type='primary').pack(side=tk.LEFT, padx=10)
        create_modern_button(buttons_frame, "✏️ Редактировать", self.edit_test,
                            style_type='secondary').pack(side=tk.LEFT, padx=10)
        create_modern_button(buttons_frame, "🗑️ Удалить", self.delete_test,
                            style_type='danger').pack(side=tk.LEFT, padx=10)
        create_modern_button(buttons_frame, "📋 Назначить сотрудникам", self.assign_test,
                            style_type='success').pack(side=tk.LEFT, padx=10)
        
        # Таблица тестов
        table_frame = tk.Frame(self.tests_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tests_tree = ttk.Treeview(table_frame, columns=("id", "title", "description", "type", "created_at"),
                                       show="headings", yscrollcommand=scrollbar.set)


        scrollbar.config(command=self.tests_tree.yview)
        
        self.tests_tree.heading("id", text="ID")
        self.tests_tree.heading("title", text="Название")
        self.tests_tree.heading("description", text="Описание")
        self.tests_tree.heading("type", text="Тип")
        self.tests_tree.heading("created_at", text="Создан")
        
        # Скрыть столбец ID для всех пользователей
        self.tests_tree.column("id", width=0, stretch=False)
        self.tests_tree.column("title", width=200)
        self.tests_tree.column("description", width=400)
        self.tests_tree.column("type", width=100)
        self.tests_tree.column("created_at", width=100)
        
        self.tests_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        style = ttk.Style()
        style.configure("Tests.Treeview", rowheight=60)  # базовая высота
        self.tests_tree.configure(style="Tests.Treeview")

        #style = ttk.Style()
        #style.configure("Treeview", rowheight=60)


        # Двойной клик для редактирования
        #self.tests_tree.bind("<<TreeviewSelect>>", self.on_test_select)
        self.tests_tree.bind("<Double-1>", lambda e: self.edit_test())

        #details_frame = create_modern_label_frame(self.tests_frame, "📄 Полное описание")
        #details_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        #self.test_description_text = tk.Text(details_frame, height=4, wrap=tk.WORD,
                                              #font=FONTS['body'], state=tk.DISABLED,
                                              #bg=COLORS['bg_light'], relief='flat')
        #self.test_description_text.pack(fill=tk.X, padx=10, pady=10)
    
    def create_employees_tab(self):
        """Создать вкладку сотрудников"""
        # Кнопки управления
        buttons_frame = create_modern_frame(self.employees_frame, bg=COLORS['bg_main'])
        buttons_frame.pack(fill=tk.X, padx=15, pady=15)
        
        create_modern_button(buttons_frame, "➕ Добавить сотрудника", self.add_employee,
                            style_type='primary').pack(side=tk.LEFT, padx=10)
        create_modern_button(buttons_frame, "✏️ Редактировать", self.edit_employee,
                            style_type='secondary').pack(side=tk.LEFT, padx=10)
        create_modern_button(buttons_frame, "🗑️ Удалить", self.delete_employee,
                            style_type='danger').pack(side=tk.LEFT, padx=10)
        create_modern_button(buttons_frame, "🔄 Обновить", self.load_employees,
                            style_type='secondary').pack(side=tk.LEFT, padx=10)
        
        # Поиск и фильтрация
        search_frame = create_modern_frame(self.employees_frame, bg=COLORS['bg_light'])
        search_frame.pack(fill=tk.X, padx=20, pady=(0, 10))

        create_modern_label(search_frame, "Поиск по ФИО, логину, должности:",
                            font_type='body', bg=COLORS['bg_light']).pack(side=tk.LEFT, padx=(0, 5))

        self.employee_search_entry = tk.Entry(search_frame, width=40, font=FONTS['body'])
        self.employee_search_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.employee_search_entry.bind('<KeyRelease>', lambda e: self.filter_employees())

        clear_button = create_modern_button(search_frame, "Очистить", self.clear_employee_search,
                                            style_type='secondary', width=10)
        clear_button.pack(side=tk.LEFT)
        
        # Таблица сотрудников
        table_frame = tk.Frame(self.employees_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.employees_tree = ttk.Treeview(table_frame, columns=("id", "username", "full_name", "position", "hire_date", "birth_date", "avg_score"),
                                           show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.employees_tree.yview)
        
        self.employees_tree.heading("id", text="ID", command=lambda: self.sort_employees("id"))
        self.employees_tree.heading("username", text="Логин", command=lambda: self.sort_employees("username"))
        self.employees_tree.heading("full_name", text="ФИО", command=lambda: self.sort_employees("full_name"))
        self.employees_tree.heading("avg_score", text="Средняя оценка", command=lambda: self.sort_employees("avg_score"))
        self.employees_tree.heading("position", text="Должность", command=lambda: self.sort_employees("position"))
        self.employees_tree.heading("hire_date", text="Дата принятия", command=lambda: self.sort_employees("hire_date"))
        self.employees_tree.heading("birth_date", text="Дата рождения", command=lambda: self.sort_employees("birth_date"))
        
        
        # Скрыть столбец ID для всех пользователей
        self.employees_tree.column("id", width=0, stretch=False)
        self.employees_tree.column("username", width=120)
        self.employees_tree.column("full_name", width=200)
        self.employees_tree.column("position", width=150)
        self.employees_tree.column("hire_date", width=120)
        self.employees_tree.column("birth_date", width=120)
        self.employees_tree.column("avg_score", width=130)
        
        self.employees_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Переменные для сортировки
        self.employee_sort_column = None
        self.employee_sort_reverse = False
        self.all_employees = []  # Хранить все данные сотрудников
    
    def create_statistics_tab(self):
        """Создать вкладку статистики"""
        # Таблица результатов
        table_frame = tk.Frame(self.statistics_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.statistics_tree = ttk.Treeview(table_frame, 
                                           columns=("id", "test", "employee", "started", "completed", "score", "confidence"),
                                           show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.statistics_tree.yview)
        
        self.statistics_tree.heading("id", text="ID")
        self.statistics_tree.heading("test", text="Тест")
        self.statistics_tree.heading("employee", text="Сотрудник")
        self.statistics_tree.heading("started", text="Начало")
        self.statistics_tree.heading("completed", text="Завершение")
        self.statistics_tree.heading("score", text="Оценка")
        self.statistics_tree.heading("confidence", text="Уверенность")
        
        # Скрыть столбец ID для всех пользователей
        self.statistics_tree.column("id", width=0, stretch=False)
        self.statistics_tree.column("test", width=200)
        self.statistics_tree.column("employee", width=150)
        self.statistics_tree.column("started", width=150)
        self.statistics_tree.column("completed", width=150)
        self.statistics_tree.column("score", width=100)
        self.statistics_tree.column("confidence", width=120)
        
        self.statistics_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Двойной клик для просмотра деталей
        self.statistics_tree.bind("<Double-1>", lambda e: self.view_attempt_details())
    
    def create_settings_tab(self):
        """Создать вкладку настроек"""
        from gui.styles import create_modern_entry
        
        # Основной контейнер с прокруткой
        main_container = create_modern_frame(self.settings_frame, bg=COLORS['bg_main'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Canvas для прокрутки
        canvas = tk.Canvas(main_container, bg=COLORS['bg_main'], highlightthickness=0)
        scrollbar = tk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = create_modern_frame(canvas, bg=COLORS['bg_main'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Заголовок
        title_frame = create_modern_frame(scrollable_frame, bg=COLORS['bg_main'])
        title_frame.pack(fill=tk.X, pady=(0, 30))
        create_modern_label(title_frame, "⚙️ Настройки системы", 
                           font_type='title', fg=COLORS['primary']).pack()
        
        # Контейнер с двумя колонками
        content_frame = create_modern_frame(scrollable_frame, bg=COLORS['bg_main'])
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Левая колонка
        left_column = create_modern_frame(content_frame, bg=COLORS['bg_main'])
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Правая колонка
        right_column = create_modern_frame(content_frame, bg=COLORS['bg_main'])
        right_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Информация о пользователе (левая колонка)
        info_frame = create_modern_label_frame(left_column, "👤 Информация о пользователе")
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        info_inner = create_modern_frame(info_frame, bg=COLORS['bg_light'])
        info_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        if self.user['full_name']:
            name_label = create_modern_label(info_inner, f"ФИО: {self.user['full_name']}", 
                              font_type='subheading', bg=COLORS['bg_light'])
            name_label.pack(anchor=tk.W, pady=8)
        
        username_info = create_modern_label(info_inner, f"Логин: {self.user['username']}", 
                          font_type='body', bg=COLORS['bg_light'], fg=COLORS['text_secondary'])
        username_info.pack(anchor=tk.W, pady=8)
        
        # Изменение логина (левая колонка)
        username_frame = create_modern_label_frame(left_column, "🔑 Изменение логина")
        username_frame.pack(fill=tk.X, pady=(0, 15))
        
        username_inner = create_modern_frame(username_frame, bg=COLORS['bg_light'])
        username_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        create_modern_label(username_inner, "Текущий логин:", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, pady=(0, 5))
        self.current_username_label = create_modern_label(username_inner, self.user['username'], 
                          font_type='subheading', bg=COLORS['bg_light'], fg=COLORS['primary'])
        self.current_username_label.pack(anchor=tk.W, pady=(0, 15))
        
        create_modern_label(username_inner, "Новый логин:", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, pady=(0, 5))
        self.new_username_entry = create_modern_entry(username_inner, width=35)
        self.new_username_entry.pack(fill=tk.X, pady=(0, 15), ipady=10)
        
        create_modern_button(username_inner, "✅ Изменить логин", self.change_username,
                           style_type='success').pack(fill=tk.X, pady=5)

        # Кнопка выхода (под изменением логина)
        exit_frame = create_modern_frame(left_column, bg=COLORS['bg_main'])
        exit_frame.pack(fill=tk.X, pady=(10, 20))

        create_modern_button(exit_frame, "🚪 Выйти из системы", self.logout,
                             style_type='danger', width=25).pack(fill=tk.X)

        # Изменение пароля (правая колонка)
        password_frame = create_modern_label_frame(right_column, "🔒 Изменение пароля")
        password_frame.pack(fill=tk.X, pady=(0, 15))
        
        password_inner = create_modern_frame(password_frame, bg=COLORS['bg_light'])
        password_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        create_modern_label(password_inner, "Новый пароль:", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, pady=(0, 5))
        self.new_password_entry = tk.Entry(password_inner, width=35, font=FONTS['body'], 
                                           show="*", relief='solid', borderwidth=1,
                                           bg=COLORS['bg_light'], fg=COLORS['text_primary'],
                                           insertbackground=COLORS['text_primary'])
        self.new_password_entry.pack(fill=tk.X, pady=(0, 15), ipady=10)
        
        create_modern_label(password_inner, "Подтверждение пароля:", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, pady=(0, 5))
        self.confirm_password_entry = tk.Entry(password_inner, width=35, font=FONTS['body'], 
                                               show="*", relief='solid', borderwidth=1,
                                               bg=COLORS['bg_light'], fg=COLORS['text_primary'],
                                               insertbackground=COLORS['text_primary'])
        self.confirm_password_entry.pack(fill=tk.X, pady=(0, 15), ipady=10)
        
        create_modern_button(password_inner, "✅ Изменить пароль", self.change_password,
                           style_type='success').pack(fill=tk.X, pady=5)
        
        # Импорт/Экспорт данных (правая колонка)
        import_export_frame = create_modern_label_frame(right_column, "📥 Импорт / Экспорт данных")
        import_export_frame.pack(fill=tk.X, pady=(0, 15))
        
        import_export_inner = create_modern_frame(import_export_frame, bg=COLORS['bg_light'])
        import_export_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        create_modern_label(import_export_inner, "Управление тестами:",
                            font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, pady=(0, 10))

        buttons_row1 = create_modern_frame(import_export_inner, bg=COLORS['bg_light'])
        buttons_row1.pack(fill=tk.X, pady=5)

        create_modern_button(buttons_row1, "📥 Импорт тестов", self.import_tests,
                             style_type='info').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        create_modern_button(buttons_row1, "📤 Экспорт тестов", self.export_tests,
                             style_type='info').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        create_modern_label(import_export_inner, "Управление сотрудниками:",
                            font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, pady=(15, 10))

        buttons_row_emp = create_modern_frame(import_export_inner, bg=COLORS['bg_light'])
        buttons_row_emp.pack(fill=tk.X, pady=5)

        create_modern_button(buttons_row_emp, "📥 Импорт сотрудников", self.import_employees,
                             style_type='info').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        create_modern_button(buttons_row_emp, "📤 Экспорт сотрудников", self.export_employees,
                             style_type='info').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        create_modern_label(import_export_inner, "Управление результатами:", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, pady=(15, 10))
        
        buttons_row2 = create_modern_frame(import_export_inner, bg=COLORS['bg_light'])
        buttons_row2.pack(fill=tk.X, pady=5)
        
        create_modern_button(buttons_row2, "📤 Экспорт результатов", self.export_results,
                           style_type='info').pack(fill=tk.X)
        

        
        # Упаковка canvas и scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Привязка прокрутки колесом мыши
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
    
    def load_tests(self):
        for item in self.tests_tree.get_children():
            self.tests_tree.delete(item)

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, title, description, is_behavioral, created_at
            FROM tests
            ORDER BY id DESC
        """)
        rows = cursor.fetchall()
        conn.close()

        max_lines = 1

        for test_id, title, description, is_behavioral, created_at in rows:
            description = description or ""
            wrapped = self.wrap_text(description, 70)
            lines = wrapped.count("\n") + 1
            max_lines = max(max_lines, lines)

            self.tests_tree.insert("", tk.END, iid=str(test_id), values=(
                test_id,
                title,
                wrapped,
                "Поведенческий" if is_behavioral else "Обычный",
                created_at[:10] if created_at else ""
            ))

        self.update_treeview_rowheight(max_lines)


    
    def load_employees(self):
        """Загрузить список сотрудников"""
        # Загрузить всех сотрудников
        self.all_employees = self.user_model.get_all_employees()
        self.filter_employees()
    
    def filter_employees(self):
        """Фильтровать сотрудников по поисковому запросу"""
        search_text = self.employee_search_entry.get().strip().lower()
        
        # Очистить таблицу
        for item in self.employees_tree.get_children():
            self.employees_tree.delete(item)
        
        # Фильтровать сотрудников
        filtered_employees = self.all_employees
        if search_text:
            filtered_employees = []
            for emp in self.all_employees:
                # Поиск по логину, ФИО, должности
                username = (emp.get('username') or "").lower()
                full_name = (emp.get('full_name') or "").lower()
                position = (emp.get('position') or "").lower()
                
                if (search_text in username or 
                    search_text in full_name or 
                    search_text in position):
                    filtered_employees.append(emp)
        
        # Применить сортировку
        if self.employee_sort_column:
            filtered_employees = self.sort_employee_list(filtered_employees, self.employee_sort_column, self.employee_sort_reverse)
        
        # Отобразить отфильтрованных сотрудников
        for emp in filtered_employees:
            # Вычислить среднюю оценку
            avg_score = self.user_model.get_employee_average_score(emp['id'])
            avg_score_text = f"{avg_score:.1f}%" if avg_score is not None else "Нет данных"
            
            self.employees_tree.insert("", tk.END, values=(
                emp['id'],
                emp['username'],
                emp.get('full_name') or "",
                emp.get('position') or "",
                emp.get('hire_date') or "",
                emp.get('birth_date') or "",
                avg_score_text
            ))
    
    def clear_employee_search(self):
        """Очистить поисковый запрос"""
        self.employee_search_entry.delete(0, tk.END)
        self.filter_employees()

    def edit_employee(self):
        """Редактировать выбранного сотрудника"""
        selection = self.employees_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите сотрудника для редактирования")
            return

        item = self.employees_tree.item(selection[0])
        employee_id = item['values'][0]

        from gui.employee_editor import EmployeeEditorWindow
        editor = EmployeeEditorWindow(self.root, self.db, employee_id)
        self.root.wait_window(editor.window)
        self.load_employees()

    
    def sort_employees(self, column):
        """Сортировать сотрудников по колонке"""
        # Если кликнули по той же колонке, изменить направление сортировки
        if self.employee_sort_column == column:
            self.employee_sort_reverse = not self.employee_sort_reverse
        else:
            self.employee_sort_column = column
            self.employee_sort_reverse = False
        
        # Обновить отображение
        self.filter_employees()
        
        # Обновить заголовки для показа направления сортировки
        for col in ["id", "username", "full_name", "position", "hire_date", "birth_date", "avg_score"]:
            text = self.employees_tree.heading(col)['text']
            if col == column:
                arrow = " ▼" if self.employee_sort_reverse else " ▲"
                # Убрать предыдущие стрелки
                text = text.replace(" ▲", "").replace(" ▼", "")
                self.employees_tree.heading(col, text=text + arrow)
            else:
                # Убрать стрелки с других колонок
                text = text.replace(" ▲", "").replace(" ▼", "")
                self.employees_tree.heading(col, text=text)
    
    def sort_employee_list(self, employees, column, reverse=False):
        """Сортировать список сотрудников"""
        def get_sort_key(emp):
            if column == "id":
                return emp.get('id', 0)
            elif column == "username":
                return (emp.get('username') or "").lower()
            elif column == "full_name":
                return (emp.get('full_name') or "").lower()
            elif column == "position":
                return (emp.get('position') or "").lower()
            elif column == "hire_date":
                return emp.get('hire_date') or ""
            elif column == "birth_date":
                return emp.get('birth_date') or ""
            elif column == "avg_score":
                # Для сортировки по средней оценке нужно вычислить её
                avg_score = self.user_model.get_employee_average_score(emp.get('id', 0))
                return avg_score if avg_score is not None else -1  # Нет данных в конце
            return ""
        
        try:
            sorted_employees = sorted(employees, key=get_sort_key, reverse=reverse)
        except:
            sorted_employees = employees
        
        return sorted_employees
    
    def load_statistics(self):
        """Загрузить статистику"""
        # Очистить таблицу
        for item in self.statistics_tree.get_children():
            self.statistics_tree.delete(item)
        
        # Загрузить прохождения
        attempts = self.attempt_model.get_all_attempts()
        for attempt in attempts:
            score_text = ""
            if attempt['score'] is not None and attempt['max_score'] is not None:
                score_text = f"{attempt['score']:.1f} / {attempt['max_score']:.1f}"
            
            started = attempt['started_at'][:19] if attempt['started_at'] else ""
            completed = attempt['completed_at'][:19] if attempt['completed_at'] else ""
            
            employee_name = attempt['employee_full_name'] or attempt['employee_username']

            # Получить метрики уверенности
            test_info = self.test_model.get_test(attempt['test_id'])
            enable_confidence = test_info.get('enable_confidence', False) if test_info else False

            confidence_text = "N/A"
            if enable_confidence:
                confidence_metrics = self.attempt_model.get_confidence_metrics(attempt['id'])
                final_score = confidence_metrics.get('FinalScore')

                if final_score is not None:
                    confidence_text = f"{final_score:.1f} / 10"

            self.statistics_tree.insert("", tk.END, values=(
                attempt['id'],
                attempt['test_title'],
                employee_name,
                started,
                completed,
                score_text,
                confidence_text
            ))

    def create_test(self):
        """Создать новый тест"""
        from gui.test_editor import TestEditorWindow
        editor = TestEditorWindow(self.root, self.db, None, self.user['id'])
        self.root.wait_window(editor.window)
        self.load_tests()
    
    def edit_test(self):
        """Редактировать тест"""
        selection = self.tests_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите тест для редактирования")
            return
        
        item = self.tests_tree.item(selection[0])
        test_id = item['values'][0]
        
        from gui.test_editor import TestEditorWindow
        editor = TestEditorWindow(self.root, self.db, test_id, self.user['id'])
        self.root.wait_window(editor.window)
        self.load_tests()
    
    def delete_test(self):
        """Удалить тест"""
        selection = self.tests_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите тест для удаления")
            return
        
        if not messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот тест?"):
            return
        
        item = self.tests_tree.item(selection[0])
        test_id = item['values'][0]
        
        if self.test_model.delete_test(test_id):
            messagebox.showinfo("Успех", "Тест удален")
            self.load_tests()
        else:
            messagebox.showerror("Ошибка", "Не удалось удалить тест")
    
    def assign_test(self):
        """Назначить тест сотрудникам"""
        selection = self.tests_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите тест для назначения")
            return
        
        item = self.tests_tree.item(selection[0])
        test_id = item['values'][0]
        
        from gui.assign_test_window import AssignTestWindow
        assign_window = AssignTestWindow(self.root, self.db, test_id)
        self.root.wait_window(assign_window.window)
    
    def add_employee(self):
        """Добавить сотрудника"""
        from gui.employee_editor import EmployeeEditorWindow
        editor = EmployeeEditorWindow(self.root, self.db, None)
        self.root.wait_window(editor.window)
        self.load_employees()
    
    def delete_employee(self):
        """Удалить сотрудника"""
        selection = self.employees_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите сотрудника для удаления")
            return
        
        if not messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этого сотрудника?"):
            return
        
        item = self.employees_tree.item(selection[0])
        employee_id = item['values'][0]
        
        if self.user_model.delete_user(employee_id):
            messagebox.showinfo("Успех", "Сотрудник удален")
            self.load_employees()
        else:
            messagebox.showerror("Ошибка", "Не удалось удалить сотрудника")
    
    def view_attempt_details(self):
        """Просмотр деталей прохождения"""
        selection = self.statistics_tree.selection()
        if not selection:
            return
        
        item = self.statistics_tree.item(selection[0])
        attempt_id = item['values'][0]
        
        from gui.attempt_details_window import AttemptDetailsWindow
        details_window = AttemptDetailsWindow(self.root, self.db, attempt_id)
        self.root.wait_window(details_window.window)
    
    def import_tests(self):
        """Импорт тестов"""
        from gui.export_window import ImportWindow
        import_window = ImportWindow(self.root, self.db, self.user['id'])
        self.root.wait_window(import_window.window)
        # Обновить список тестов после импорта
        self.load_tests()
    
    def export_tests(self):
        """Экспорт тестов"""
        from gui.export_window import ExportWindow
        export_window = ExportWindow(self.root, self.db, "tests")
        self.root.wait_window(export_window.window)
    
    def export_results(self):
        """Экспорт результатов"""
        from gui.export_window import ExportWindow
        export_window = ExportWindow(self.root, self.db, "results")
        self.root.wait_window(export_window.window)
    
    def show_about(self):
        """Показать информацию о программе"""
        messagebox.showinfo("О программе", 
                          "Система тестирования сотрудников\n\n"
                          "Версия 1.0\n\n"
                          "Программное обеспечение для автоматизации\n"
                          "процесса тестирования сотрудников.")
    
    def change_username(self):
        """Изменить логин"""
        new_username = self.new_username_entry.get().strip()
        
        if not new_username:
            messagebox.showerror("Ошибка", "Введите новый логин")
            return
        
        if len(new_username) < 3:
            messagebox.showerror("Ошибка", "Логин должен содержать минимум 3 символа")
            return
        
        if self.user_model.change_username(self.user['id'], new_username):
            messagebox.showinfo("Успех", "Логин изменен")
            # Обновить информацию о пользователе
            self.user['username'] = new_username
            self.root.title(f"Система тестирования - Руководитель ({self.user['full_name'] or self.user['username']})")
            # Обновить отображение текущего логина
            if hasattr(self, 'current_username_label'):
                self.current_username_label.config(text=new_username)
            self.new_username_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка", "Не удалось изменить логин. Возможно, такой логин уже существует.")
    
    def change_password(self):
        """Изменить пароль"""
        new_password = self.new_password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        if not new_password:
            messagebox.showerror("Ошибка", "Введите новый пароль")
            return
        
        if new_password != confirm_password:
            messagebox.showerror("Ошибка", "Пароли не совпадают")
            return
        
        if len(new_password) < 4:
            messagebox.showerror("Ошибка", "Пароль должен содержать минимум 4 символа")
            return
        
        if self.user_model.change_password(self.user['id'], new_password):
            messagebox.showinfo("Успех", "Пароль изменен")
            self.new_password_entry.delete(0, tk.END)
            self.confirm_password_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка", "Не удалось изменить пароль")
    
    def logout(self):
        """Выход из системы"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите выйти?"):
            self.root.destroy()
            from gui.login_window import LoginWindow
            root = tk.Tk()
            LoginWindow(root)
            root.mainloop()

    def import_employees(self):
        from gui.employee_transfer_window import EmployeeTransferWindow
        win = EmployeeTransferWindow(self.root, self.db, "import")
        self.root.wait_window(win.window)
        self.load_employees()

    def export_employees(self):
        from gui.employee_transfer_window import EmployeeTransferWindow
        win = EmployeeTransferWindow(self.root, self.db, "export")
        self.root.wait_window(win.window)


