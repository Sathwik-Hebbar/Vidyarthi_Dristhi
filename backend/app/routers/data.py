from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List, Dict, Any
import pandas as pd
from ..analytics.data_ingestion import DataIngestion
from ..analytics.data_processor import DataProcessor
import tempfile
import os

router = APIRouter()
data_ingestion = DataIngestion()
data_processor = DataProcessor()

@router.post("/upload/{data_type}")
async def upload_data(
    data_type: str,
    file: UploadFile = File(...)
) -> Dict[str, Any]:
    """
    Upload and process educational data
    data_type: One of 'student', 'performance', 'attendance'
    """
    if data_type not in ['student', 'performance', 'attendance']:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid data type: {data_type}"
        )

    # Save uploaded file temporarily
    try:
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name

        # Process the data
        df = data_ingestion.load_data(temp_path, data_type)
        
        # Clean data based on type
        data_processor.load_data(df.to_dict('records'))
        if data_type == 'performance':
            processed_df = data_processor.clean_performance_data()
        elif data_type == 'attendance':
            processed_df = data_processor.clean_attendance_data()
        else:
            processed_df = df

        # Convert processed data to dictionary
        processed_data = processed_df.to_dict('records')

        os.unlink(temp_path)  # Clean up temporary file

        return {
            "message": "Data processed successfully",
            "data_type": data_type,
            "record_count": len(processed_data),
            "sample_data": processed_data[:5]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing file: {str(e)}"
        )

@router.get("/metrics/student/{student_id}")
async def get_student_metrics(student_id: int) -> Dict[str, Any]:
    """Get analytics metrics for a specific student"""
    try:
        metrics = data_processor.calculate_student_metrics(student_id)
        return {
            "student_id": student_id,
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error calculating metrics: {str(e)}"
        )

@router.get("/metrics/class")
async def get_class_metrics() -> Dict[str, Any]:
    """Get aggregate analytics metrics for the entire class"""
    try:
        metrics = data_processor.aggregate_class_performance()
        return {
            "class_metrics": metrics
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error calculating class metrics: {str(e)}"
        )