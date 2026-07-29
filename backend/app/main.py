from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.routes.analysis import router as analysis_router

app = FastAPI(
    title="Lyrical Analysis API",
    description="API for analyzing lyrics metrics",
    version="1.0.0"
)

# Configure CORS - MUST be before including routers
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the analysis router with /api prefix
app.include_router(analysis_router, prefix="/api")

@app.get("/")
def root():
    return {
        "message": "Lyrical Analysis API",
        "docs": "/docs",
        "api_base": "/api"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)