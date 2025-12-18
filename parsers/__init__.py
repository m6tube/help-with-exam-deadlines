from .base_parser import BaseParser
from .excel_parser import ExcelParser
from .word_parser import WordParser

# Готовые экземпляры парсеров
excel_parser = ExcelParser()
word_parser = WordParser()

__all__ = [
    'BaseParser', 
    'ExcelParser', 
    'WordParser',
    'excel_parser',
    'word_parser'
]