"""Главная точка входа приложения"""

import asyncio
import sys
import argparse
from parser import LogParser
from analyzer import LogAnalyzer
from performance import PerformanceComparator
from log_generator import LogGenerator
from exceptions import LogAnalyzerError

def print_banner():
    """Вывод баннера приложения"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║        🔍 АСИНХРОННЫЙ АНАЛИЗАТОР ЛОГОВ 🔍                ║
    ║        Мониторинг и анализ логов в реальном времени      ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)

def generate_sample_logs(args):
    """Генерация примеров лог-файлов"""
    generator = LogGenerator()
    generator.generate_log_file(args.output, args.lines)

def analyze_logs(args):
    """Анализ лог-файла"""
    parser = LogParser(strict_mode=args.strict)
    analyzer = LogAnalyzer(parser)

    print(f"\n📂 Анализ лог-файла: {args.file}")

    try:
        if args.monitor:
            # Режим мониторинга с периодической статистикой
            asyncio.run(analyzer.monitor_log_file(args.file, args.interval))
        else:
            # Одиночный анализ
            asyncio.run(analyzer.read_log_async(args.file))
            analyzer.print_stats()

            # Показать последние ошибки
            if analyzer.stats['errors']:
                print(f"\n🔴 Последние ошибки (последние 10):")
                for error in analyzer.stats['errors'][-10:]:
                    print(f"  [{error['timestamp']}] {error['message'][:80]}")

    except LogAnalyzerError as e:
        print(f"\n❌ Ошибка: {e}")
        sys.exit(1)

def compare_performance(args):
    """Сравнение производительности различных методов"""
    comparator = PerformanceComparator()
    comparator.compare_all_methods(args.file, args.threads)

def analyze_multiple(args):
    """Анализ нескольких файлов одновременно"""
    parser = LogParser()
    analyzer = LogAnalyzer(parser)

    print(f"\n📂 Анализ {len(args.files)} файлов одновременно...")

    try:
        asyncio.run(analyzer.analyze_multiple_files(args.files))
        analyzer.print_stats()
    except LogAnalyzerError as e:
        print(f"\n❌ Ошибка: {e}")
        sys.exit(1)

def main():
    """Главная точка входа"""
    print_banner()

    parser = argparse.ArgumentParser(
        description='Асинхронный анализатор логов - мониторинг и анализ логов в реальном времени'
    )

    subparsers = parser.add_subparsers(dest='command', help='Доступные команды')

    # Команда генерации
    gen_parser = subparsers.add_parser('generate', help='Генерация примеров лог-файлов')
    gen_parser.add_argument('-o', '--output', default='sample.log', 
                           help='Имя выходного файла')
    gen_parser.add_argument('-l', '--lines', type=int, default=1000,
                           help='Количество строк для генерации')

    # Команда анализа
    analyze_parser = subparsers.add_parser('analyze', help='Анализ лог-файла')
    analyze_parser.add_argument('file', help='Лог-файл для анализа')
    analyze_parser.add_argument('-m', '--monitor', action='store_true',
                               help='Режим мониторинга с периодической статистикой')
    analyze_parser.add_argument('-i', '--interval', type=int, default=5,
                               help='Интервал обновления статистики (секунды)')
    analyze_parser.add_argument('-s', '--strict', action='store_true',
                               help='Строгий режим - ошибка при неверном формате')

    # Команда сравнения
    compare_parser = subparsers.add_parser('compare', 
                                          help='Сравнение производительности')
    compare_parser.add_argument('file', help='Лог-файл для анализа')
    compare_parser.add_argument('-t', '--threads', type=int, default=4,
                               help='Количество потоков для сравнения')

    # Команда для нескольких файлов
    multi_parser = subparsers.add_parser('multi', 
                                        help='Анализ нескольких файлов')
    multi_parser.add_argument('files', nargs='+', help='Лог-файлы для анализа')

    args = parser.parse_args()

    if args.command == 'generate':
        generate_sample_logs(args)
    elif args.command == 'analyze':
        analyze_logs(args)
    elif args.command == 'compare':
        compare_performance(args)
    elif args.command == 'multi':
        analyze_multiple(args)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
