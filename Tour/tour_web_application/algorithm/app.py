from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import csv
import os

from optimizer import generate_tour_plan

app = FastAPI(title="Tour Web Application Algorithm API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TourRequest(BaseModel):
    destination: str
    num_days: int

@app.get("/api/algorithm/health")
def health_check():
    return {"status": "ok", "message": "Algorithm service is running"}

@app.get("/api/algorithm/provinces")
def get_provinces():
    try:
        csv_path = os.path.join(os.path.dirname(__file__), "..", "..", "data_locations", "DuLieuDuLich.csv")
        provinces = {}
        with open(csv_path, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                tinh = row.get("Tỉnh", "").strip()
                if tinh:
                    provinces[tinh] = provinces.get(tinh, 0) + 1
        
        result = [{"name": k, "count": v} for k, v in provinces.items()]
        result.sort(key=lambda x: x["name"])
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/algorithm/generate")
def generate_tour(request: TourRequest):
    try:
        result = generate_tour_plan(
            destination=request.destination,
            num_days=request.num_days
        )
        return {"status": "success", "data": result}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
