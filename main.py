from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
import os
import uuid

from crewai import Crew, Process
from database import SessionLocal, AnalysisJob
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import verification, analyze_financial_document, investment_analysis, risk_assessment

app = FastAPI(
    title="Financial Document Analyzer API",
    description="Upload a financial PDF for multi-agent asynchronous analysis."
)

def run_crew_background(job_id: str, query: str, file_path: str):
    """Background worker that runs the CrewAI process and saves to DB."""
    db = SessionLocal()
    try:
        # FIXED: Included all agents and tasks to run sequentially
        crew = Crew(
            agents=[verifier, financial_analyst, investment_advisor, risk_assessor],
            tasks=[verification, analyze_financial_document, investment_analysis, risk_assessment],
            process=Process.sequential,
            verbose=False,
        )

        result = crew.kickoff(inputs={"query": query, "file_path": file_path})
        
        # Save result to database
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if job:
            job.status = "completed"
            job.result = str(result.raw if hasattr(result, 'raw') else result)
            db.commit()

    except Exception as e:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if job:
            job.status = f"failed: {str(e)}"
            db.commit()
            
    finally:
        db.close()
        # Clean up the physical file to save space
        if os.path.exists(file_path):
            os.remove(file_path)

@app.post("/analyze")
async def analyze_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    query: str = Form(default="Provide a comprehensive financial analysis")
):
    if file.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(status_code=400, detail="Please upload a PDF.")

    job_id = str(uuid.uuid4())
    os.makedirs("data", exist_ok=True)
    file_path = f"data/{job_id}.pdf"

    try:
        # Save file locally for agents to read
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
            
        # Create a pending record in the database
        db = SessionLocal()
        new_job = AnalysisJob(job_id=job_id, filename=file.filename)
        db.add(new_job)
        db.commit()
        db.close()

        # Send the heavy lifting to the background queue
        background_tasks.add_task(run_crew_background, job_id, query, file_path)

        return {
            "status": "processing",
            "job_id": job_id,
            "message": "Analysis started in the background. Polling the /result/{job_id} endpoint for updates."
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/result/{job_id}")
async def get_result(job_id: str):
    """Retrieve the results of a submitted job."""
    db = SessionLocal()
    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return {
            "job_id": job.job_id,
            "filename": job.filename,
            "status": job.status,
            "result": job.result
        }
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)