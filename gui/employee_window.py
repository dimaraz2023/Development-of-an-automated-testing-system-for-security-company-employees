"""
Главное окно сотрудника
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models import Database, Test, TestAttempt, User
from datetime import datetime
from gui.styles import COLORS, FONTS, apply_modern_theme, create_modern_button, create_modern_label, create_modern_frame, create_modern_label_frame


class EmployeeWindow:
    """Окно сотрудника"""
    
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.root.title(f"Система тестирования - Сотрудник ({user['full_name'] or user['username']})")
        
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
        self.root.state('zoomed')  # Для Windows - максимизировать окно
        
        self.db = Database()
        self.test_model = Test(self.db)
        self.attempt_model = TestAttempt(self.db)
        self.user_model = User(self.db)
        
        # Создание интерфейса
        self.create_menu()
        self.create_notebook()
        
        # Загрузить данные
        self.load_main_tab()
        self.load_my_tests()
        self.load_my_statistics()
    
    def create_menu(self):
        """Создать меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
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
        
        # Вкладка Мои тесты
        self.tests_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.tests_frame, text="Мои тесты")
        self.create_tests_tab()
        
        # Вкладка Моя статистика
        self.statistics_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.statistics_frame, text="Моя статистика")
        self.create_statistics_tab()
        
        # Вкладка Настройки
        self.settings_frame = create_modern_frame(self.notebook, bg=COLORS['bg_main'])
        self.notebook.add(self.settings_frame, text="Настройки")
        self.create_settings_tab()
    
    def create_main_tab(self):
        """Создать вкладку главная"""
        # Контейнер с двумя колонками
        main_container = create_modern_frame(self.main_frame, bg=COLORS['bg_main'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Колонка 1: Новости
        news_frame = create_modern_label_frame(main_container, "📰 Новости")
        news_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Прокрутка для новостей
        news_scrollbar = tk.Scrollbar(news_frame)
        news_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.news_text = tk.Text(news_frame, wrap=tk.WORD, font=FONTS['body'],
                                yscrollcommand=news_scrollbar.set, state=tk.DISABLED,
                                bg=COLORS['bg_light'], fg=COLORS['text_primary'],
                                padx=15, pady=15, relief='flat', borderwidth=0)
        news_scrollbar.config(command=self.news_text.yview)
        self.news_text.pack(fill=tk.BOTH, expand=True)
        
        # Колонка 2: Внимание
        attention_frame = create_modern_label_frame(main_container, "⚠️ Внимание")
        attention_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Прокрутка для внимания
        attention_scrollbar = tk.Scrollbar(attention_frame)
        attention_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.attention_text = tk.Text(attention_frame, wrap=tk.WORD, font=FONTS['body'],
                                     yscrollcommand=attention_scrollbar.set, state=tk.DISABLED,
                                     bg=COLORS['bg_light'], fg=COLORS['text_primary'],
                                     padx=15, pady=15, relief='flat', borderwidth=0)
        attention_scrollbar.config(command=self.attention_text.yview)
        self.attention_text.pack(fill=tk.BOTH, expand=True)
        
        # Кнопка обновления
        refresh_button = create_modern_button(self.main_frame, "🔄 Обновить", self.load_main_tab,
                                             style_type='secondary')
        refresh_button.pack(pady=15)
    
    def load_main_tab(self):
        """Загрузить данные для главной вкладки"""
        # Получить последние завершенные прохождения только для этого сотрудника
        attempts = self.attempt_model.get_recent_completed_attempts(limit=50, employee_id=self.user['id'])
        
        # Очистить текстовые поля
        self.news_text.config(state=tk.NORMAL)
        self.news_text.delete("1.0", tk.END)
        
        self.attention_text.config(state=tk.NORMAL)
        self.attention_text.delete("1.0", tk.END)
        
        # Разделить на новости и предупреждения
        news_items = []
        attention_items = []
        
        for attempt in attempts:
            test_title = attempt['test_title']
            
            # Получить информацию о тесте для определения минимального порога
            test = self.test_model.get_test(attempt['test_id'])
            min_pass_score = test.get('min_pass_score', 50.0) if test else 50.0
            
            # Определить, прошел ли тест (оценка >= min_pass_score%)
            is_passed = False
            score_text = "N/A"
            
            if attempt['score'] is not None and attempt['max_score'] is not None and attempt['max_score'] > 0:
                percentage = (attempt['score'] / attempt['max_score']) * 100
                score_text = f"{attempt['score']:.1f} из {attempt['max_score']:.1f} ({percentage:.1f}%)"
                is_passed = percentage >= min_pass_score
            elif attempt['score'] is None:
                # Поведенческий тест - считается пройденным
                is_passed = True
                score_text = "Пройден"
            
            # Форматировать дату
            completed_date = ""
            if attempt['completed_at']:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(attempt['completed_at'])
                    completed_date = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    completed_date = attempt['completed_at'][:16] if len(attempt['completed_at']) > 16 else attempt['completed_at']
            
            if is_passed:
                message = f"Я прошел тест \"{test_title}\" с оценкой {score_text}\nДата: {completed_date}\n\n"
                news_items.append(message)
            else:
                message = f"Я не прошел тест \"{test_title}\" с оценкой {score_text}\nДата: {completed_date}\n\n"
                attention_items.append(message)
        
        # Заполнить новости
        if news_items:
            self.news_text.insert("1.0", "".join(news_items))
        else:
            self.news_text.insert("1.0", "Нет новостей")
        
        self.news_text.config(state=tk.DISABLED)
        
        # Заполнить внимание
        if attention_items:
            self.attention_text.insert("1.0", "".join(attention_items))
        else:
            self.attention_text.insert("1.0", "Нет предупреждений")
        
        self.attention_text.config(state=tk.DISABLED)
    
    def on_tab_changed(self, event):
        """Обработчик переключения вкладок"""
        selected_tab = self.notebook.index(self.notebook.select())
        # Если выбрана вкладка "Главное" (индекс 0), обновить данные
        if selected_tab == 0:
            self.load_main_tab()
    
    def create_tests_tab(self):
        """Создать вкладку тестов"""
        # Кнопка прохождения теста
        buttons_frame = create_modern_frame(self.tests_frame, bg=COLORS['bg_main'])
        buttons_frame.pack(fill=tk.X, padx=15, pady=15)
        
        create_modern_button(buttons_frame, "▶️ Пройти тест", self.start_test,
                            style_type='primary').pack(side=tk.LEFT, padx=10)
        
        # Таблица назначенных тестов
        table_frame = tk.Frame(self.tests_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tests_tree = ttk.Treeview(table_frame, columns=("id", "title", "description", "type", "assigned_at"),
                                       show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tests_tree.yview)
        
        self.tests_tree.heading("id", text="ID")
        self.tests_tree.heading("title", text="Название")
        self.tests_tree.heading("description", text="Описание")
        self.tests_tree.heading("type", text="Тип")
        self.tests_tree.heading("assigned_at", text="Назначен")
        
        # Скрыть столбец ID для обычных пользователей
        self.tests_tree.column("id", width=0, stretch=False)
        self.tests_tree.column("title", width=200)
        self.tests_tree.column("description", width=300)
        self.tests_tree.column("type", width=150)
        self.tests_tree.column("assigned_at", width=150)
        
        self.tests_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Двойной клик для прохождения
        self.tests_tree.bind("<Double-1>", lambda e: self.start_test())
    
    def create_statistics_tab(self):
        """Создать вкладку статистики"""
        # Таблица результатов
        table_frame = tk.Frame(self.statistics_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.statistics_tree = ttk.Treeview(table_frame, 
                                           columns=("id", "test", "started", "completed", "score"),
                                           show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.statistics_tree.yview)
        
        self.statistics_tree.heading("id", text="ID")
        self.statistics_tree.heading("test", text="Тест")
        self.statistics_tree.heading("started", text="Начало")
        self.statistics_tree.heading("completed", text="Завершение")
        self.statistics_tree.heading("score", text="Оценка")
        
        # Скрыть столбец ID для обычных пользователей
        self.statistics_tree.column("id", width=0, stretch=False)
        self.statistics_tree.column("test", width=300)
        self.statistics_tree.column("started", width=150)
        self.statistics_tree.column("completed", width=150)
        self.statistics_tree.column("score", width=100)
        
        self.statistics_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Двойной клик для просмотра деталей
        self.statistics_tree.bind("<Double-1>", lambda e: self.view_attempt_details())
    
    def create_settings_tab(self):
        """Создать вкладку настроек"""
        settings_frame = tk.Frame(self.settings_frame)
        settings_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        create_modern_label(settings_frame, "⚙️ Настройки", 
                           font_type='heading', fg=COLORS['primary']).pack(pady=30)
        
        # Информация о пользователе
        info_frame = create_modern_label_frame(settings_frame, "👤 Информация о пользователе")
        info_frame.pack(fill=tk.X, pady=15, padx=20)
        
        create_modern_label(info_frame, f"Логин: {self.user['username']}", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, padx=15, pady=10)
        create_modern_label(info_frame, f"Роль: Сотрудник", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, padx=15, pady=10)
        if self.user['full_name']:
            create_modern_label(info_frame, f"ФИО: {self.user['full_name']}", 
                              font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, padx=15, pady=10)
        
        # Изменение пароля
        password_frame = create_modern_label_frame(settings_frame, "🔒 Изменение пароля")
        password_frame.pack(fill=tk.X, pady=15, padx=20)
        
        create_modern_label(password_frame, "Новый пароль:", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, padx=15, pady=10)
        self.new_password_entry = tk.Entry(password_frame, width=30, font=FONTS['body'], 
                                           show="*", relief='solid', borderwidth=1,
                                           bg=COLORS['bg_light'], fg=COLORS['text_primary'])
        self.new_password_entry.pack(anchor=tk.W, padx=15, pady=5, ipady=8)
        
        create_modern_label(password_frame, "Подтверждение пароля:", 
                          font_type='body', bg=COLORS['bg_light']).pack(anchor=tk.W, padx=15, pady=10)
        self.confirm_password_entry = tk.Entry(password_frame, width=30, font=FONTS['body'], 
                                               show="*", relief='solid', borderwidth=1,
                                               bg=COLORS['bg_light'], fg=COLORS['text_primary'])
        self.confirm_password_entry.pack(anchor=tk.W, padx=15, pady=5, ipady=8)
        
        create_modern_button(password_frame, "✅ Изменить пароль", self.change_password,
                           style_type='success').pack(pady=15)
        
        # Кнопка выхода
        create_modern_button(settings_frame, "🚪 Выйти из системы", self.logout,
                           style_type='danger', width=20).pack(pady=30)
    
    def load_my_tests(self):
        """Загрузить назначенные тесты"""
        # Очистить таблицу
        for item in self.tests_tree.get_children():
            self.tests_tree.delete(item)
        
        # Загрузить тесты
        tests = self.test_model.get_assigned_tests(self.user['id'])
        for test in tests:
            test_type = "Поведенческий" if test['is_behavioral'] else "Обычный"
            self.tests_tree.insert("", tk.END, values=(
                test['id'],
                test['title'],
                test['description'] or "",
                test_type,
                test['assigned_at']
            ))
    
    def load_my_statistics(self):
        """Загрузить статистику сотрудника"""
        # Очистить таблицу
        for item in self.statistics_tree.get_children():
            self.statistics_tree.delete(item)
        
        # Загрузить прохождения
        attempts = self.attempt_model.get_employee_attempts(self.user['id'])
        for attempt in attempts:
            score_text = ""
            if attempt['score'] is not None and attempt['max_score'] is not None:
                score_text = f"{attempt['score']:.1f} / {attempt['max_score']:.1f}"
            
            started = attempt['started_at'][:19] if attempt['started_at'] else ""
            completed = attempt['completed_at'][:19] if attempt['completed_at'] else ""
            
            self.statistics_tree.insert("", tk.END, values=(
                attempt['id'],
                attempt['test_title'],
                started,
                completed,
                score_text
            ))
    
    def start_test(self):
        """Начать прохождение теста"""
        selection = self.tests_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите тест для прохождения")
            return
        
        item = self.tests_tree.item(selection[0])
        test_id = item['values'][0]
        
        from gui.test_taking_window import TestTakingWindow
        test_window = TestTakingWindow(self.root, self.db, test_id, self.user['id'])
        self.root.wait_window(test_window.window)
        self.load_my_statistics()
        self.load_main_tab()  # Обновить главную вкладку
    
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
    
    def show_about(self):
        """Показать информацию о программе"""
        messagebox.showinfo("О программе", 
                          "Система тестирования сотрудников\n\n"
                          "Версия 1.0\n\n"
                          "Программное обеспечение для автоматизации\n"
                          "процесса тестирования сотрудников.")
    
    def logout(self):
        """Выход из системы"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите выйти?"):
            self.root.destroy()
            from gui.login_window import LoginWindow
            root = tk.Tk()
            LoginWindow(root)
            root.mainloop()


