"""Асинхронный анализатор логов со статистикой"""

import asyncio
import aiofiles
from collections import Counter, defaultdict
from typing import Dict, List, Optional
from datetime import datetime
from decorators import async_log_execution, async_measure_time
from parser import LogParser, LogEntry
from exceptions import FileReadError

class LogAnalyzer:
    """Асинхронный анализатор логов"""

    def __init__(self, parser: LogParser):
        self.parser = parser
        self.stats = {
            'total_lines': 0,
            'parsed_lines': 0,
            'level_counts': Counter(),
            'errors': [],
            'warnings': [],
            'start_time': None,
            'end_time': None
        }
        self.running = False

    def reset_stats(self):
        """Сброс статистики"""
        self.stats = {
            'total_lines': 0,
            'parsed_lines': 0,
            'level_counts': Counter(),
            'errors': [],
            'warnings': [],
            'start_time': None,
            'end_time': None
        }

    def update_stats(self, entry: LogEntry):
        """Обновление статистики новой записью лога"""
        self.stats['parsed_lines'] += 1
        self.stats['level_counts'][entry.level] += 1

        if entry.level == 'ERROR':
            self.stats['errors'].append(entry.to_dict())
        elif entry.level == 'WARNING':
            self.stats['warnings'].append(entry.to_dict())

    def get_stats_summary(self) -> Dict:
        """Получение сводки статистики"""
        return {
            'total_lines': self.stats['total_lines'],
            'parsed_lines': self.stats['parsed_lines'],
            'level_counts': dict(self.stats['level_counts']),
            'error_count': len(self.stats['errors']),
            'warning_count': len(self.stats['warnings']),
            'info_count': self.stats['level_counts'].get('INFO', 0),
            'debug_count': self.stats['level_counts'].get('DEBUG', 0)
        }

    def print_stats(self):
        """Вывод текущей статистики"""
        summary = self.get_stats_summary()
        print("\n" + "="*60)
        print("📊 СТАТИСТИКА АНАЛИЗА ЛОГОВ")
        print("="*60)
        print(f"Всего обработано строк: {summary['total_lines']}")
        print(f"Успешно распознано: {summary['parsed_lines']}")
        print(f"\nРаспределение по уровням:")
        print(f"  🔴 ERROR:   {summary['error_count']}")
        print(f"  🟡 WARNING: {summary['warning_count']}")
        print(f"  🔵 INFO:    {summary['info_count']}")
        print(f"  ⚪ DEBUG:   {summary['debug_count']}")
        print("="*60 + "\n")

    @async_measure_time
    @async_log_execution
    async def read_log_async(self, filename: str) -> List[LogEntry]:
        """
        Асинхронное чтение и парсинг лог-файла

        Args:
            filename: Путь к лог-файлу

        Returns:
            Список объектов LogEntry
        """
        entries = []
        try:
            async with aiofiles.open(filename, 'r', encoding='utf-8') as file:
                line_number = 0
                async for line in file:
                    line_number += 1
                    self.stats['total_lines'] += 1

                    # Парсинг строки (синхронная операция, но быстрая)
                    entry = self.parser.parse_line(line, line_number)
                    if entry:
                        entries.append(entry)
                        self.update_stats(entry)

                    # Периодическая передача управления
                    if line_number % 100 == 0:
                        await asyncio.sleep(0)

        except FileNotFoundError as e:
            raise FileReadError(filename, e)
        except IOError as e:
            raise FileReadError(filename, e)

        return entries

    async def monitor_log_file(self, filename: str, interval: int = 5):
        """
        Мониторинг лог-файла и периодический вывод статистики

        Args:
            filename: Путь к лог-файлу
            interval: Интервал в секундах для вывода статистики
        """
        self.running = True
        self.stats['start_time'] = datetime.now()

        # Создание задач
        read_task = asyncio.create_task(self.read_log_async(filename))
        stats_task = asyncio.create_task(self._periodic_stats_printer(interval))

        # Ожидание завершения чтения
        await read_task

        # Остановка вывода статистики
        self.running = False
        await stats_task

        self.stats['end_time'] = datetime.now()

        # Вывод финальной статистики
        print("\n🏁 ФИНАЛЬНАЯ СТАТИСТИКА:")
        self.print_stats()

        if self.stats['errors']:
            print(f"\n🔴 Последние ошибки (последние 5):")
            for error in self.stats['errors'][-5:]:
                print(f"  [{error['timestamp']}] {error['message'][:80]}")

    async def _periodic_stats_printer(self, interval: int):
        """Периодический вывод статистики"""
        while self.running:
            await asyncio.sleep(interval)
            if self.running:
                print(f"\n⏱️  Обновление статистики (каждые {interval}с):")
                self.print_stats()

    @async_measure_time
    async def analyze_multiple_files(self, filenames: List[str]) -> Dict:
        """
        Анализ нескольких лог-файлов одновременно

        Args:
            filenames: Список путей к лог-файлам

        Returns:
            Объединенная статистика
        """
        tasks = [self.read_log_async(filename) for filename in filenames]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Обработка результатов
        all_entries = []
        for result in results:
            if isinstance(result, Exception):
                print(f"Ошибка обработки файла: {result}")
            else:
                all_entries.extend(result)

        return self.get_stats_summary()
