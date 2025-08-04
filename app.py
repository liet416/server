from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import json
import os
import re
from typing import Dict, Any

app = FastAPI(title="CollegeDataAPI", description="API for college department and student data")

# Configure CORS
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load department and student data
DEPARTMENT_DATA = {}
STUDENT_DATA = {}

def load_data():
    """Load all department and student data"""
    global DEPARTMENT_DATA, STUDENT_DATA
    
    # Load department data
    dept_path = "SERVER/department_data/CSD"
    for root, _, files in os.walk(dept_path):
        for file in files:
            if file.endswith(".json"):
                with open(os.path.join(root, file), "r") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for item in data:
                            DEPARTMENT_DATA[item["id"]] = item
                    else:
                        DEPARTMENT_DATA[data["id"]] = data
    
    # Load student data
    student_path = "SERVER/STUDENTS"
    for root, _, files in os.walk(student_path):
        for file in files:
            if file.endswith(".json"):
                with open(os.path.join(root, file), "r") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for item in data:
                            STUDENT_DATA[item["id"]] = item
                    else:
                        STUDENT_DATA[data["id"]] = data

# Load data on startup
load_data()

@app.get("/")
async def root():
    return {
        "status": 200,
        "message": "College Data API is running",
        "endpoints": {
            "/department/{id}": "Get department data by ID",
            "/student/{id}": "Get student data by ID",
            "/query": "Natural language query for timetable and student info"
        }
    }

@app.get("/department/{dept_id}")
async def get_department(dept_id: str):
    """Get department data by ID"""
    if dept_id in DEPARTMENT_DATA:
        return DEPARTMENT_DATA[dept_id]
    raise HTTPException(status_code=404, detail="Department not found")

@app.get("/student/{student_id}")
async def get_student(student_id: str):
    """Get student data by ID"""
    if student_id in STUDENT_DATA:
        return STUDENT_DATA[student_id]
    raise HTTPException(status_code=404, detail="Student not found")

@app.get("/query")
async def natural_language_query(q: str):
    """Handle natural language queries using prompt builder"""
    try:
        # Extract keywords from query
        keywords = re.findall(r'\b\w+\b', q.lower())
        
        # Look for timetable-related keywords
        timetable_keywords = {"timetable", "schedule", "class", "lecture", "time", "period"}
        if any(kw in keywords for kw in timetable_keywords):
            # Return timetable data
            return {
                "type": "timetable",
                "data": list(DEPARTMENT_DATA.values())[:3]  # Sample data
            }
        
        # Look for student-related keywords
        student_keywords = {"student", "roll", "attendance", "marks", "grade"}
        if any(kw in keywords for kw in student_keywords):
            # Return student data
            return {
                "type": "student",
                "data": list(STUDENT_DATA.values())[:3]  # Sample data
            }
        
        # Default response
        return {
            "type": "general",
            "response": "Here's general college information",
            "data": list(DEPARTMENT_DATA.values())[0]  # First department
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query processing error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
