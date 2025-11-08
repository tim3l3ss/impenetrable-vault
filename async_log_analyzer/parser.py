"""Парсер лог-файлов с генераторами и итераторами"""

import re
from typing import Iterator, Dict, Optional
from datetime import datetime
from exceptions import InvalidLogFormatError, FileReadError
from decorators import log_execution

class LogEntry:
    """Представляет одну запись лога"""

    def __init__(self, timestamp: str, level: str, message: str, raw_line: str):
        self.timestamp = timestamp
        self.level = level.upper()
        self.message = message
        self.raw_line = raw_line

    def __repr__(self):
        return f"LogEntry(level={self.level}, timestamp={self.timestamp})"

    def to_dict(self) -> Dict:
        return {
            'timestamp': self.timestamp,
            'level': self.level,
            'message': self.message
        }

class LogParser:
    """Парсер для лог-файлов с поддержкой нескольких форматов"""

    # Общие паттерны логов
    PATTERNS = [
        # Паттерн 1: [2024-01-15 10:30:45] ERROR: Something went wrong
        re.compile(r'\[(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\]\s+(ERROR|WARNING|INFO|DEBUG):\s+(.+)'),
        # Паттерн 2: 2024-01-15 10:30:45 ERROR Something went wrong
        re.compile(r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+(ERROR|WARNING|INFO|DEBUG)\s+(.+)'),
        # Паттерн 3: ERROR [2024-01-15 10:30:45] Something went wrong
        re.compile(r'(ERROR|WARNING|INFO|DEBUG)\s+\[(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\]\s+(.+)'),
    ]

    def __init__(self, strict_mode: bool = False):
        """
        Инициализация парсера

        Args:
            strict_mode: Если True, выбрасывает исключение при неверном формате
        """
        self.strict_mode = strict_mode

    def parse_line(self, line: str, line_number: int) -> Optional[LogEntry]:
        """
        Парсинг одной строки лога

        Args:
            line: Строка лога для парсинга
            line_number: Номер строки в файле

        Returns:
            Объект LogEntry или None если строка не соответствует паттерну
        """
        line = line.strip()
        if not line:
            return None

        for pattern in self.PATTERNS:
            match = pattern.match(line)
            if match:
                groups = match.groups()
                # Обработка разного порядка групп в паттернах
                if groups[0] in ['ERROR', 'WARNING', 'INFO', 'DEBUG']:
                    level, timestamp, message = groups
                else:
                    timestamp, level, message = groups

                return LogEntry(timestamp, level, message, line)

        # Если ни один паттерн не подошел
        if self.strict_mode:
            raise InvalidLogFormatError(line_number, line)

        return None

    @log_execution
    def read_log_file_sync(self, filename: str) -> Iterator[LogEntry]:
        """
        Синхронный генератор для чтения лог-файла построчно

        Args:
            filename: Путь к лог-файлу

        Yields:
            Объекты LogEntry
        """
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                for line_number, line in enumerate(file, start=1):
                    try:
                        entry = self.parse_line(line, line_number)
                        if entry:
                            yield entry
                    except InvalidLogFormatError as e:
                        if self.strict_mode:
                            raise
                        # Пропускаем неверные строки в нестрогом режиме
                        continue
        except FileNotFoundError as e:
            raise FileReadError(filename, e)
        except IOError as e:
            raise FileReadError(filename, e)

    def read_log_file_generator(self, filename: str, chunk_size: int = 1000) -> Iterator[LogEntry]:
        """
        Генератор, который читает лог-файл порциями для лучшей эффективности памяти

        Args:
            filename: Путь к лог-файлу
            chunk_size: Количество строк для обработки за раз

        Yields:
            Объекты LogEntry
        """
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                chunk = []
                line_number = 0

                for line in file:
                    line_number += 1
                    chunk.append((line_number, line))

                    if len(chunk) >= chunk_size:
                        yield from self._process_chunk(chunk)
                        chunk = []

                # Обработка оставшихся строк
                if chunk:
                    yield from self._process_chunk(chunk)

        except FileNotFoundError as e:
            raise FileReadError(filename, e)
        except IOError as e:
            raise FileReadError(filename, e)

    def _process_chunk(self, chunk: list) -> Iterator[LogEntry]:
        """Обработка порции строк"""
        for line_number, line in chunk:
            try:
                entry = self.parse_line(line, line_number)
                if entry:
                    yield entry
            except InvalidLogFormatError:
                if self.strict_mode:
                    raise
                continue
