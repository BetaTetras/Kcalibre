from fastapi import FastAPI, Query

from recherche import chercher

app = FastAPI(title="Kcalibre")


@app.get("/v1/health")
def health():
    return {"status": "ok", "api_version": 1}


@app.get("/v1/foods/search")
def search_foods(
    q: str = Query(min_length=2),
    limit: int = Query(default=20, ge=1, le=100),
):
    return {"items": chercher(q, limit)}