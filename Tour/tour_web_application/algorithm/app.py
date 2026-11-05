from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
import uvicorn
import csv
import os
import json
import time
import jwt
from datetime import datetime, timedelta
from typing import List, Optional, Union
import bcrypt

from optimizer import generate_tour_plan, remove_accents, load_pois_from_csv, filter_pois_for_theme, classify_poi_type, load_data, get_json_filename, normalize_destination

# --- Configurations ---
SECRET_KEY = "tour_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7

# Password hashing
def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

# --- Data File Paths ---
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
TOURS_FILE = os.path.join(DATA_DIR, "tours_output.json")
LOCATIONS_CSV = os.path.join(os.path.dirname(__file__), "..", "..", "data_locations", "DuLieuDuLich_OSM.csv")

# --- Initialize App ---
app = FastAPI(title="Tour Web Application Unified AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Schemas ---
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class TourRequest(BaseModel):
    destination: str
    num_days: int
    tourType: Optional[str] = "all"
    theme: Optional[str] = "all"
    requiredPlace: Optional[Union[List[str], str]] = []
    hotelId: Optional[int] = None
    hotelName: Optional[str] = None

# --- Helper Functions ---
def get_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data.get("users", [])

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump({"users": users}, f, indent=2, ensure_ascii=False)

def get_tours_data():
    if not os.path.exists(TOURS_FILE):
        return {"generated_at": None, "tours": []}
    with open(TOURS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_tours_data(data):
    with open(TOURS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# --- Auth Endpoints ---
@app.post("/api/auth/login")
async def login(request: LoginRequest):
    users = get_users()
    user = next((u for u in users if u["email"] == request.email), None)
    
    if not user or not verify_password(request.password, user["password"]):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không đúng")
    
    token = create_access_token(data={"id": user["id"]})
    return {
        "success": True,
        "data": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user.get("role", "user"),
            "token": token
        }
    }

@app.post("/api/auth/register")
async def register(request: RegisterRequest):
    users = get_users()
    if any(u["email"] == request.email for u in users):
        raise HTTPException(status_code=400, detail="Email đã tồn tại")
    
    new_user = {
        "id": f"user-{int(time.time() * 1000)}",
        "name": request.name,
        "email": request.email,
        "password": hash_password(request.password),
        "role": "user",
        "createdAt": datetime.now().isoformat()
    }
    
    users.append(new_user)
    save_users(users)
    
    token = create_access_token(data={"id": new_user["id"]})
    return {
        "success": True,
        "data": {
            "id": new_user["id"],
            "name": new_user["name"],
            "email": new_user["email"],
            "role": new_user["role"],
            "token": token
        }
    }

@app.get("/api/auth/me")
async def get_me(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("id")
        users = get_users()
        user = next((u for u in users if u["id"] == user_id), None)
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        return {
            "success": True,
            "data": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user.get("role", "user")
            }
        }
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# --- Tour Management Endpoints ---
@app.get("/api/abc-tours")
async def get_all_abc_tours():
    data = get_tours_data()
    return {
        "success": True,
        "generated_at": data.get("generated_at"),
        "count": len(data.get("tours", [])),
        "data": data.get("tours", [])
    }

@app.get("/api/abc-tours/{tour_id}")
async def get_abc_tour_by_id(tour_id: str):
    data = get_tours_data()
    tour = next((t for t in data.get("tours", []) if t["id"] == tour_id), None)
    if not tour:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy tour với id: {tour_id}")
    return {"success": True, "data": tour}

@app.delete("/api/abc-tours/{tour_id}")
async def delete_abc_tour(tour_id: str):
    data = get_tours_data()
    initial_count = len(data.get("tours", []))
    data["tours"] = [t for t in data["tours"] if t["id"] != tour_id]
    
    if len(data["tours"]) == initial_count:
        raise HTTPException(status_code=404, detail="Không tìm thấy tour")
    
    save_tours_data(data)
    return {"success": True, "message": "Đã xóa tour thành công"}

# --- Algorithm Orchestration ---
@app.post("/api/abc-tours/generate")
async def generate_tour(request: TourRequest):
    try:
        # Normalize requiredPlace to a list of strings
        required_places = request.requiredPlace
        if isinstance(required_places, str):
            if required_places.strip() == "":
                required_places = []
            else:
                required_places = [required_places.strip()]
        elif required_places is None:
            required_places = []

        # 1. Run the AI Optimization Algorithm
        result = generate_tour_plan(
            destination=request.destination,
            num_days=request.num_days,
            required_place=required_places if required_places else None,
            theme=request.theme if request.theme else "all",
            start_hotel_id=request.hotelId,
            start_hotel_name=request.hotelName
        )
        
        # 2. Extract results
        route_plan = result
        nights = max(request.num_days - 1, 0)
        tour_id = f"{request.destination.upper().replace(' ', '_')}_{request.num_days}D{nights}N_{int(time.time())}"
        
        # 3. Create standardized record (matching Frontend expected structure)
        new_tour = {
            "id": tour_id,
            "destination": route_plan["destination"],
            "num_days": route_plan["num_days"],
            "nights": nights,
            "theme": route_plan.get("theme", "all"),
            "title": f"Tour {request.destination} {request.num_days} Ngày {nights} Đêm",
            "fitness": route_plan["fitness"],
            "total_cost": round(route_plan["fitness"] * 1000),
            "route_plan": route_plan["route_plan"],
            "generated_at": datetime.now().isoformat(),
            "hero_image": None # Let frontend handle placeholders
        }
        
        # 4. Persistence
        data = get_tours_data()
        data["tours"].insert(0, new_tour)
        data["generated_at"] = datetime.now().isoformat()
        save_tours_data(data)
        
        return {
            "success": True,
            "message": f"Đã tạo tour thành công cho {request.destination}",
            "data": new_tour
        }
        
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Algorithm Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/pois")
async def get_pois(destination: str, theme: str = "all", q: Optional[str] = None):
    """Endpoint để lấy danh sách POIs cho autocomplete"""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        base_data_path = os.path.join(script_dir, '../../data_locations')
        
        pois = []
        norm_dest = normalize_destination(destination)
        
        # Try loading from JSON first
        json_filename = get_json_filename(destination)
        json_filepath = os.path.join(base_data_path, json_filename)
        
        if os.path.exists(json_filepath):
            data = load_data(json_filepath)
            pois = data.get('POIs', [])
        
        # Fallback to CSV
        if len(pois) == 0:
            csv_file = os.path.join(base_data_path, 'DuLieuDuLich_OSM.csv')
            if os.path.exists(csv_file):
                pois = load_pois_from_csv(csv_file, norm_dest)
        
        if len(pois) == 0:
            return {"success": True, "data": []}
        
        # Filter out hotels (id == 0)
        filtered_pois = [poi for poi in pois if poi.get("id") != 0]
        
        # Filter by theme if specified
        if theme != "all":
            filtered_pois = filter_pois_for_theme(filtered_pois, theme)
        
        # Search by query (case-insensitive, accent-insensitive)
        if q:
            q_lower = remove_accents(q.lower())
            filtered_pois = [
                poi for poi in filtered_pois
                if q_lower in remove_accents(poi.get("name", "").lower())
            ]
        
        # Limit to 20 results
        filtered_pois = filtered_pois[:20]
        
        # Format response
        result = []
        for poi in filtered_pois:
            poi_type = classify_poi_type(poi)
            result.append({
                "id": poi.get("id"),
                "name": poi.get("name"),
                "type": poi_type,
                "theme": poi.get("type", "attraction"),
                "rating": poi.get("rating", 0),
                "x": poi.get("x"),
                "y": poi.get("y")
            })
        
        return {"success": True, "data": result}
        
    except Exception as e:
        print(f"Error in /api/pois: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

_cached_provinces = None

@app.get("/api/tours/provinces")
async def get_provinces():
    global _cached_provinces
    if _cached_provinces is not None:
        return {"success": True, "data": _cached_provinces}
    try:
        provinces = {}
        if os.path.exists(LOCATIONS_CSV):
            with open(LOCATIONS_CSV, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    tinh = row.get("Tỉnh", "").strip()
                    if tinh:
                        provinces[tinh] = provinces.get(tinh, 0) + 1
        
        result = [{"name": k, "count": v} for k, v in provinces.items()]
        result.sort(key=lambda x: x["name"])
        _cached_provinces = result
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
