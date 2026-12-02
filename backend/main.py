from fastapi import FastAPI

app = FastAPI(title="OmniAdapt")

@app.get("/")
def home():
    return {"message": "Welcome to OmniAdapt"}

@app.get("/health")
def health():
    return {"status": "ok"}