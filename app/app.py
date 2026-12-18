import os
import mlflow
import pandas as pd
from fastapi import FastAPI

MODEL_URI = os.environ["MODEL_URI"] 
mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])

app = FastAPI()
model = mlflow.pyfunc.load_model(MODEL_URI)  

POPULAR = [{"movieId": 318, "score": 0.0}, {"movieId": 356, "score": 0.0}]  
@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_URI}

@app.get("/recommend/{user_id}")
def recommend(user_id: int, k: int = 10):
    out = model.predict(pd.DataFrame({"userId": [user_id]}), params={"k": k})
    recs = list(out["recommendations"].iloc[0])
    return recs if recs else POPULAR[:k]
   