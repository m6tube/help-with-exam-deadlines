import pandas as pd
import io
from typing import List
from .base_parser import BaseParser
from models.schedule import Exam

class ExcelParser(BaseParser):
    def parse(self, file_content: bytes) -> List[Exam]:
        """Парсит Excel файл по строкам"""
        excel_data = io.BytesIO(file_content)
        excel_file = pd.ExcelFile(excel_data)
        all_exams = []
        
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(excel_data, sheet_name=sheet_name)
            text_data = self._dataframe_to_text_by_rows(df)
            
            if text_data.strip():
                parsed_exams = self.parse_table_structure(text_data)
                all_exams.extend(parsed_exams)
        
        return all_exams

    def _dataframe_to_text_by_rows(self, df: pd.DataFrame) -> str:
        """Конвертирует DataFrame в текст по строкам"""
        text_data = ""
        for idx, row in df.iterrows():
            # Объединяем все ячейки строки через пробел
            row_text = " ".join([str(cell) for cell in row.values if pd.notna(cell) and str(cell).strip() != ''])
            if row_text.strip():
                text_data += row_text + "\n"
        return text_data