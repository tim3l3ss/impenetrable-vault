"""Сравнение производительности: Sync vs Threading vs Asyncio"""

import time
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from typing import List, Dict
import threading
from parser import LogParser
from analyzer import LogAnalyzer
from decorators import measure_time, log_execution

class PerformanceComparator:
    """Сравнение различных методов выполнения"""

    def __init__(self):
        self.results = {}

    @measure_time
    @log_execution
    def synchronous_processing(self, filename: str) -> Dict:
        """
        Синхронная обработка логов

        Args:
            filename: Путь к лог-файлу

        Returns:
            Словарь со статистикой
        """
        parser = LogParser()
        analyzer = LogAnalyzer(parser)

        start_time = time.time()

        # Синхронная обработка файла
        for entry in parser.read_log_file_sync(filename):
            analyzer.update_stats(entry)
            analyzer.stats['total_lines'] += 1

        end_time = time.time()

        stats = analyzer.get_stats_summary()
        stats['execution_time'] = end_time - start_time
        stats['method'] = 'Синхронный'

        return stats

    @measure_time
    @log_execution
    def threaded_processing(self, filename: str, num_threads: int = 4) -> Dict:
        """
        Многопоточная обработка логов

        Args:
            filename: Путь к лог-файлу
            num_threads: Количество потоков для использования

        Returns:
            Словарь со статистикой
        """
        parser = LogParser()
        analyzer = LogAnalyzer(parser)
        lock = threading.Lock()

        start_time = time.time()

        # Сначала читаем все строки
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        def process_chunk(chunk_lines):
            """Обработка порции строк"""
            local_stats = {
                'parsed': 0,
                'levels': {}
            }

            for line_num, line in chunk_lines:
                entry = parser.parse_line(line, line_num)
                if entry:
                    local_stats['parsed'] += 1
                    local_stats['levels'][entry.level] = \
                        local_stats['levels'].get(entry.level, 0) + 1

            return local_stats

        # Разделение строк на порции
        chunk_size = len(lines) // num_threads
        chunks = []
        for i in range(num_threads):
            start_idx = i * chunk_size
            end_idx = start_idx + chunk_size if i < num_threads - 1 else len(lines)
            chunk = [(idx + 1, lines[idx]) for idx in range(start_idx, end_idx)]
            chunks.append(chunk)

        # Параллельная обработка порций
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            results = list(executor.map(process_chunk, chunks))

        # Объединение результатов
        total_parsed = 0
        level_counts = {}
        for result in results:
            total_parsed += result['parsed']
            for level, count in result['levels'].items():
                level_counts[level] = level_counts.get(level, 0) + count

        end_time = time.time()

        stats = {
            'total_lines': len(lines),
            'parsed_lines': total_parsed,
            'level_counts': level_counts,
            'error_count': level_counts.get('ERROR', 0),
            'warning_count': level_counts.get('WARNING', 0),
            'info_count': level_counts.get('INFO', 0),
            'debug_count': level_counts.get('DEBUG', 0),
            'execution_time': end_time - start_time,
            'method': f'Многопоточный ({num_threads} потоков)'
        }

        return stats

    @measure_time
    @log_execution
    def async_processing(self, filename: str) -> Dict:
        """
        Асинхронная обработка логов

        Args:
            filename: Путь к лог-файлу

        Returns:
            Словарь со статистикой
        """
        parser = LogParser()
        analyzer = LogAnalyzer(parser)

        start_time = time.time()

        # Запуск асинхронной обработки
        asyncio.run(analyzer.read_log_async(filename))

        end_time = time.time()

        stats = analyzer.get_stats_summary()
        stats['execution_time'] = end_time - start_time
        stats['method'] = 'Асинхронный'

        return stats

    def compare_all_methods(self, filename: str, num_threads: int = 4) -> Dict[str, Dict]:
        """
        Сравнение всех методов обработки

        Args:
            filename: Путь к лог-файлу
            num_threads: Количество потоков для многопоточной обработки

        Returns:
            Словарь с результатами для каждого метода
        """
        print("\n" + "="*70)
        print("🚀 СРАВНЕНИЕ ПРОИЗВОДИТЕЛЬНОСТИ")
        print("="*70)

        # Тест синхронного метода
        print("\n1️⃣  Тестирование синхронной обработки...")
        sync_result = self.synchronous_processing(filename)
        self.results['synchronous'] = sync_result

        # Тест многопоточного метода
        print("\n2️⃣  Тестирование многопоточной обработки...")
        thread_result = self.threaded_processing(filename, num_threads)
        self.results['threading'] = thread_result

        # Тест асинхронного метода
        print("\n3️⃣  Тестирование асинхронной обработки...")
        async_result = self.async_processing(filename)
        self.results['asyncio'] = async_result

        # Вывод сравнения
        self.print_comparison()

        return self.results

    def print_comparison(self):
        """Вывод таблицы сравнения"""
        print("\n" + "="*70)
        print("📊 РЕЗУЛЬТАТЫ СРАВНЕНИЯ")
        print("="*70)
        print(f"{'Метод':<30} {'Время (с)':<15} {'Строк/сек':<15} {'Ускорение':<10}")
        print("-"*70)

        base_time = self.results['synchronous']['execution_time']

        for method_key, result in self.results.items():
            method = result['method']
            exec_time = result['execution_time']
            lines_per_sec = result['total_lines'] / exec_time if exec_time > 0 else 0
            speedup = base_time / exec_time if exec_time > 0 else 0

            print(f"{method:<30} {exec_time:<15.4f} {lines_per_sec:<15.0f} {speedup:<10.2f}x")

        print("="*70)

        # Определение победителя
        fastest = min(self.results.items(), key=lambda x: x[1]['execution_time'])
        print(f"\n🏆 Самый быстрый метод: {fastest[1]['method']} "
              f"({fastest[1]['execution_time']:.4f}с)")
        print()
