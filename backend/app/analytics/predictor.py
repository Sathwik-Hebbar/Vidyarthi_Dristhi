import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from typing import List, Dict, Any

class PerformanceAnalyzer:
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.is_trained = False
        self.feature_importance = None

    def analyze_performance_attendance_correlation(
        self,
        performance_data: List[Dict[str, Any]],
        attendance_data: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """
        Analyze correlation between performance and attendance
        """
        # Convert to pandas DataFrames
        perf_df = pd.DataFrame(performance_data)
        att_df = pd.DataFrame(attendance_data)
        
        # Calculate attendance percentage
        attendance_rate = att_df.groupby('student_id')['status'].apply(
            lambda x: (x == 'present').mean()
        )
        
        # Calculate average performance
        performance_avg = perf_df.groupby('student_id')['score'].mean()
        
        # Calculate correlation
        correlation = attendance_rate.corr(performance_avg)
        
        return {
            "correlation_coefficient": correlation,
            "attendance_impact": correlation * 100  # Impact percentage
        }

    def train_prediction_model(
        self,
        historical_data: List[Dict[str, Any]]
    ) -> None:
        """
        Train the prediction model using historical data
        """
        if not historical_data:
            raise ValueError("No historical data provided for training")
            
        df = pd.DataFrame(historical_data)
        
        # Validate required columns
        required_columns = ['attendance_rate', 'previous_scores', 'final_score']
        if not all(col in df.columns for col in required_columns):
            raise ValueError(f"Missing required columns. Required: {required_columns}")
        
        # Prepare features and target
        X = df[['attendance_rate', 'previous_scores']]
        y = df['final_score']
        
        # Handle any missing values
        X = X.fillna(X.mean())
        y = y.fillna(y.mean())
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train model
        self.model.fit(X_train, y_train)
        self.is_trained = True
        
        # Store feature importance
        self.feature_importance = dict(zip(
            ['attendance_rate', 'previous_scores'],
            self.model.feature_importances_
        ))

    def predict_outcome(
        self,
        student_data: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Predict student's future performance
        """
        if not self.is_trained:
            raise Exception("Model needs to be trained first")
            
        # Validate input data
        required_features = ['attendance_rate', 'previous_scores']
        if not all(feature in student_data for feature in required_features):
            raise ValueError(f"Missing required features. Required: {required_features}")
            
        # Prepare features
        features = np.array([
            student_data['attendance_rate'],
            student_data['previous_scores']
        ]).reshape(1, -1)
        
        # Make prediction
        prediction = self.model.predict(features)[0]
        
        # Calculate prediction interval (approximate)
        predictions = []
        for _ in range(100):
            # Use different trees in the forest
            tree_idx = np.random.randint(0, self.model.n_estimators)
            tree_pred = self.model.estimators_[tree_idx].predict(features)[0]
            predictions.append(tree_pred)
            
        confidence_interval = np.percentile(predictions, [2.5, 97.5])
        std_dev = np.std(predictions)
        
        # Calculate confidence based on the spread of predictions
        # Using the coefficient of variation (CV) to get a confidence measure
        mean_prediction = np.mean(predictions)
        confidence = max(0, min(1, 1 - (std_dev / (mean_prediction + 1e-10))))  # Avoid division by zero
        
        return {
            "predicted_score": prediction,
            "confidence": confidence,
            "lower_bound": confidence_interval[0],
            "upper_bound": confidence_interval[1],
            "std_dev": std_dev,
            "feature_importance": self.feature_importance
        }

    def generate_recommendations(
        self,
        student_data: Dict[str, Any],
        prediction_results: Dict[str, float]
    ) -> List[str]:
        """
        Generate personalized recommendations based on analysis
        """
        recommendations = []
        
        # Attendance-based recommendations
        if student_data['attendance_rate'] < 0.8:
            recommendations.append(
                "Improve attendance to boost performance potential"
            )
        
        # Performance-based recommendations
        if prediction_results['predicted_score'] < 70:
            recommendations.append(
                "Consider additional practice in challenging topics"
            )
            if student_data['previous_scores'] < 65:
                recommendations.append(
                    "Schedule one-on-one sessions with teacher"
                )
        
        return recommendations