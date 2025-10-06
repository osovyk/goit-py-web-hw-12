import uvicorn

def start():
    """Start the FastAPI server."""
    uvicorn.run("app.main:app", app_dir="src", host="0.0.0.0", port=8000, reload=False)
