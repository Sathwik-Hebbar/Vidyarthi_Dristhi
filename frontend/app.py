import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys
import os
import importlib.util

def import_module_from_path(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# Import backend modules
current_dir = Path(__file__).resolve().parent
backend_dir = current_dir.parent / 'backend' / 'app' / 'analytics'

# Import the modules directly from their files
data_processor = import_module_from_path(
    "data_processor",
    str(backend_dir / "data_processor.py")
)
data_ingestion = import_module_from_path(
    "data_ingestion",
    str(backend_dir / "data_ingestion.py")
)
predictor = import_module_from_path(
    "predictor",
    str(backend_dir / "predictor.py")
)

# Get the classes from the modules
DataProcessor = data_processor.DataProcessor
DataIngestion = data_ingestion.DataIngestion
PerformanceAnalyzer = predictor.PerformanceAnalyzer

# Initialize components
try:
    # Create data directory if it doesn't exist
    data_dir = Path("data")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    data_processor = DataProcessor(str(data_dir))
    data_ingestion = DataIngestion()
    performance_analyzer = PerformanceAnalyzer()
except Exception as e:
    st.error(f"Error initializing components: {str(e)}")

def load_data():
    """Load data from CSV files"""
    data_path = Path("data")
    
    # Initialize empty DataFrames
    students_df = pd.DataFrame()
    attendance_df = pd.DataFrame()
    performance_df = pd.DataFrame()
    
    # Try to load each file
    try:
        if (data_path / "students.csv").exists():
            students_df = pd.read_csv(data_path / "students.csv")
            
        if (data_path / "attendance.csv").exists():
            attendance_df = pd.read_csv(data_path / "attendance.csv")
            # Convert date column
            attendance_df['date'] = pd.to_datetime(attendance_df['date'])
            
        if (data_path / "performance.csv").exists():
            performance_df = pd.read_csv(data_path / "performance.csv")
            # Convert date column
            performance_df['date'] = pd.to_datetime(performance_df['date'])
            
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
    
    return students_df, attendance_df, performance_df

def check_password(username, password, role):
    """Check if username and password are correct for the given role."""
    # In a real application, this should check against a secure database
    # For demo purposes, we'll use simple hardcoded credentials
    if role == "Teacher":
        return username == "teacher" and password == "teacher123"
    else:  # Student/Parent
        # For demo, any student ID as username and "student123" as password
        return password == "student123"

def login_page():
    """Display login page and handle authentication."""
    st.title("Vidyarthi Dristhi - Educational Analytics Platform")
    
    # Center the login form using columns
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Login")
        
        # Role selection
        role = st.radio("Select Role", ["Teacher", "Student/Parent"])
        
        # Username/ID input
        if role == "Teacher":
            username = st.text_input("Username")
            st.caption("Demo username: teacher")
        else:
            username = st.text_input("Student ID")
            st.caption("Enter your Student ID")
            
        # Password input
        password = st.text_input("Password", type="password")
        if role == "Teacher":
            st.caption("Demo password: teacher123")
        else:
            st.caption("Demo password: student123")
        
        # Login button
        if st.button("Login"):
            if check_password(username, password, role):
                st.session_state["authenticated"] = True
                st.session_state["role"] = role
                st.session_state["username"] = username
                st.rerun()
            else:
                st.error("Invalid credentials. Please try again.")

def main():
    # Initialize session state
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
        st.session_state["role"] = None
        st.session_state["username"] = None

    # Show login page if not authenticated
    if not st.session_state["authenticated"]:
        login_page()
        return

    st.title("Vidyarthi Dristhi - Educational Analytics Platform")
    
    # Add logout button in sidebar
    if st.sidebar.button("Logout"):
        st.session_state["authenticated"] = False
        st.session_state["role"] = None
        st.session_state["username"] = None
        st.rerun()
        return
    
    # Display current user info in sidebar
    st.sidebar.info(f"Logged in as: {st.session_state['role']}")
    if st.session_state["role"] == "Student/Parent":
        st.sidebar.info(f"Student ID: {st.session_state['username']}")
    
    # Load data first
    students_df, attendance_df, performance_df = load_data()
    
    # Load data into processor if available
    if not performance_df.empty:
        data_processor.load_data(performance_df.to_dict('records'))
    
    # Sidebar navigation - different options for Teacher and Parent
    if st.session_state["role"] == "Teacher":
        page = st.sidebar.selectbox(
            "Select Page",
            ["Dashboard", "Data Upload", "Student Analysis", "Class Analysis", "Predictions"]
        )
    else:  # Parent mode
        page = st.sidebar.selectbox(
            "Select Page",
            ["Dashboard", "Student Analysis", "Predictions"]
        )

    if page == "Dashboard":
        st.header("Overview Dashboard")
        
        # Display data loading status
        st.subheader("Data Status")
        status_col1, status_col2, status_col3 = st.columns(3)
        with status_col1:
            if not students_df.empty:
                st.success("✅ Students data loaded")
            else:
                st.warning("⚠️ No students data found")
        with status_col2:
            if not attendance_df.empty:
                st.success("✅ Attendance data loaded")
            else:
                st.warning("⚠️ No attendance data found")
        with status_col3:
            if not performance_df.empty:
                st.success("✅ Performance data loaded")
            else:
                st.warning("⚠️ No performance data found")
        
        st.markdown("---")  # Add a separator
        
        # Display key metrics
        st.subheader("Key Metrics")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Students", len(students_df) if not students_df.empty else 0)
        with col2:
            attendance_rate = attendance_df['status'].eq('present').mean() if not attendance_df.empty else 0
            st.metric("Average Attendance", f"{attendance_rate:.2%}")
        with col3:
            avg_score = performance_df['score'].mean() if not performance_df.empty else 0
            st.metric("Average Performance", f"{avg_score:.2f}")

        # Performance Distribution
        if not performance_df.empty:
            st.subheader("Performance Distribution")
            fig = px.histogram(performance_df, x="score", nbins=20)
            st.plotly_chart(fig)

    elif page == "Data Upload":
        st.header("Upload Data")
        
        data_type = st.selectbox(
            "Select Data Type",
            ["students", "attendance", "performance"]
        )
        
        uploaded_file = st.file_uploader("Upload CSV file", type="csv")
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.write("Preview of uploaded data:")
                st.write(df.head())
                
                if st.button("Save Data"):
                    df.to_csv(f"data/{data_type}.csv", index=False)
                    st.success(f"{data_type.title()} data saved successfully!")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    elif page == "Student Analysis":
        st.header("Student Analysis")
        students_df, attendance_df, performance_df = load_data()
        
        if not students_df.empty:
            if st.session_state["role"] == "Teacher":
                student_id = st.selectbox(
                    "Select Student",
                    students_df['student_id'].unique()
                )
            else:  # Parent mode
                # Only show the student associated with the parent
                student_id = st.session_state["username"]
                # Convert the student_id to the same type as in the database
                try:
                    # If student IDs are stored as integers
                    if pd.api.types.is_integer_dtype(students_df['student_id']):
                        student_id = int(student_id)
                    # If they're stored as strings
                    elif pd.api.types.is_string_dtype(students_df['student_id']):
                        student_id = str(student_id)
                        
                    if student_id not in students_df['student_id'].values:
                        st.error(f"Student ID '{student_id}' not found in the database.")
                        st.write("Available student IDs:", students_df['student_id'].tolist())  # Debug info
                        return
                except ValueError:
                    st.error("Invalid Student ID format. Please check your ID and try again.")
                    return
            
            # Show student details
            student_data = students_df[students_df['student_id'] == student_id].iloc[0]
            st.subheader(f"Student: {student_data['name']}")
            
            # Performance over time
            if not performance_df.empty:
                student_perf = performance_df[performance_df['student_id'] == student_id]
                fig = px.line(student_perf, x='date', y='score', title="Performance Trend")
                st.plotly_chart(fig)

    elif page == "Class Analysis":
        st.header("Class Analysis")
        
        if performance_df.empty:
            st.warning("No performance data available. Please upload performance data first.")
        else:
            try:
                st.subheader("Class Performance Metrics")
                metrics = data_processor.aggregate_class_performance()
                
                # Display metrics in a more organized way
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Class Average", f"{metrics['class_average']:.2f}")
                    if metrics['attendance_rate']:
                        st.metric("Attendance Rate", f"{metrics['attendance_rate']:.2%}")
                with col2:
                    if metrics['performance_distribution']:
                        st.metric("Highest Score", f"{metrics['performance_distribution']['max']:.2f}")
                        st.metric("Median Score", f"{metrics['performance_distribution']['median']:.2f}")
                
                # Subject-wise performance
                if 'subject' in performance_df.columns:
                    st.subheader("Subject-wise Performance Distribution")
                    fig = px.box(performance_df, x='subject', y='score', 
                               title="Score Distribution by Subject",
                               labels={'score': 'Score', 'subject': 'Subject'})
                    st.plotly_chart(fig)
                
                # Top performers and At Risk Students
                if metrics.get('top_performers'):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("Top Performers")
                        top_performers_df = pd.DataFrame(
                            list(metrics['top_performers'].items()),
                            columns=['Student ID', 'Average Score']
                        ).merge(students_df[['student_id', 'name']], left_on='Student ID', right_on='student_id')
                        st.dataframe(top_performers_df[['Student ID', 'name', 'Average Score']])
                    
                    with col2:
                        st.subheader("At Risk Students")
                        # Calculate metrics for each student
                        student_metrics = []
                        for student_id in students_df['student_id']:
                            student_perf = performance_df[performance_df['student_id'] == student_id]
                            student_att = attendance_df[attendance_df['student_id'] == student_id]
                            
                            if not student_perf.empty and not student_att.empty:
                                avg_score = student_perf['score'].mean()
                                att_rate = student_att['status'].eq('present').mean()
                                trend = student_perf.sort_values('date')['score'].tolist()
                                recent_trend = trend[-3:] if len(trend) >= 3 else trend
                                declining = all(i >= j for i, j in zip(recent_trend[:-1], recent_trend[1:]))
                                
                                # Consider a student at risk if they meet any of these criteria
                                at_risk = (
                                    (avg_score < 60) or  # Low average score
                                    (att_rate < 0.75) or  # Poor attendance
                                    (declining and len(recent_trend) >= 3)  # Declining performance
                                )
                                
                                if at_risk:
                                    student_metrics.append({
                                        'Student ID': student_id,
                                        'name': students_df[students_df['student_id'] == student_id]['name'].iloc[0],
                                        'Average Score': avg_score,
                                        'Attendance Rate': att_rate,
                                        'Risk Factors': []
                                    })
                                    metrics = student_metrics[-1]['Risk Factors']
                                    if avg_score < 60:
                                        metrics.append('Low Performance')
                                    if att_rate < 0.75:
                                        metrics.append('Poor Attendance')
                                    if declining and len(recent_trend) >= 3:
                                        metrics.append('Declining Scores')
                        
                        if student_metrics:
                            risk_df = pd.DataFrame(student_metrics)
                            for _, row in risk_df.iterrows():
                                with st.expander(f"{row['name']} (ID: {row['Student ID']})"):
                                    st.metric("Average Score", f"{row['Average Score']:.1f}")
                                    st.metric("Attendance Rate", f"{row['Attendance Rate']:.1%}")
                                    st.write("Risk Factors:")
                                    for factor in row['Risk Factors']:
                                        st.warning(factor)
                        else:
                            st.success("No students currently at risk! 🎉")
                    
            except Exception as e:
                st.error(f"Error analyzing class performance: {str(e)}")

    elif page == "Predictions":
        st.header("Performance Predictions")
        students_df, attendance_df, performance_df = load_data()
        
        if performance_df.empty or attendance_df.empty or students_df.empty:
            st.warning("Please upload all required data (students, attendance, and performance) before making predictions.")
            return
        
        # Prepare training data
        training_data = []
        for student_id in students_df['student_id'].unique():
            student_attendance = attendance_df[attendance_df['student_id'] == student_id]
            student_performance = performance_df[performance_df['student_id'] == student_id]
            
            if not student_attendance.empty and not student_performance.empty:
                # Calculate features for training
                attendance_rate = student_attendance['status'].eq('present').mean()
                previous_scores = student_performance['score'].tolist()
                
                for i in range(1, len(previous_scores)):
                    training_sample = {
                        'attendance_rate': attendance_rate,
                        'previous_scores': sum(previous_scores[:i]) / len(previous_scores[:i]),
                        'final_score': previous_scores[i]
                    }
                    training_data.append(training_sample)
        
        # Train the model if we have training data
        if training_data:
            try:
                with st.spinner("Training the prediction model..."):
                    performance_analyzer.train_prediction_model(training_data)
                st.success("Model trained successfully!")
            except Exception as e:
                st.error(f"Error training model: {str(e)}")
                return
        
        # Student selection and prediction
        if st.session_state["role"] == "Teacher":
            student_id = st.selectbox(
                "Select Student for Prediction",
                students_df['student_id'].unique()
            )
        else:  # Parent mode
            student_id = st.session_state["username"]
            # Convert the student_id to the same type as in the database
            try:
                # If student IDs are stored as integers
                if pd.api.types.is_integer_dtype(students_df['student_id']):
                    student_id = int(student_id)
                # If they're stored as strings
                elif pd.api.types.is_string_dtype(students_df['student_id']):
                    student_id = str(student_id)
                    
                if student_id not in students_df['student_id'].values:
                    st.error(f"Student ID '{student_id}' not found in the database.")
                    return
            except ValueError:
                st.error("Invalid Student ID format. Please check your ID and try again.")
                return
        
        # Show student's current metrics
        student_name = students_df[students_df['student_id'] == student_id]['name'].iloc[0]
        st.subheader(f"Current Metrics for {student_name}")
        
        col1, col2 = st.columns(2)
        with col1:
            attendance_rate = attendance_df[attendance_df['student_id'] == student_id]['status'].eq('present').mean()
            st.metric("Attendance Rate", f"{attendance_rate:.2%}")
        with col2:
            current_avg = performance_df[performance_df['student_id'] == student_id]['score'].mean()
            st.metric("Current Average", f"{current_avg:.2f}")
        
        if st.button("Generate Prediction"):
            try:
                # Prepare data for prediction
                student_data = {
                    'attendance_rate': attendance_rate,
                    'previous_scores': current_avg
                }
                
                prediction = performance_analyzer.predict_outcome(student_data)
                
                # Display prediction
                st.subheader("Prediction Results")
                pred_col1, pred_col2 = st.columns(2)
                with pred_col1:
                    st.metric(
                        "Predicted Score",
                        f"{prediction['predicted_score']:.2f}",
                        delta=f"{prediction['predicted_score'] - current_avg:.2f}"
                    )
                with pred_col2:
                    st.metric("Confidence", f"{prediction['confidence']:.2%}")
                
                # Generate and display recommendations
                recommendations = performance_analyzer.generate_recommendations(
                    student_data,
                    prediction
                )
                st.subheader("Recommendations:")
                for rec in recommendations:
                    st.info(rec)
                    
                # Show historical performance chart
                st.subheader("Historical Performance")
                hist_df = performance_df[performance_df['student_id'] == student_id].copy()
                hist_df['date'] = pd.to_datetime(hist_df['date'])
                fig = px.line(
                    hist_df.sort_values('date'),
                    x='date',
                    y='score',
                    title=f"Performance Trend for {student_name}"
                )
                st.plotly_chart(fig)
                
            except Exception as e:
                st.error(f"Error generating prediction: {str(e)}")

if __name__ == "__main__":
    main()