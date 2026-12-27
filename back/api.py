from fastapi import FastAPI

app = FastAPI(title="Kcalibre")

@app.get("/v1/health")
def health():
    return {"status": "ok", "api_version": 1}