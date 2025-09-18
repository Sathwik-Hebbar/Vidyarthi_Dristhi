import pandas as pd
from typing import List, Dict, Any
import numpy as np
from pathlib import Path

class DataProcessor:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data = None
        self.create_data_directory()
        
    def create_data_directory(self):
        """Create the data directory if it doesn't exist"""
        if not self.data_dir.exists():
            self.data_dir.mkdir(parents=True, exist_ok=True)

    def load_data(self, data: List[Dict[str, Any]]) -> None:
        """Load data into pandas DataFrame"""
        self.data = pd.DataFrame(data)

    def clean_attendance_data(self) -> pd.DataFrame:
        """Clean and preprocess attendance data"""
        if self.data is None:
            raise ValueError("No data loaded")

        # Convert date strings to datetime
        if 'date' in self.data.columns:
            self.data['date'] = pd.to_datetime(self.data['date'])

        # Fill missing values in status
        if 'status' in self.data.columns:
            self.data['status'] = self.data['status'].fillna('absent')

        # Create attendance flag
        if 'status' in self.data.columns:
            self.data['is_present'] = (self.data['status'] == 'present').astype(int)

        return self.data

    def clean_performance_data(self) -> pd.DataFrame:
        """Clean and preprocess performance data"""
        if self.data is None:
            raise ValueError("No data loaded")

        # Convert date strings to datetime
        if 'date' in self.data.columns:
            self.data['date'] = pd.to_datetime(self.data['date'])

        # Handle missing scores
        if 'score' in self.data.columns:
            self.data['score'] = self.data['score'].fillna(self.data['score'].mean())

        # Normalize scores to 0-100 range
        if 'score' in self.data.columns:
            self.data['score'] = self.data['score'].clip(0, 100)

        return self.data

    def calculate_student_metrics(self, student_id: int) -> Dict[str, Any]:
        """Calculate key metrics for a student"""
        if self.data is None:
            raise ValueError("No data loaded")

        student_data = self.data[self.data['student_id'] == student_id]

        metrics = {
            'total_classes': len(student_data),
            'attendance_rate': None,
            'average_score': None,
            'performance_trend': None
        }

        if 'is_present' in student_data.columns:
            metrics['attendance_rate'] = student_data['is_present'].mean()

        if 'score' in student_data.columns:
            metrics['average_score'] = student_data['score'].mean()
            
            # Calculate performance trend using linear regression
            if len(student_data) > 1:
                scores = student_data['score'].values
                x = np.arange(len(scores))
                z = np.polyfit(x, scores, 1)
                metrics['performance_trend'] = z[0]  # Slope indicates trend

        return metrics

    def aggregate_class_performance(self) -> Dict[str, Any]:
        """Calculate aggregate performance metrics for the entire class"""
        if self.data is None:
            raise ValueError("No data loaded")

        metrics = {
            'class_average': None,
            'attendance_rate': None,
            'performance_distribution': None,
            'top_performers': None
        }

        if 'score' in self.data.columns:
            metrics['class_average'] = self.data['score'].mean()
            metrics['performance_distribution'] = {
                'min': self.data['score'].min(),
                'max': self.data['score'].max(),
                'median': self.data['score'].median(),
                'std': self.data['score'].std()
            }

        if 'is_present' in self.data.columns:
            metrics['attendance_rate'] = self.data['is_present'].mean()

        if 'student_id' in self.data.columns and 'score' in self.data.columns:
            top_students = (self.data.groupby('student_id')['score']
                          .mean()
                          .sort_values(ascending=False)
                          .head(5)
                          .to_dict())
            metrics['top_performers'] = top_students

        return metrics