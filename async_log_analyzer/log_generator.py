"""Утилита для генерации примеров лог-файлов для тестирования"""

import random
from datetime import datetime, timedelta
from typing import List

class LogGenerator:
    """Генератор примеров лог-файлов"""

    LOG_LEVELS = ['ERROR', 'WARNING', 'INFO', 'DEBUG']

    ERROR_MESSAGES = [
        "Ошибка подключения к базе данных",
        "Исключение нулевого указателя в модуле X",
        "Не удалось аутентифицировать пользователя",
        "Таймаут при подключении к API",
        "Файл не найден: config.json",
        "Ошибка выделения памяти",
        "Неверный формат JSON в запросе",
        "Доступ запрещен к ресурсу",
    ]

    WARNING_MESSAGES = [
        "Обнаружено высокое использование памяти",
        "Вызвана устаревшая функция",
        "Медленное время выполнения запроса",
        "Процент промахов кэша выше порога",
        "SSL сертификат скоро истечет",
        "Заканчивается место на диске",
        "Попытка повтора 3 из 5",
        "Значение конфигурации не установлено, используется по умолчанию",
    ]

    INFO_MESSAGES = [
        "Приложение успешно запущено",
        "Пользователь вошел в систему",
        "Запрос обработан успешно",
        "Кэш обновлен",
        "Резервное копирование завершено",
        "Конфигурация перезагружена",
        "Проверка работоспособности пройдена",
        "Задача запланирована",
    ]

    DEBUG_MESSAGES = [
        "Вход в функцию processRequest()",
        "Значение переменной: x=42",
        "Запрос выполнен за 0.05с",
        "Попадание в кэш для ключа: user_123",
        "Размер ответа: 1024 байт",
        "Размер пула потоков: 10",
        "Состояние пула соединений: 5/10 активных",
        "Сборка мусора завершена",
    ]

    def __init__(self, start_time: datetime = None):
        self.current_time = start_time or datetime.now()

    def generate_log_line(self, level: str = None) -> str:
        """Генерация одной строки лога"""
        if level is None:
            # Весовое распределение: больше INFO, меньше ERROR
            level = random.choices(
                self.LOG_LEVELS,
                weights=[10, 20, 50, 20],  # ERROR, WARNING, INFO, DEBUG
                k=1
            )[0]

        # Выбор сообщения в зависимости от уровня
        if level == 'ERROR':
            message = random.choice(self.ERROR_MESSAGES)
        elif level == 'WARNING':
            message = random.choice(self.WARNING_MESSAGES)
        elif level == 'INFO':
            message = random.choice(self.INFO_MESSAGES)
        else:  # DEBUG
            message = random.choice(self.DEBUG_MESSAGES)

        # Форматирование временной метки
        timestamp = self.current_time.strftime('%Y-%m-%d %H:%M:%S')

        # Увеличение времени на случайное количество секунд (1-10)
        self.current_time += timedelta(seconds=random.randint(1, 10))

        # Возврат отформатированной строки лога
        return f"[{timestamp}] {level}: {message}\n"

    def generate_log_file(self, filename: str, num_lines: int = 1000):
        """
        Генерация лог-файла с указанным количеством строк

        Args:
            filename: Имя выходного файла
            num_lines: Количество строк лога для генерации
        """
        print(f"📝 Генерация лог-файла: {filename} с {num_lines} строками...")

        with open(filename, 'w', encoding='utf-8') as f:
            for _ in range(num_lines):
                f.write(self.generate_log_line())

        print(f"✅ Лог-файл успешно сгенерирован!")

    def generate_multiple_files(self, base_name: str, num_files: int, 
                               lines_per_file: int = 1000) -> List[str]:
        """
        Генерация нескольких лог-файлов

        Args:
            base_name: Базовое имя для файлов
            num_files: Количество файлов для генерации
            lines_per_file: Строк на файл

        Returns:
            Список сгенерированных имен файлов
        """
        filenames = []
        for i in range(num_files):
            filename = f"{base_name}_{i+1}.log"
            self.generate_log_file(filename, lines_per_file)
            filenames.append(filename)

        return filenames
