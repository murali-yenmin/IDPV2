from fastapi import FastAPI

app = FastAPI(title="Invoice Extraction System API")

@app.get("/")
async def root():
    return {"message": "Invoice Extraction System API is running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
