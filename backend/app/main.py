from fastapi import FastAPI

app = FastAPI(title="TokenLedger API")

@app.get("/health")
def health():
    return {"status": "healthy"}