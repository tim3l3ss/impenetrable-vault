"""Декораторы для логирования и измерения производительности"""

import time
import functools
import logging
from typing import Callable, Any

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def log_execution(func: Callable) -> Callable:
    """Декоратор для логирования выполнения функции"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(f"Выполнение {func.__name__}")
        try:
            result = func(*args, **kwargs)
            logger.info(f"Успешно завершено {func.__name__}")
            return result
        except Exception as e:
            logger.error(f"Ошибка в {func.__name__}: {e}")
            raise
    return wrapper

def async_log_execution(func: Callable) -> Callable:
    """Декоратор для логирования выполнения асинхронной функции"""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        logger.info(f"Выполнение асинхронной {func.__name__}")
        try:
            result = await func(*args, **kwargs)
            logger.info(f"Успешно завершено асинхронную {func.__name__}")
            return result
        except Exception as e:
            logger.error(f"Ошибка в асинхронной {func.__name__}: {e}")
            raise
    return wrapper

def measure_time(func: Callable) -> Callable:
    """Декоратор для измерения времени выполнения"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.info(f"{func.__name__} выполнена за {execution_time:.4f} секунд")
        return result
    return wrapper

def async_measure_time(func: Callable) -> Callable:
    """Декоратор для измерения времени выполнения асинхронной функции"""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.info(f"Асинхронная {func.__name__} выполнена за {execution_time:.4f} секунд")
        return result
    return wrapper
