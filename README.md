# Vidyarthi Dristhi

Vidyarthi Dristhi is a comprehensive predictive analytics platform that transforms educational data into actionable intelligence. The platform correlates topic-specific performance with attendance patterns, predicts future academic outcomes, and provides personalized recommendations for students and teachers.

## Features

- Educational data processing and analysis
- Performance-attendance correlation analysis
- Predictive modeling for academic outcomes
- Personalized recommendations
- Interactive Streamlit dashboard
- CSV-based data storage

## Project Structure

```
vidyarthi_dristhi/
├── backend/
│   └── app/
│       └── analytics/
│           ├── data_ingestion.py
│           ├── data_processor.py
│           └── predictor.py
├── frontend/
│   └── app.py
├── data/
│   ├── students.csv
│   ├── attendance.csv
│   └── performance.csv
└── requirements.txt
```

## Setup Instructions

1. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the Streamlit application:
```bash
cd frontend
streamlit run app.py
```

## Data Format

### students.csv
- student_id: Unique identifier for each student
- name: Student's name
- grade: Student's grade/class

### attendance.csv
- student_id: Student identifier
- date: Date of attendance
- status: present/absent

### performance.csv
- student_id: Student identifier
- subject: Subject name
- topic: Topic name
- score: Performance score (0-100)
- date: Date of assessment

## Development

- Frontend: Streamlit
- Data Storage: CSV files
- Analytics: Pandas, NumPy
- ML Framework: Scikit-learn, TensorFlow
- Visualization: Plotly

## Testing

```bash
pytest
```

## License

MIT