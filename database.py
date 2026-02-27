import os
from sqlalchemy import create_engine, Column, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

os.makedirs("data", exist_ok=True)
DATABASE_URL = "sqlite:///./data/financial_analysis.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"
    
    job_id = Column(String, primary_key=True, index=True)
    filename = Column(String)
    status = Column(String, default="processing")
    result = Column(Text, nullable=True)

Base.metadata.create_all(bind=engine)