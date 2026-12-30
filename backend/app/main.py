from fastapi import FastAPI
from app.api.routes import agents, budgets, projects, usage

app = FastAPI(title="TokenLedger API")
app.include_router(projects.router)
app.include_router(agents.router)
app.include_router(usage.router)
app.include_router(budgets.router)

@app.get("/health")
def health():
    return {"status": "healthy"}


