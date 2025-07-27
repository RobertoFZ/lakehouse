from fastapi import FastAPI

app = FastAPI(title="Catalog & Permissions", version="0.1.0")


@app.get("/healthz")
def health():
    return {"ok": True}
