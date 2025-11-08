"""
Асинхронный анализатор логов
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Мощная утилита для асинхронного мониторинга и анализа логов.

Возможности:
- Асинхронная обработка лог-файлов
- Мониторинг в реальном времени с периодической статистикой
- Поддержка нескольких форматов логов
- Сравнение производительности (sync vs threading vs asyncio)
- Одновременный анализ нескольких файлов

Базовое использование:
    >>> from parser import LogParser
    >>> from analyzer import LogAnalyzer
    >>> 
    >>> parser = LogParser()
    >>> analyzer = LogAnalyzer(parser)
    >>> await analyzer.read_log_async('app.log')
    >>> analyzer.print_stats()

:copyright: (c) 2025
:license: MIT
"""

__version__ = '1.0.0'
__author__ = 'Your Name'

from .parser import LogParser, LogEntry
from .analyzer import LogAnalyzer
from .performance import PerformanceComparator
from .log_generator import LogGenerator
from .exceptions import (
    LogAnalyzerError,
    InvalidLogFormatError,
    FileReadError
)

__all__ = [
    'LogParser',
    'LogEntry',
    'LogAnalyzer',
    'PerformanceComparator',
    'LogGenerator',
    'LogAnalyzerError',
    'InvalidLogFormatError',
    'FileReadError',
]
