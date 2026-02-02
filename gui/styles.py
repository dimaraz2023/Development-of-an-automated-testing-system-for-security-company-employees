"""
Современные стили для приложения
"""
import tkinter as tk
from tkinter import ttk

# Современная цветовая палитра
COLORS = {
    'primary': '#6366f1',        # Индиго (более современный)
    'primary_hover': '#4f46e5', # Индиго (при наведении)
    'primary_light': '#818cf8', # Светлый индиго
    'secondary': '#64748b',     # Серый
    'success': '#22c55e',       # Зеленый
    'warning': '#f59e0b',       # Оранжевый
    'danger': '#ef4444',        # Красный
    'info': '#06b6d4',          # Циан
    
    'bg_main': '#f1f5f9',       # Основной фон (более теплый)
    'bg_light': '#ffffff',      # Светлый фон
    'bg_card': '#ffffff',       # Фон карточки
    'bg_hover': '#f8fafc',      # Фон при наведении
    'bg_dark': '#0f172a',       # Темный фон
    
    'text_primary': '#1e293b',  # Основной текст
    'text_secondary': '#64748b', # Вторичный текст
    'text_muted': '#94a3b8',    # Приглушенный текст
    'text_light': '#ffffff',    # Светлый текст
    
    'border': '#e2e8f0',        # Граница
    'border_light': '#f1f5f9',  # Светлая граница
    'border_focus': '#6366f1',  # Граница при фокусе
    
    'shadow': 'rgba(0, 0, 0, 0.1)',      # Тень
    'shadow_hover': 'rgba(0, 0, 0, 0.15)', # Тень при наведении
    'shadow_lg': 'rgba(0, 0, 0, 0.2)',   # Большая тень
}

# Современные шрифты
FONTS = {
    'title': ('Segoe UI', 28, 'bold'),
    'heading': ('Segoe UI', 18, 'bold'),
    'subheading': ('Segoe UI', 14, 'bold'),
    'body': ('Segoe UI', 11),
    'small': ('Segoe UI', 10),
    'button': ('Segoe UI', 11, 'bold'),
    'caption': ('Segoe UI', 9),
}

def configure_styles():
    """Настроить стили ttk"""
    style = ttk.Style()
    
    # Использовать современную тему
    try:
        style.theme_use('clam')
    except:
        style.theme_use('default')
    
    # Современные стили для кнопок
    style.configure('Primary.TButton',
                    font=FONTS['button'],
                    padding=(24, 12),
                    background=COLORS['primary'],
                    foreground=COLORS['text_light'],
                    borderwidth=0,
                    focuscolor='none',
                    relief='flat')
    
    style.map('Primary.TButton',
              background=[('active', COLORS['primary_hover']),
                        ('pressed', COLORS['primary_hover'])],
              relief=[('pressed', 'sunken')])
    
    style.configure('Secondary.TButton',
                    font=FONTS['button'],
                    padding=(24, 12),
                    background=COLORS['secondary'],
                    foreground=COLORS['text_light'],
                    borderwidth=0,
                    relief='flat')
    
    style.map('Secondary.TButton',
              background=[('active', '#475569')],
              relief=[('pressed', 'sunken')])
    
    style.configure('Success.TButton',
                    font=FONTS['button'],
                    padding=(24, 12),
                    background=COLORS['success'],
                    foreground=COLORS['text_light'],
                    borderwidth=0,
                    relief='flat')
    
    style.map('Success.TButton',
              background=[('active', '#16a34a')],
              relief=[('pressed', 'sunken')])
    
    style.configure('Danger.TButton',
                    font=FONTS['button'],
                    padding=(24, 12),
                    background=COLORS['danger'],
                    foreground=COLORS['text_light'],
                    borderwidth=0,
                    relief='flat')
    
    style.map('Danger.TButton',
              background=[('active', '#dc2626')],
              relief=[('pressed', 'sunken')])
    
    # Современный стиль для Entry
    style.configure('Modern.TEntry',
                    fieldbackground=COLORS['bg_light'],
                    borderwidth=2,
                    relief='solid',
                    padding=12,
                    bordercolor=COLORS['border'],
                    lightcolor=COLORS['border'],
                    darkcolor=COLORS['border'])
    
    style.map('Modern.TEntry',
              bordercolor=[('focus', COLORS['border_focus'])],
              lightcolor=[('focus', COLORS['border_focus'])],
              darkcolor=[('focus', COLORS['border_focus'])])
    
    # Современный стиль для Notebook
    style.configure('TNotebook',
                    background=COLORS['bg_main'],
                    borderwidth=0)
    
    style.configure('TNotebook.Tab',
                    padding=(24, 14),
                    font=FONTS['body'],
                    background=COLORS['bg_light'],
                    foreground=COLORS['text_secondary'])
    
    style.map('TNotebook.Tab',
              background=[('selected', COLORS['primary']),
                        ('active', COLORS['bg_hover'])],
              foreground=[('selected', COLORS['text_light']),
                         ('active', COLORS['text_primary'])],
              expand=[('selected', [1, 1, 1, 0])])
    
    # Современный стиль для Treeview
    style.configure('Treeview',
                    background=COLORS['bg_light'],
                    foreground=COLORS['text_primary'],
                    fieldbackground=COLORS['bg_light'],
                    font=FONTS['body'],
                    rowheight=32,
                    borderwidth=0)
    
    style.configure('Treeview.Heading',
                    background=COLORS['primary'],
                    foreground=COLORS['text_light'],
                    font=FONTS['subheading'],
                    relief='flat',
                    borderwidth=0,
                    padding=(10, 8))
    
    style.map('Treeview',
              background=[('selected', COLORS['primary']),
                        ('!selected', COLORS['bg_light'])],
              foreground=[('selected', COLORS['text_light']),
                         ('!selected', COLORS['text_primary'])])
    
    style.map('Treeview.Heading',
              background=[('active', COLORS['primary_hover'])])
    
    # Современный стиль для LabelFrame
    style.configure('TLabelframe',
                    background=COLORS['bg_card'],
                    borderwidth=0,
                    relief='flat')
    
    style.configure('TLabelframe.Label',
                    background=COLORS['bg_card'],
                    foreground=COLORS['text_primary'],
                    font=FONTS['subheading'])

def create_modern_button(parent, text, command, style_type='primary', width=None, height=None):
    """Создать современную кнопку"""
    style_map = {
        'primary': 'Primary.TButton',
        'secondary': 'Secondary.TButton',
        'success': 'Success.TButton',
        'danger': 'Danger.TButton',
    }
    
    btn = ttk.Button(parent, text=text, command=command, 
                     style=style_map.get(style_type, 'Primary.TButton'))
    
    if width:
        btn.config(width=width)
    if height:
        # Tkinter не поддерживает height напрямую для ttk.Button
        pass
    
    return btn

def create_modern_entry(parent, width=None, font=None):
    """Создать современное поле ввода"""
    entry = ttk.Entry(parent, style='Modern.TEntry', width=width, font=font or FONTS['body'])
    return entry

def create_modern_label(parent, text, font_type='body', fg=None, bg=None):
    """Создать современную метку"""
    font = FONTS.get(font_type, FONTS['body'])
    color = fg or COLORS['text_primary']
    bg_color = bg or COLORS['bg_main']
    
    label = tk.Label(parent, text=text, font=font, 
                    foreground=color, background=bg_color)
    return label

def create_modern_frame(parent, bg=None, relief='flat', bd=0):
    """Создать современный фрейм"""
    bg_color = bg or COLORS['bg_main']
    frame = tk.Frame(parent, bg=bg_color, relief=relief, bd=bd, highlightthickness=0)
    return frame

def create_card_frame(parent, bg=None):
    """Создать карточку с тенью (визуальный эффект)"""
    bg_color = bg or COLORS['bg_card']
    card = tk.Frame(parent, bg=bg_color, relief='flat', bd=0)
    return card

def create_modern_label_frame(parent, text, font_type='subheading'):
    """Создать современный LabelFrame"""
    font = FONTS.get(font_type, FONTS['subheading'])
    frame = ttk.LabelFrame(parent, text=text, style='TLabelframe')
    return frame

def apply_modern_theme(root):
    """Применить современную тему к корневому окну"""
    root.configure(bg=COLORS['bg_main'])
    
    # Настроить стили
    configure_styles()

