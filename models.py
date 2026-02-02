"""
Модели данных для системы тестирования
"""
import sqlite3
import hashlib
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
import os
import sys

class Database:
    """Класс для работы с базой данных SQLite"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__))
            db_path = os.path.join(base_dir, "testing_system.db")
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Получить соединение с базой данных"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Инициализация базы данных и создание таблиц"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('manager', 'employee')),
                full_name TEXT,
                position TEXT,
                hire_date TEXT,
                birth_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Добавить новые поля, если их нет (для существующих БД)
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN position TEXT")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN hire_date TEXT")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN birth_date TEXT")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        # Таблица тестов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                is_behavioral INTEGER DEFAULT 0,
                random_order INTEGER DEFAULT 1,
                total_questions INTEGER DEFAULT NULL,
                show_questions INTEGER DEFAULT NULL,
                min_pass_score REAL DEFAULT 50.0,
                intro_question_text TEXT,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
        """)
        
        # Добавить поле random_order, если его нет (для существующих БД)
        try:
            cursor.execute("ALTER TABLE tests ADD COLUMN random_order INTEGER DEFAULT 1")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        # Добавить поля total_questions и show_questions, если их нет
        try:
            cursor.execute("ALTER TABLE tests ADD COLUMN total_questions INTEGER DEFAULT NULL")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        try:
            cursor.execute("ALTER TABLE tests ADD COLUMN show_questions INTEGER DEFAULT NULL")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        # Добавить поле min_pass_score, если его нет
        try:
            cursor.execute("ALTER TABLE tests ADD COLUMN min_pass_score REAL DEFAULT 50.0")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        # Добавить поле intro_question_text, если его нет
        try:
            cursor.execute("ALTER TABLE tests ADD COLUMN intro_question_text TEXT")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        # Добавить поле enable_confidence, если его нет
        try:
            cursor.execute("ALTER TABLE tests ADD COLUMN enable_confidence INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        # Добавить новые поля в question_answers, если их нет
        try:
            cursor.execute("ALTER TABLE question_answers ADD COLUMN input_start_time TEXT")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        try:
            cursor.execute("ALTER TABLE question_answers ADD COLUMN input_end_time TEXT")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        try:
            cursor.execute("ALTER TABLE question_answers ADD COLUMN char_count INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass  # Поле уже существует
        
        # Таблица вопросов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                question_type TEXT NOT NULL CHECK(question_type IN ('single', 'multiple', 'video', 'open')),
                image_path TEXT,
                video_path TEXT,
                order_index INTEGER,
                FOREIGN KEY (test_id) REFERENCES tests(id) ON DELETE CASCADE
            )
        """)
        
        # Таблица вариантов ответов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS answer_options (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                option_text TEXT NOT NULL,
                is_correct INTEGER DEFAULT 0,
                order_index INTEGER,
                FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
            )
        """)
        
        # Таблица назначений тестов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id INTEGER NOT NULL,
                employee_id INTEGER NOT NULL,
                assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (test_id) REFERENCES tests(id) ON DELETE CASCADE,
                FOREIGN KEY (employee_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(test_id, employee_id)
            )
        """)
        
        # Таблица прохождений тестов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id INTEGER NOT NULL,
                employee_id INTEGER NOT NULL,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                score REAL,
                max_score REAL,
                FOREIGN KEY (test_id) REFERENCES tests(id) ON DELETE CASCADE,
                FOREIGN KEY (employee_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        # Таблица ответов на вопросы
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS question_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                attempt_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                answer_data TEXT,
                time_spent INTEGER,
                answer_changes INTEGER DEFAULT 0,
                video_views INTEGER DEFAULT 0,
                input_start_time TEXT,
                input_end_time TEXT,
                char_count INTEGER DEFAULT 0,
                answered_at TIMESTAMP,
                FOREIGN KEY (attempt_id) REFERENCES test_attempts(id) ON DELETE CASCADE,
                FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        conn.close()
        
        # Создать администратора по умолчанию
        self.create_default_admin()

    def execute(self, query, params=()):
        """Выполнить SQL-запрос с коммитом"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        conn.close()
        return cursor.lastrowid
    
    def create_default_admin(self):
        """Создать администратора по умолчанию"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Проверить, есть ли уже пользователи
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            # Создать администратора: admin/admin
            password_hash = hashlib.sha256("admin".encode()).hexdigest()
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, full_name)
                VALUES (?, ?, ?, ?)
            """, ("admin", password_hash, "manager", "Администратор"))
            conn.commit()
        
        conn.close()


class User:
    """Класс для работы с пользователями"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def authenticate(self, username: str, password: str) -> Optional[Dict]:
        """Аутентификация пользователя"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute("""
            SELECT id, username, role, full_name FROM users
            WHERE username = ? AND password_hash = ?
        """, (username, password_hash))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'username': row[1],
                'role': row[2],
                'full_name': row[3]
            }
        return None
    
    def create_user(self, username: str, password: str, role: str, full_name: str = "", 
                   position: str = None, hire_date: str = None, birth_date: str = None) -> bool:
        """Создать нового пользователя"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, full_name, position, hire_date, birth_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (username, password_hash, role, full_name, position, hire_date, birth_date))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False

    def update_employee(self, employee_id, username=None, password=None, full_name=None, position=None, hire_date=None, birth_date=None):
        """Обновить данные сотрудника (логин, пароль, ФИО, должность, даты)"""
        try:
            fields = []
            values = []

            # Логин
            if username is not None:
                fields.append("username = ?")
                values.append(username)

            if password is not None:
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                fields.append("password_hash = ?")
                values.append(password_hash)

            if full_name is not None:
                fields.append("full_name=?")
                values.append(full_name)

            if position is not None:
                fields.append("position=?")
                values.append(position)

            if hire_date is not None:
                fields.append("hire_date=?")
                values.append(hire_date)

            if birth_date is not None:
                fields.append("birth_date=?")
                values.append(birth_date)

            if not fields:
                return True # нечего обновлять

            values.append(employee_id)
            query = f"UPDATE users SET {', '.join(fields)} WHERE id = ? AND role = 'employee'"
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, values)
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print("Ошибка обновления сотрудника:", e)
            return False

    def get_employee_by_id(self, employee_id: int) -> dict:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, username, full_name, position, hire_date, birth_date
            FROM users
            WHERE id = ? AND role = 'employee'
        """, (employee_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return {
                'id': row[0],
                'username': row[1],
                'full_name': row[2],
                'position': row[3],
                'hire_date': row[4],
                'birth_date': row[5]
            }
        return None
    
    def delete_user(self, user_id: int) -> bool:
        """Удалить пользователя"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def get_all_employees(self) -> List[Dict]:
        """Получить всех сотрудников"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Проверить наличие новых полей
        cursor.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in cursor.fetchall()]
        has_position = 'position' in columns
        has_hire_date = 'hire_date' in columns
        has_birth_date = 'birth_date' in columns
        
        # Построить запрос
        select_fields = ["id", "username", "full_name"]
        if has_position:
            select_fields.append("position")
        if has_hire_date:
            select_fields.append("hire_date")
        if has_birth_date:
            select_fields.append("birth_date")
        select_fields.append("created_at")
        
        query = f"""
            SELECT {', '.join(select_fields)} FROM users
            WHERE role = 'employee'
            ORDER BY username
        """
        cursor.execute(query)
        
        employees = []
        for row in cursor.fetchall():
            employee = {
                'id': row[0],
                'username': row[1],
                'full_name': row[2] if len(row) > 2 else None,
                'created_at': row[-1]
            }
            
            idx = 3
            if has_position:
                employee['position'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                employee['position'] = None
            
            if has_hire_date:
                employee['hire_date'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                employee['hire_date'] = None
            
            if has_birth_date:
                employee['birth_date'] = row[idx] if idx < len(row) else None
            else:
                employee['birth_date'] = None
            
            employees.append(employee)
        
        conn.close()
        return employees
    
    def get_employee_average_score(self, employee_id: int) -> Optional[float]:
        """Получить среднюю оценку сотрудника"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT AVG(ta.score * 100.0 / ta.max_score) as avg_percentage
            FROM test_attempts ta
            WHERE ta.employee_id = ? 
            AND ta.completed_at IS NOT NULL
            AND ta.score IS NOT NULL 
            AND ta.max_score IS NOT NULL 
            AND ta.max_score > 0
        """, (employee_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row and row[0] is not None:
            return float(row[0])
        return None
    
    def change_password(self, user_id: int, new_password: str) -> bool:
        """Изменить пароль пользователя"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            password_hash = hashlib.sha256(new_password.encode()).hexdigest()
            cursor.execute("""
                UPDATE users SET password_hash = ? WHERE id = ?
            """, (password_hash, user_id))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def change_username(self, user_id: int, new_username: str) -> bool:
        """Изменить логин пользователя"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Проверить, не занят ли новый логин другим пользователем
            cursor.execute("SELECT id FROM users WHERE username = ? AND id != ?", (new_username, user_id))
            if cursor.fetchone():
                conn.close()
                return False  # Логин уже занят
            
            cursor.execute("""
                UPDATE users SET username = ? WHERE id = ?
            """, (new_username, user_id))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False


class Test:
    """Класс для работы с тестами"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def create_test(self, title: str, description: str, created_by: int, is_behavioral: bool = False, 
                   random_order: bool = True, total_questions: int = None, show_questions: int = None,
                   min_pass_score: float = 50.0, intro_question_text: str = None, enable_confidence: bool = False) -> int:
        """Создать новый тест"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Проверить наличие полей
        cursor.execute("PRAGMA table_info(tests)")
        columns = [col[1] for col in cursor.fetchall()]
        has_intro_question = 'intro_question_text' in columns
        has_enable_confidence = 'enable_confidence' in columns
        
        if has_intro_question and has_enable_confidence:
            cursor.execute("""
                INSERT INTO tests (title, description, created_by, is_behavioral, random_order, total_questions, show_questions, min_pass_score, intro_question_text, enable_confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, description, created_by, 1 if is_behavioral else 0, 1 if random_order else 0, 
                  total_questions, show_questions, min_pass_score, intro_question_text, 1 if enable_confidence else 0))
        elif has_intro_question:
            cursor.execute("""
                INSERT INTO tests (title, description, created_by, is_behavioral, random_order, total_questions, show_questions, min_pass_score, intro_question_text)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, description, created_by, 1 if is_behavioral else 0, 1 if random_order else 0, 
                  total_questions, show_questions, min_pass_score, intro_question_text))
        else:
            cursor.execute("""
                INSERT INTO tests (title, description, created_by, is_behavioral, random_order, total_questions, show_questions, min_pass_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, description, created_by, 1 if is_behavioral else 0, 1 if random_order else 0, 
                  total_questions, show_questions, min_pass_score))
        
        test_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return test_id
    
    def update_test(self, test_id: int, title: str, description: str, is_behavioral: bool = False, 
                   random_order: bool = True, total_questions: int = None, show_questions: int = None,
                   min_pass_score: float = 50.0, intro_question_text: str = None, enable_confidence: bool = False) -> bool:
        """Обновить тест"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Проверить наличие полей
            cursor.execute("PRAGMA table_info(tests)")
            columns = [col[1] for col in cursor.fetchall()]
            has_intro_question = 'intro_question_text' in columns
            has_enable_confidence = 'enable_confidence' in columns
            
            if has_intro_question and has_enable_confidence:
                cursor.execute("""
                    UPDATE tests SET title = ?, description = ?, is_behavioral = ?, random_order = ?, 
                    total_questions = ?, show_questions = ?, min_pass_score = ?, intro_question_text = ?, enable_confidence = ?
                    WHERE id = ?
                """, (title, description, 1 if is_behavioral else 0, 1 if random_order else 0, 
                      total_questions, show_questions, min_pass_score, intro_question_text, 1 if enable_confidence else 0, test_id))
            elif has_intro_question:
                cursor.execute("""
                    UPDATE tests SET title = ?, description = ?, is_behavioral = ?, random_order = ?, 
                    total_questions = ?, show_questions = ?, min_pass_score = ?, intro_question_text = ?
                    WHERE id = ?
                """, (title, description, 1 if is_behavioral else 0, 1 if random_order else 0, 
                      total_questions, show_questions, min_pass_score, intro_question_text, test_id))
            else:
                cursor.execute("""
                    UPDATE tests SET title = ?, description = ?, is_behavioral = ?, random_order = ?, 
                    total_questions = ?, show_questions = ?, min_pass_score = ?
                    WHERE id = ?
                """, (title, description, 1 if is_behavioral else 0, 1 if random_order else 0, 
                      total_questions, show_questions, min_pass_score, test_id))
            
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def delete_test(self, test_id: int) -> bool:
        """Удалить тест"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM tests WHERE id = ?", (test_id,))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def get_all_tests(self) -> List[Dict]:
        """Получить все тесты"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Проверить наличие полей
        cursor.execute("PRAGMA table_info(tests)")
        columns = [col[1] for col in cursor.fetchall()]
        has_random_order = 'random_order' in columns
        has_total_questions = 'total_questions' in columns
        has_show_questions = 'show_questions' in columns
        has_min_pass_score = 'min_pass_score' in columns
        has_intro_question = 'intro_question_text' in columns
        has_enable_confidence = 'enable_confidence' in columns
        
        # Построить запрос в зависимости от наличия полей
        select_fields = ["t.id", "t.title", "t.description", "t.is_behavioral"]
        if has_random_order:
            select_fields.append("t.random_order")
        if has_total_questions:
            select_fields.append("t.total_questions")
        if has_show_questions:
            select_fields.append("t.show_questions")
        if has_min_pass_score:
            select_fields.append("t.min_pass_score")
        if has_intro_question:
            select_fields.append("t.intro_question_text")
        if has_enable_confidence:
            select_fields.append("t.enable_confidence")
        select_fields.extend(["t.created_at", "u.username as created_by"])
        
        query = f"""
            SELECT {', '.join(select_fields)}
            FROM tests t
            LEFT JOIN users u ON t.created_by = u.id
            ORDER BY t.created_at DESC
        """
        cursor.execute(query)
        
        tests = []
        for row in cursor.fetchall():
            test_dict = {
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'is_behavioral': bool(row[3])
            }
            
            # Обработка полей по индексам
            idx = 4
            if has_random_order:
                test_dict['random_order'] = bool(row[idx])
                idx += 1
            else:
                test_dict['random_order'] = True
            
            if has_total_questions:
                test_dict['total_questions'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                test_dict['total_questions'] = None
            
            if has_show_questions:
                test_dict['show_questions'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                test_dict['show_questions'] = None
            
            if has_min_pass_score:
                test_dict['min_pass_score'] = float(row[idx]) if idx < len(row) and row[idx] is not None else 50.0
                idx += 1
            else:
                test_dict['min_pass_score'] = 50.0
            
            if has_intro_question:
                test_dict['intro_question_text'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                test_dict['intro_question_text'] = None
            
            if has_enable_confidence:
                test_dict['enable_confidence'] = bool(row[idx]) if idx < len(row) else False
                idx += 1
            else:
                test_dict['enable_confidence'] = False
            
            test_dict['created_at'] = row[-2]
            test_dict['created_by'] = row[-1]
            tests.append(test_dict)
        
        conn.close()
        return tests
    
    def import_tests(self, tests_data: List[Dict], created_by: int) -> Dict[str, int]:
        """Импортировать тесты из данных (JSON формат экспорта)
        
        Args:
            tests_data: Список словарей с данными тестов
            created_by: ID пользователя, который импортирует тесты
            
        Returns:
            Словарь с результатами: {'imported': количество, 'errors': количество}
        """
        question_model = Question(self.db)
        imported_count = 0
        error_count = 0
        
        for test_data in tests_data:
            try:
                # Создать тест
                title = test_data.get('title', 'Импортированный тест')
                description = test_data.get('description', '')
                is_behavioral = test_data.get('is_behavioral', False)
                random_order = test_data.get('random_order', True)
                total_questions = test_data.get('total_questions')
                show_questions = test_data.get('show_questions')
                min_pass_score = test_data.get('min_pass_score', 50.0)
                intro_question_text = test_data.get('intro_question_text')
                enable_confidence = test_data.get('enable_confidence', False)
                
                test_id = self.create_test(
                    title=title,
                    description=description,
                    created_by=created_by,
                    is_behavioral=is_behavioral,
                    random_order=random_order,
                    total_questions=total_questions,
                    show_questions=show_questions,
                    min_pass_score=min_pass_score,
                    intro_question_text=intro_question_text,
                    enable_confidence=enable_confidence
                )
                
                # Импортировать вопросы
                questions = test_data.get('questions', [])
                for q_data in questions:
                    question_text = q_data.get('text', '')
                    question_type = q_data.get('type', 'single')
                    image_path = q_data.get('image_path')
                    video_path = q_data.get('video_path')
                    
                    question_id = question_model.create_question(
                        test_id=test_id,
                        question_text=question_text,
                        question_type=question_type,
                        image_path=image_path,
                        video_path=video_path
                    )
                    
                    # Импортировать варианты ответов
                    options = q_data.get('options', [])
                    for opt_data in options:
                        option_text = opt_data.get('text', '')
                        is_correct = opt_data.get('is_correct', False)
                        question_model.add_answer_option(
                            question_id=question_id,
                            option_text=option_text,
                            is_correct=is_correct
                        )
                
                imported_count += 1
            except Exception as e:
                error_count += 1
                print(f"Ошибка импорта теста '{test_data.get('title', 'Unknown')}': {str(e)}")
        
        return {'imported': imported_count, 'errors': error_count}
    
    def get_test(self, test_id: int) -> Optional[Dict]:
        """Получить тест по ID"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Проверить наличие полей
        cursor.execute("PRAGMA table_info(tests)")
        columns = [col[1] for col in cursor.fetchall()]
        has_random_order = 'random_order' in columns
        has_total_questions = 'total_questions' in columns
        has_show_questions = 'show_questions' in columns
        has_min_pass_score = 'min_pass_score' in columns
        has_intro_question = 'intro_question_text' in columns
        has_enable_confidence = 'enable_confidence' in columns
        
        # Построить запрос
        select_fields = ["id", "title", "description", "is_behavioral"]
        if has_random_order:
            select_fields.append("random_order")
        if has_total_questions:
            select_fields.append("total_questions")
        if has_show_questions:
            select_fields.append("show_questions")
        if has_min_pass_score:
            select_fields.append("min_pass_score")
        if has_intro_question:
            select_fields.append("intro_question_text")
        if has_enable_confidence:
            select_fields.append("enable_confidence")
        select_fields.extend(["created_by", "created_at"])
        
        query = f"SELECT {', '.join(select_fields)} FROM tests WHERE id = ?"
        cursor.execute(query, (test_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            test_dict = {
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'is_behavioral': bool(row[3])
            }
            
            idx = 4
            if has_random_order:
                test_dict['random_order'] = bool(row[idx])
                idx += 1
            else:
                test_dict['random_order'] = True
            
            if has_total_questions:
                test_dict['total_questions'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                test_dict['total_questions'] = None
            
            if has_show_questions:
                test_dict['show_questions'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                test_dict['show_questions'] = None
            
            if has_min_pass_score:
                test_dict['min_pass_score'] = float(row[idx]) if idx < len(row) and row[idx] is not None else 50.0
                idx += 1
            else:
                test_dict['min_pass_score'] = 50.0
            
            if has_intro_question:
                test_dict['intro_question_text'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                test_dict['intro_question_text'] = None
            
            if has_enable_confidence:
                test_dict['enable_confidence'] = bool(row[idx]) if idx < len(row) else False
                idx += 1
            else:
                test_dict['enable_confidence'] = False
            
            test_dict['created_by'] = row[-2]
            test_dict['created_at'] = row[-1]
            
            return test_dict
        return None
    
    def assign_test(self, test_id: int, employee_id: int) -> bool:
        """Назначить тест сотруднику"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO test_assignments (test_id, employee_id)
                VALUES (?, ?)
            """, (test_id, employee_id))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def get_assigned_tests(self, employee_id: int) -> List[Dict]:
        """Получить назначенные тесты для сотрудника"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Проверить наличие поля min_pass_score, intro_question_text и enable_confidence
        cursor.execute("PRAGMA table_info(tests)")
        columns = [col[1] for col in cursor.fetchall()]
        has_min_pass_score = 'min_pass_score' in columns
        has_intro_question = 'intro_question_text' in columns
        has_enable_confidence = 'enable_confidence' in columns
        
        select_fields = ["t.id", "t.title", "t.description", "t.is_behavioral", "ta.assigned_at"]
        if has_min_pass_score:
            select_fields.append("t.min_pass_score")
        if has_intro_question:
            select_fields.append("t.intro_question_text")
        if has_enable_confidence:
            select_fields.append("t.enable_confidence")
        
        query = f"""
            SELECT {', '.join(select_fields)}
            FROM tests t
            INNER JOIN test_assignments ta ON t.id = ta.test_id
            WHERE ta.employee_id = ?
            ORDER BY ta.assigned_at DESC
        """
        cursor.execute(query, (employee_id,))
        
        tests = []
        for row in cursor.fetchall():
            test_dict = {
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'is_behavioral': bool(row[3]),
                'assigned_at': row[4]
            }
            
            idx = 5 # Начинаем с индекса после 'assigned_at'
            if has_min_pass_score:
                test_dict['min_pass_score'] = float(row[idx]) if idx < len(row) and row[idx] is not None else 50.0
                idx += 1
            else:
                test_dict['min_pass_score'] = 50.0
            
            if has_intro_question:
                test_dict['intro_question_text'] = row[idx] if idx < len(row) else None
                idx += 1
            else:
                test_dict['intro_question_text'] = None
            
            if has_enable_confidence:
                test_dict['enable_confidence'] = bool(row[idx]) if idx < len(row) else False
                idx += 1
            else:
                test_dict['enable_confidence'] = False
            
            tests.append(test_dict)
        
        conn.close()
        return tests


class Question:
    """Класс для работы с вопросами"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def create_question(self, test_id: int, question_text: str, question_type: str,
                       image_path: str = None, video_path: str = None) -> int:
        """Создать вопрос"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Получить максимальный order_index
        cursor.execute("""
            SELECT MAX(order_index) FROM questions WHERE test_id = ?
        """, (test_id,))
        max_order = cursor.fetchone()[0]
        order_index = (max_order or 0) + 1
        
        cursor.execute("""
            INSERT INTO questions (test_id, question_text, question_type, image_path, video_path, order_index)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (test_id, question_text, question_type, image_path, video_path, order_index))
        
        question_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return question_id
    
    def update_question(self, question_id: int, question_text: str, question_type: str,
                       image_path: str = None, video_path: str = None) -> bool:
        """Обновить вопрос"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE questions SET question_text = ?, question_type = ?, 
                image_path = ?, video_path = ?
                WHERE id = ?
            """, (question_text, question_type, image_path, video_path, question_id))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def delete_question(self, question_id: int) -> bool:
        """Удалить вопрос"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM questions WHERE id = ?", (question_id,))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def get_questions(self, test_id: int, random_order: bool = False) -> List[Dict]:
        """Получить вопросы теста"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        order_clause = "ORDER BY RANDOM()" if random_order else "ORDER BY order_index"
        cursor.execute(f"""
            SELECT id, question_text, question_type, image_path, video_path, order_index
            FROM questions WHERE test_id = ?
            {order_clause}
        """, (test_id,))
        
        questions = []
        for row in cursor.fetchall():
            questions.append({
                'id': row[0],
                'question_text': row[1],
                'question_type': row[2],
                'image_path': row[3],
                'video_path': row[4],
                'order_index': row[5]
            })
        
        conn.close()
        return questions
    
    def add_answer_option(self, question_id: int, option_text: str, is_correct: bool = False) -> int:
        """Добавить вариант ответа"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Получить максимальный order_index
        cursor.execute("""
            SELECT MAX(order_index) FROM answer_options WHERE question_id = ?
        """, (question_id,))
        max_order = cursor.fetchone()[0]
        order_index = (max_order or 0) + 1
        
        cursor.execute("""
            INSERT INTO answer_options (question_id, option_text, is_correct, order_index)
            VALUES (?, ?, ?, ?)
        """, (question_id, option_text, 1 if is_correct else 0, order_index))
        
        option_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return option_id
    
    def get_answer_options(self, question_id: int, random_order: bool = False) -> List[Dict]:
        """Получить варианты ответов для вопроса"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        order_clause = "ORDER BY RANDOM()" if random_order else "ORDER BY order_index"
        cursor.execute(f"""
            SELECT id, option_text, is_correct, order_index
            FROM answer_options WHERE question_id = ?
            {order_clause}
        """, (question_id,))
        
        options = []
        for row in cursor.fetchall():
            options.append({
                'id': row[0],
                'option_text': row[1],
                'is_correct': bool(row[2]),
                'order_index': row[3]
            })
        
        conn.close()
        return options
    
    def update_answer_option(self, option_id: int, option_text: str, is_correct: bool) -> bool:
        """Обновить вариант ответа"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE answer_options SET option_text = ?, is_correct = ?
                WHERE id = ?
            """, (option_text, 1 if is_correct else 0, option_id))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    def delete_answer_option(self, option_id: int) -> bool:
        """Удалить вариант ответа"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM answer_options WHERE id = ?", (option_id,))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False


class TestAttempt:
    """Класс для работы с прохождениями тестов"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def start_attempt(self, test_id: int, employee_id: int) -> int:
        """Начать прохождение теста"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO test_attempts (test_id, employee_id, started_at)
            VALUES (?, ?, ?)
        """, (test_id, employee_id, datetime.now().isoformat()))
        
        attempt_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return attempt_id
    
    def complete_attempt(self, attempt_id: int, score: float = None, max_score: float = None):
        """Завершить прохождение теста"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE test_attempts SET completed_at = ?, score = ?, max_score = ?
            WHERE id = ?
        """, (datetime.now().isoformat(), score, max_score, attempt_id))
        
        conn.commit()
        conn.close()
    
    def save_answer(self, attempt_id: int, question_id: int, answer_data: Any,
                   time_spent: int, answer_changes: int = 0, video_views: int = 0,
                   input_start_time: str = None, input_end_time: str = None, char_count: int = 0):
        """Сохранить ответ на вопрос"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        answer_json = json.dumps(answer_data, ensure_ascii=False)
        
        # Проверить наличие новых полей
        cursor.execute("PRAGMA table_info(question_answers)")
        columns = [col[1] for col in cursor.fetchall()]
        has_input_times = 'input_start_time' in columns and 'input_end_time' in columns
        has_char_count = 'char_count' in columns
        
        if has_input_times and has_char_count:
            cursor.execute("""
                INSERT INTO question_answers 
                (attempt_id, question_id, answer_data, time_spent, answer_changes, video_views, 
                 input_start_time, input_end_time, char_count, answered_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (attempt_id, question_id, answer_json, time_spent, answer_changes, 
                  video_views, input_start_time, input_end_time, char_count, datetime.now().isoformat()))
        else:
            cursor.execute("""
                INSERT INTO question_answers 
                (attempt_id, question_id, answer_data, time_spent, answer_changes, video_views, answered_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (attempt_id, question_id, answer_json, time_spent, answer_changes, 
                  video_views, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def get_attempt(self, attempt_id: int) -> Optional[Dict]:
        """Получить информацию о прохождении"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, test_id, employee_id, started_at, completed_at, score, max_score
            FROM test_attempts WHERE id = ?
        """, (attempt_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'test_id': row[1],
                'employee_id': row[2],
                'started_at': row[3],
                'completed_at': row[4],
                'score': row[5],
                'max_score': row[6]
            }
        return None
    
    def get_employee_attempts(self, employee_id: int) -> List[Dict]:
        """Получить все прохождения сотрудника"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT ta.id, ta.test_id, t.title, ta.started_at, ta.completed_at, 
                   ta.score, ta.max_score
            FROM test_attempts ta
            INNER JOIN tests t ON ta.test_id = t.id
            WHERE ta.employee_id = ?
            ORDER BY ta.started_at DESC
        """, (employee_id,))
        
        attempts = []
        for row in cursor.fetchall():
            attempts.append({
                'id': row[0],
                'test_id': row[1],
                'test_title': row[2],
                'started_at': row[3],
                'completed_at': row[4],
                'score': row[5],
                'max_score': row[6]
            })
        
        conn.close()
        return attempts
    
    def get_attempt_answers(self, attempt_id: int) -> List[Dict]:
        """Получить ответы на вопросы в прохождении"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT qa.id, qa.question_id, q.question_text, qa.answer_data,
                   qa.time_spent, qa.answer_changes, qa.video_views, qa.answered_at
            FROM question_answers qa
            INNER JOIN questions q ON qa.question_id = q.id
            WHERE qa.attempt_id = ?
            ORDER BY qa.answered_at
        """, (attempt_id,))
        
        answers = []
        for row in cursor.fetchall():
            # Безопасная обработка JSON данных
            answer_data = None
            if row[3]:
                try:
                    answer_data = json.loads(row[3])
                except (json.JSONDecodeError, TypeError):
                    # Если не удалось распарсить, сохранить как строку
                    answer_data = row[3]
            
            answers.append({
                'id': row[0],
                'question_id': row[1],
                'question_text': row[2],
                'answer_data': answer_data,
                'time_spent': row[4],
                'answer_changes': row[5],
                'video_views': row[6],
                'answered_at': row[7]
            })
        
        conn.close()
        return answers
    
    def get_all_attempts(self) -> List[Dict]:
        """Получить все прохождения (для руководителя)"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT ta.id, ta.test_id, t.title, u.username, u.full_name,
                   ta.started_at, ta.completed_at, ta.score, ta.max_score
            FROM test_attempts ta
            INNER JOIN tests t ON ta.test_id = t.id
            INNER JOIN users u ON ta.employee_id = u.id
            ORDER BY ta.started_at DESC
        """)
        
        attempts = []
        for row in cursor.fetchall():
            attempts.append({
                'id': row[0],
                'test_id': row[1],
                'test_title': row[2],
                'employee_username': row[3],
                'employee_full_name': row[4],
                'started_at': row[5],
                'completed_at': row[6],
                'score': row[7],
                'max_score': row[8]
            })
        
        conn.close()
        return attempts

    def get_recent_completed_attempts(self, limit: int = 50, employee_id: int = None) -> List[Dict]:
        """Получить последние завершенные прохождения (для новостей)"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        if employee_id:
            # Для сотрудника - только его прохождения
            cursor.execute("""
                SELECT ta.id, ta.test_id, t.title, u.username, u.full_name,
                       ta.started_at, ta.completed_at, ta.score, ta.max_score
                FROM test_attempts ta
                INNER JOIN tests t ON ta.test_id = t.id
                INNER JOIN users u ON ta.employee_id = u.id
                WHERE ta.employee_id = ? AND ta.completed_at IS NOT NULL
                ORDER BY ta.completed_at DESC
                LIMIT ?
            """, (employee_id, limit))
        else:
            # Для руководителя - все прохождения
            cursor.execute("""
                SELECT ta.id, ta.test_id, t.title, u.username, u.full_name,
                       ta.started_at, ta.completed_at, ta.score, ta.max_score
                FROM test_attempts ta
                INNER JOIN tests t ON ta.test_id = t.id
                INNER JOIN users u ON ta.employee_id = u.id
                WHERE ta.completed_at IS NOT NULL
                ORDER BY ta.completed_at DESC
                LIMIT ?
            """, (limit,))

        attempts = []
        for row in cursor.fetchall():
            attempts.append({
                'id': row[0],
                'test_id': row[1],
                'test_title': row[2],
                'employee_username': row[3],
                'employee_full_name': row[4],
                'started_at': row[5],
                'completed_at': row[6],
                'score': row[7],
                'max_score': row[8]
            })

        conn.close()
        return attempts

    def get_confidence_metrics(self, attempt_id):
        cursor = self.db.get_connection().cursor()
        cursor.execute("""
            SELECT qa.question_id, qa.answer_data, q.question_text, qa.input_start_time, qa.input_end_time
            FROM question_answers qa
            LEFT JOIN questions q ON qa.question_id = q.id
            WHERE qa.attempt_id = ?
            ORDER BY qa.question_id
        """, (attempt_id,))

        rows = cursor.fetchall()
        if not rows:
            return {'FinalScore': 0.0}

        # вводное сообщение
        intro_row = next((r for r in rows if r['question_id'] == -1), None)
        if not intro_row:
            return {'FinalScore': 0.0}

        intro_text = intro_row['answer_data'] or ''
        intro_start = intro_row['input_start_time']
        intro_end = intro_row['input_end_time']

        if not intro_start or not intro_end:
            return {'FinalScore': 0.0}

        intro_time = max((datetime.fromisoformat(intro_end) - datetime.fromisoformat(intro_start)).total_seconds(), 1)
        intro_speed = (len(intro_text) / intro_time)  # символы в секунду
        print("it = ",intro_time)
        if intro_speed < 1:  # минимальная скорость для нормализации
            intro_speed = 1
        print("is = ",intro_speed)
        total_confidence = 0.0
        count_questions = 0

        for row in rows:
            qid = row['question_id']
            if qid == -1:
                continue

            answer_text = row['answer_data'] or ''
            question_text = row['question_text'] or ''
            start = row['input_start_time']
            end = row['input_end_time']
            if not start or not end:
                continue

            time_sec = max((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds(), 1)
            print("ts = ", time_sec)
            question_speed = ((len(answer_text) + len(question_text)) / time_sec)
            print("qs = ",question_speed)
            # Нормируем относительно вводного сообщения
            confidence = (question_speed / intro_speed)
            if confidence < 1.4:
                total_confidence += 1
            print("con = ",confidence)
            count_questions += 1

        final_score = (total_confidence / count_questions) if count_questions else 0.0
        return {'FinalScore': round(final_score, 1)}

