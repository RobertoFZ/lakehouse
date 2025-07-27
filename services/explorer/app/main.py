from fastapi import FastAPI

app = FastAPI(title="Explorer", version="0.1.0")


@app.get("/healthz")
def health():
    return {"ok": True}
