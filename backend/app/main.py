from fastapi import FastAPI
from app.routes import match, prediction

app = FastAPI(title="Cricket AI Platform", version="1.0")

# Setup Routes
app.include_router(match.router, tags=["Cricket Data"])
app.include_router(prediction.router, tags=["ML Prediction"])

@app.get("/")
def home():
    return {"message": "Cricket AI Backend Running 🚀 modularized beautifully!"}
