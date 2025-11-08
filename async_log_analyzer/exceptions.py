"""Пользовательские исключения для Log Analyzer"""

class LogAnalyzerError(Exception):
    """Базовое исключение для Log Analyzer"""
    pass

class InvalidLogFormatError(LogAnalyzerError):
    """Возникает когда формат лога неверный"""
    def __init__(self, line_number, line_content):
        self.line_number = line_number
        self.line_content = line_content
        super().__init__(f"Неверный формат лога на строке {line_number}: {line_content[:50]}")

class FileReadError(LogAnalyzerError):
    """Возникает когда файл не может быть прочитан"""
    def __init__(self, filename, original_error):
        self.filename = filename
        self.original_error = original_error
        super().__init__(f"Невозможно прочитать файл {filename}: {original_error}")
