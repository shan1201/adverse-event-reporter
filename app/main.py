from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.models import report
from app.api import routes_extract
from app.api import routes_report

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Adverse Event Reporter API",
    description="NLP-powered FDA MedWatch report generator",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_extract.router, prefix="/api", tags=["Extraction"])
app.include_router(routes_report.router, prefix="/api", tags=["Reports"])

@app.get("/")
def root():
    return {"status": "running", "message": "Adverse Event Reporter API is live"}

@app.get("/health")
def health():
    return {"status": "healthy"}