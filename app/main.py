from fastapi import FastAPI

from app.routers.tenders import router as tenders_router

app = FastAPI(title="Tender Status Tracker")
app.include_router(tenders_router)


@app.get("/health")
def health():
    return {"status": "ok"}
