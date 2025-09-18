import pandas as pd
from typing import List, Dict, Any, Optional
import json
from pathlib import Path
import csv
from datetime import datetime

class DataIngestion:
    def __init__(self):
        self.supported_formats = ['csv', 'json', 'excel']

    def read_csv(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Read data from CSV file"""
        try:
            return pd.read_csv(file_path, **kwargs)
        except Exception as e:
            raise Exception(f"Error reading CSV file: {str(e)}")

    def read_json(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Read data from JSON file"""
        try:
            return pd.read_json(file_path, **kwargs)
        except Exception as e:
            raise Exception(f"Error reading JSON file: {str(e)}")

    def read_excel(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Read data from Excel file"""
        try:
            return pd.read_excel(file_path, **kwargs)
        except Exception as e:
            raise Exception(f"Error reading Excel file: {str(e)}")

    def validate_student_data(self, data: pd.DataFrame) -> bool:
        """Validate required fields in student data"""
        required_fields = ['student_id', 'name', 'grade']
        return all(field in data.columns for field in required_fields)

    def validate_performance_data(self, data: pd.DataFrame) -> bool:
        """Validate required fields in performance data"""
        required_fields = ['student_id', 'subject', 'score', 'date']
        return all(field in data.columns for field in required_fields)

    def validate_attendance_data(self, data: pd.DataFrame) -> bool:
        """Validate required fields in attendance data"""
        required_fields = ['student_id', 'date', 'status']
        return all(field in data.columns for field in required_fields)

    def standardize_date_format(self, data: pd.DataFrame, date_column: str) -> pd.DataFrame:
        """Standardize date format in the DataFrame"""
        try:
            data[date_column] = pd.to_datetime(data[date_column])
            return data
        except Exception as e:
            raise Exception(f"Error standardizing date format: {str(e)}")

    def load_data(self, file_path: str, data_type: str, **kwargs) -> pd.DataFrame:
        """
        Load data from file and validate according to data type
        data_type: One of 'student', 'performance', 'attendance'
        """
        file_extension = Path(file_path).suffix.lower()[1:]
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}")

        # Read data based on file format
        if file_extension == 'csv':
            data = self.read_csv(file_path, **kwargs)
        elif file_extension == 'json':
            data = self.read_json(file_path, **kwargs)
        elif file_extension == 'excel':
            data = self.read_excel(file_path, **kwargs)

        # Validate data based on type
        if data_type == 'student':
            if not self.validate_student_data(data):
                raise ValueError("Invalid student data format")
        elif data_type == 'performance':
            if not self.validate_performance_data(data):
                raise ValueError("Invalid performance data format")
            data = self.standardize_date_format(data, 'date')
        elif data_type == 'attendance':
            if not self.validate_attendance_data(data):
                raise ValueError("Invalid attendance data format")
            data = self.standardize_date_format(data, 'date')
        else:
            raise ValueError(f"Invalid data type: {data_type}")

        return data

    def save_processed_data(
        self,
        data: pd.DataFrame,
        output_path: str,
        format: str = 'csv'
    ) -> None:
        """Save processed data to file"""
        try:
            if format == 'csv':
                data.to_csv(output_path, index=False)
            elif format == 'json':
                data.to_json(output_path, orient='records')
            elif format == 'excel':
                data.to_excel(output_path, index=False)
            else:
                raise ValueError(f"Unsupported output format: {format}")
        except Exception as e:
            raise Exception(f"Error saving processed data: {str(e)}")

    def batch_process_files(
        self,
        input_dir: str,
        data_type: str,
        file_pattern: str = "*",
        recursive: bool = False
    ) -> Dict[str, pd.DataFrame]:
        """
        Process multiple files in a directory
        Returns a dictionary of DataFrames keyed by filename
        """
        results = {}
        input_path = Path(input_dir)
        
        if recursive:
            pattern = f"**/{file_pattern}"
        else:
            pattern = file_pattern

        for file_path in input_path.glob(pattern):
            if file_path.suffix[1:] in self.supported_formats:
                try:
                    df = self.load_data(str(file_path), data_type)
                    results[file_path.name] = df
                except Exception as e:
                    print(f"Error processing {file_path}: {str(e)}")
                    continue

        return results