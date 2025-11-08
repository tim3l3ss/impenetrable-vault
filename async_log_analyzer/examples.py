"""
Примеры использования асинхронного анализатора логов
Демонстрирует различные возможности и случаи использования
"""

import asyncio
from parser import LogParser, LogEntry
from analyzer import LogAnalyzer
from performance import PerformanceComparator
from log_generator import LogGenerator
from exceptions import InvalidLogFormatError, FileReadError

def example_1_basic_parsing():
    """Пример 1: Базовый парсинг логов"""
    print("\n" + "="*60)
    print("ПРИМЕР 1: Базовый парсинг логов")
    print("="*60)

    parser = LogParser()

    # Парсинг отдельных строк
    test_lines = [
        "[2024-01-15 10:30:45] ERROR: Ошибка подключения к базе данных",
        "2024-01-15 10:31:00 WARNING Обнаружено высокое использование памяти",
        "INFO [2024-01-15 10:31:15] Пользователь успешно вошел в систему"
    ]

    for i, line in enumerate(test_lines, 1):
        entry = parser.parse_line(line, i)
        if entry:
            print(f"✓ Распознано: {entry.level} - {entry.message[:50]}")

def example_2_async_analysis():
    """Пример 2: Асинхронный анализ"""
    print("\n" + "="*60)
    print("ПРИМЕР 2: Асинхронный анализ")
    print("="*60)

    async def run_async_analysis():
        parser = LogParser()
        analyzer = LogAnalyzer(parser)

        # Генерация тестового файла
        generator = LogGenerator()
        generator.generate_log_file('async_test.log', 500)

        # Асинхронный анализ
        await analyzer.read_log_async('async_test.log')

        print("\n✓ Асинхронный анализ завершен")
        analyzer.print_stats()

    asyncio.run(run_async_analysis())

def example_3_performance_comparison():
    """Пример 3: Сравнение производительности"""
    print("\n" + "="*60)
    print("ПРИМЕР 3: Сравнение производительности")
    print("="*60)

    # Генерация большого тестового файла
    generator = LogGenerator()
    generator.generate_log_file('perf_test.log', 5000)

    # Сравнение методов
    comparator = PerformanceComparator()
    results = comparator.compare_all_methods('perf_test.log', num_threads=4)

    print("\n✓ Сравнение производительности завершено")

def run_all_examples():
    """Запуск всех примеров"""
    print("\n" + "="*70)
    print("🚀 АСИНХРОННЫЙ АНАЛИЗАТОР ЛОГОВ - ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ")
    print("="*70)

    examples = [
        ("Базовый парсинг", example_1_basic_parsing),
        ("Асинхронный анализ", example_2_async_analysis),
        ("Сравнение производительности", example_3_performance_comparison),
    ]

    for i, (name, func) in enumerate(examples, 1):
        print(f"\n{'='*70}")
        print(f"Запуск примера {i}: {name}")
        print(f"{'='*70}")

        try:
            func()
            print(f"\n✅ Пример {i} успешно завершен!")
        except Exception as e:
            print(f"\n❌ Пример {i} завершился с ошибкой: {e}")

        if i < len(examples):
            input("\nНажмите Enter для продолжения к следующему примеру...")

    print("\n" + "="*70)
    print("🎉 Все примеры завершены!")
    print("="*70)

if __name__ == '__main__':
    run_all_examples()
