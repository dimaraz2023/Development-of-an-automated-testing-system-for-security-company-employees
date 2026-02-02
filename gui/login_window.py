"""
Окно входа в систему
"""
import tkinter as tk
from tkinter import messagebox
from models import Database, User
from gui.styles import COLORS, FONTS, apply_modern_theme, create_modern_button, create_modern_entry, create_modern_label, create_modern_frame


class LoginWindow:
    """Окно авторизации"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Система тестирования - Вход")
        
        # Применить современную тему
        apply_modern_theme(self.root)
        
        # Полноэкранный режим
        self.root.state('zoomed')  # Для Windows - максимизировать окно
        
        self.db = Database()
        self.user_model = User(self.db)
        
        # Создание интерфейса
        self.create_widgets()
    
    def center_window(self):
        """Центрировать окно на экране (не используется в полноэкранном режиме)"""
        pass
    
    def create_widgets(self):
        """Создать элементы интерфейса"""
        # Основной контейнер с центрированием
        main_container = create_modern_frame(self.root, bg=COLORS['bg_main'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Центральный контейнер для формы входа
        center_frame = create_modern_frame(main_container, bg=COLORS['bg_main'])
        center_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Карточка входа
        card_frame = create_modern_frame(center_frame, bg=COLORS['bg_card'], 
                                        relief='flat', bd=0)
        card_frame.pack(padx=40, pady=40)
        
        # Заголовок
        title_label = create_modern_label(card_frame, "📚 Система тестирования", 
                                         font_type='title', fg=COLORS['primary'],
                                         bg=COLORS['bg_card'])
        title_label.pack(pady=(0, 12))
        
        subtitle_label = create_modern_label(card_frame, "Вход в систему", 
                                            font_type='body', fg=COLORS['text_secondary'],
                                            bg=COLORS['bg_card'])
        subtitle_label.pack(pady=(0, 50))
        
        # Фрейм для полей ввода
        input_frame = create_modern_frame(card_frame, bg=COLORS['bg_card'], 
                                         relief='flat', bd=0)
        input_frame.pack(pady=20, padx=40)
        
        # Поле логина
        login_label = create_modern_label(input_frame, "Логин", 
                                         font_type='body', fg=COLORS['text_primary'],
                                         bg=COLORS['bg_card'])
        login_label.grid(row=0, column=0, padx=20, pady=(0, 8), sticky="w")
        
        self.username_entry = create_modern_entry(input_frame, width=35)
        self.username_entry.grid(row=0, column=1, padx=20, pady=(0, 20), ipady=12)
        
        # Поле пароля
        password_label = create_modern_label(input_frame, "Пароль", 
                                            font_type='body', fg=COLORS['text_primary'],
                                            bg=COLORS['bg_card'])
        password_label.grid(row=1, column=0, padx=20, pady=(0, 8), sticky="w")
        
        self.password_entry = create_modern_entry(input_frame, width=35)
        self.password_entry.config(show="*")
        self.password_entry.grid(row=1, column=1, padx=20, pady=(0, 30), ipady=12)
        
        # Кнопка входа
        button_frame = create_modern_frame(card_frame, bg=COLORS['bg_card'])
        button_frame.pack(pady=(0, 20))
        
        login_button = create_modern_button(button_frame, "Войти", self.login, 
                                           style_type='primary', width=25)
        login_button.pack()
        
        # Привязка Enter к кнопке входа
        self.root.bind('<Return>', lambda e: self.login())
        self.username_entry.focus()
    
    def login(self):
        """Обработка входа"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return
        
        user = self.user_model.authenticate(username, password)
        
        if user:
            self.root.destroy()
            # Открыть соответствующее окно в зависимости от роли
            if user['role'] == 'manager':
                from gui.manager_window import ManagerWindow
                manager_root = tk.Tk()
                ManagerWindow(manager_root, user)
                manager_root.mainloop()
            else:
                from gui.employee_window import EmployeeWindow
                employee_root = tk.Tk()
                EmployeeWindow(employee_root, user)
                employee_root.mainloop()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")


