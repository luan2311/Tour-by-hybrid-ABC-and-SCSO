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

from optimizer import (
    generate_tour_plan,
    remove_accents,
    load_clean_pois,
    load_pois_from_csv,
    filter_pois_for_theme,
    classify_poi_type,
    load_data,
    get_json_filename,
    normalize_destination,
    VALID_PROVINCES,
    CLEAN_DATA_CSV
)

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
LOCATIONS_CSV = os.path.join(os.path.dirname(__file__), "..", "..", "data_locations", "data_VN_24k", "DuLieuDuLich_OSM.csv")
if not os.path.exists(LOCATIONS_CSV):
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
    hero_image: Optional[str] = None

class PredictRequest(BaseModel):
    destination: str
    days: Optional[int] = 3

# --- Helper Functions ---
# Province images mapping from TourDetailPage.jsx
PROVINCE_IMAGES = {
    # 34 tỉnh/thành phố trong hệ thống dữ liệu (diem_du_lich_schema_nhom.json & provinces.json)
    "An Giang": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-an-giang-phan-van-travel-2.webp?v=1762164736520",
    "Bắc Ninh": "https://bizweb.dktcdn.net/100/514/927/articles/du-lich-bac-ninh-tu-tuc.jpg?v=1788837539230",
    "Cà Mau": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-ca-mau-phan-van-travel-1.webp?v=1762941570183",
    "Cao Bằng": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-7.webp?v=1774949662137",
    "Cần Thơ": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-can-tho-1.webp?v=1780478386957",
    "Đà Nẵng": "https://bizweb.dktcdn.net/100/514/927/files/bai-bien-da-nang-phan-van-travel-1.webp?v=1766219839300",
    "Đắk Lắk": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-dak-lak-1.webp?v=1773215149410",
    "Điện Biên": "https://bizweb.dktcdn.net/100/514/927/products/da-nang-son-la-dien-bien-phan-van-travel-2-1.jpg?v=1757044777053",
    "Đồng Nai": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-dong-nai-phan-van-travel-1.webp?v=1763543443213",
    "Đồng Tháp": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-dong-thap-phan-van-travel-1.webp?v=1762164736520",
    "Gia Lai": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-gia-lai-1.webp?v=1773219757497",
    "Hà Nội": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-1.webp?v=1774949662293",
    "Hà Tĩnh": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-ha-tinh-13.webp?v=1774333123433",
    "Hải Phòng": "https://bizweb.dktcdn.net/100/514/927/files/dao-cat-ba-hai-phong.jpg?v=1756439259277",
    "Hồ Chí Minh": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-sai-gon-phan-van-travel-1.webp?v=1763614051053",
    "TP. Hồ Chí Minh": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-sai-gon-phan-van-travel-1.webp?v=1763614051053",
    "Huế": "https://bizweb.dktcdn.net/100/562/154/articles/tour-du-lich-hue-1.jpg?v=1752679538593",
    "Hưng Yên": "https://upload.wikimedia.org/wikipedia/commons/2/2e/Ch%C3%B9a_Chu%C3%B4ng_H%C6%B0ng_Y%C3%AAn.jpg",
    "Khánh Hòa": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-nha-trang-phan-van-travel-1.webp?v=1766565423093",
    "Lai Châu": "https://bizweb.dktcdn.net/100/514/927/articles/du-lich-lai-chau.jpg?v=1787796904847",
    "Lào Cai": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-9.webp?v=1774949662087",
    "Lâm Đồng": "https://bizweb.dktcdn.net/100/514/927/articles/kinh-nghiem-du-lich-da-lat.jpg?v=1780635288583",
    "Đà Lạt": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-da-lat-phan-van-travel-0.webp?v=1760453493537",
    "Lạng Sơn": "https://bizweb.dktcdn.net/100/514/927/files/kinh-nghiem-di-du-lich-lang-son-1.webp?v=1770869668137",
    "Nghệ An": "https://bizweb.dktcdn.net/100/514/927/articles/dia-diem-du-lich-nghe-an-phan-van-travel-17.jpg?v=1761645315637",
    "Ninh Bình": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-6.webp?v=1774949662160",
    "Phú Thọ": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-phu-tho-2.webp?v=1772175728160",
    "Quảng Ngãi": "https://bizweb.dktcdn.net/100/514/927/articles/dia-diem-du-lich-quang-ngai.jpg?v=1773127586363",
    "Quảng Ninh": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-4.webp?v=1774949662210",
    "Quảng Trị": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-quang-tri-1.webp?v=1773121239253",
    "Sơn La": "https://bizweb.dktcdn.net/100/514/927/articles/du-lich-son-la.jpg?v=1789101878977",
    "Tây Ninh": "https://bizweb.dktcdn.net/100/101/075/files/du-lich-nui-ba-den.jpg?v=1729413654736",
    "Thái Nguyên": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-thai-nguyen-2.webp?v=1772008379643",
    "Thanh Hóa": "https://bizweb.dktcdn.net/100/514/927/files/kinh-nghiem-du-lich-thanh-hoa-12.webp?v=1783676584373",
    "Tuyên Quang": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-tuyen-quang-3.webp?v=1785904859207",
    "Vĩnh Long": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-vinh-long-8.webp?v=1783745193053",

    # Các điểm đến và tỉnh thành du lịch mở rộng khác
    "Bà Rịa - Vũng Tàu": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-vung-tau-phan-van-travel-2.webp?v=1763784157770",
    "Bạc Liêu": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-bac-lieu-phan-van-travel-1.webp?v=1762941570530",
    "Bến Tre": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-ben-tre-phan-van-travel-1.webp?v=1763027166113",
    "Bình Dương": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-binh-duong-phan-van-travel-1-4ec71b2e-daca-4385-8e9a-9883cbc481ca.webp?v=1763627198660",
    "Bình Thuận": "https://bizweb.dktcdn.net/100/514/927/files/tour-phan-thiet-2-ngay-1-dem-1.webp?v=1782189367727",
    "Hội An": "https://bizweb.dktcdn.net/100/514/927/files/hoi-an-mua-nao-dep-2.webp?v=1773198947820",
    "Kiên Giang": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-kien-giang-1.webp?v=1774255978373",
    "Long An": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-long-an-phan-van-travel-1.webp?v=1762854742577",
    "Quảng Nam": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-quang-nam-phan-van-travel-1.webp?v=1768814518747",
    "Sóc Trăng": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-soc-trang-phan-van-travel-1.webp?v=1762595746980",
    "Tiền Giang": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-tien-giang-phan-van-travel-1.webp?v=1765355972347",
    "Trà Vinh": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-tra-vinh-phan-van-travel-1.webp?v=1763027166903"
}

def get_province_image(dest: str) -> str:
    default_img = "https://images.unsplash.com/photo-1528127269322-539801943592?auto=format&fit=crop&w=800&q=80"
    if not dest:
        return default_img
    if dest in PROVINCE_IMAGES:
        return PROVINCE_IMAGES[dest]
    import re
    short_dest = re.sub(r'^(Thành phố |Tỉnh )', '', dest).strip()
    if short_dest in PROVINCE_IMAGES:
        return PROVINCE_IMAGES[short_dest]
    if "Hồ Chí Minh" in dest or "Sài Gòn" in dest:
        return PROVINCE_IMAGES.get("TP. Hồ Chí Minh", default_img)
    if "Đà Lạt" in dest or "Lâm Đồng" in dest:
        return PROVINCE_IMAGES.get("Đà Lạt", default_img)
    if "Hội An" in dest or "Quảng Nam" in dest:
        return PROVINCE_IMAGES.get("Hội An") or PROVINCE_IMAGES.get("Quảng Nam", default_img)
    if "Nha Trang" in dest or "Khánh Hòa" in dest:
        return PROVINCE_IMAGES.get("Khánh Hòa", default_img)
    if "Phú Quốc" in dest or "Kiên Giang" in dest:
        return PROVINCE_IMAGES.get("Kiên Giang", default_img)
    if "Vũng Tàu" in dest:
        return PROVINCE_IMAGES.get("Bà Rịa - Vũng Tàu", default_img)
    for key, url in PROVINCE_IMAGES.items():
        if key.lower() in dest.lower() or dest.lower() in key.lower():
            return url
    return default_img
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
@app.get("/api/bsco-tours")
@app.get("/api/abc-tours")
async def get_all_abc_tours():
    data = get_tours_data()
    return {
        "success": True,
        "generated_at": data.get("generated_at"),
        "count": len(data.get("tours", [])),
        "data": data.get("tours", [])
    }

@app.get("/api/bsco-tours/{tour_id}")
@app.get("/api/abc-tours/{tour_id}")
async def get_abc_tour_by_id(tour_id: str):
    data = get_tours_data()
    tour = next((t for t in data.get("tours", []) if t["id"] == tour_id), None)
    if not tour:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy tour với id: {tour_id}")
    return {"success": True, "data": tour}

@app.delete("/api/bsco-tours/{tour_id}")
@app.delete("/api/abc-tours/{tour_id}")
async def delete_abc_tour(tour_id: str):
    data = get_tours_data()
    initial_count = len(data.get("tours", []))
    data["tours"] = [t for t in data["tours"] if t["id"] != tour_id]
    
    if len(data["tours"]) == initial_count:
        raise HTTPException(status_code=404, detail="Không tìm thấy tour")
    
    save_tours_data(data)
    return {"success": True, "message": "Đã xóa tour thành công"}

_cached_provinces = None

@app.get("/api/tours/provinces")
async def get_provinces():
    """Trả về danh sách 33 tỉnh thành hợp lệ theo NQ 202/2025/QH15"""
    global _cached_provinces
    if _cached_provinces is not None:
        return {"success": True, "data": _cached_provinces}
    try:
        result = []
        if os.path.exists(CLEAN_DATA_CSV):
            counts = {}
            with open(CLEAN_DATA_CSV, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    prov = row.get("province", "").strip()
                    if prov in VALID_PROVINCES:
                        counts[prov] = counts.get(prov, 0) + 1
            
            for prov in VALID_PROVINCES:
                result.append({
                    "name": prov,
                    "count": counts.get(prov, 0)
                })
            result.sort(key=lambda x: x["name"])
        else:
            result = [{"name": p, "count": 0} for p in VALID_PROVINCES]
            
        _cached_provinces = result
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Aliases for standard /api/tours ---
@app.get("/api/tours")
async def get_all_tours_alias():
    return await get_all_abc_tours()

@app.get("/api/tours/{tour_id}")
async def get_tour_by_id_alias(tour_id: str):
    return await get_abc_tour_by_id(tour_id)

@app.delete("/api/tours/{tour_id}")
async def delete_tour_alias(tour_id: str):
    return await delete_abc_tour(tour_id)

# --- Algorithm Orchestration ---
@app.post("/api/bsco-tours/generate")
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
        destination_name = route_plan["destination"]
        nights = max(request.num_days - 1, 0)
        clean_id_dest = remove_accents(destination_name).upper().replace(' ', '_').replace('.', '')
        tour_id = f"{clean_id_dest}_{request.num_days}D{nights}N_{int(time.time())}"
        
        # 3. Create standardized record (matching Frontend expected structure)
        new_tour = {
            "id": tour_id,
            "destination": destination_name,
            "num_days": route_plan["num_days"],
            "nights": nights,
            "theme": route_plan.get("theme", "all"),
            "title": f"Tour {destination_name} {request.num_days} Ngày {nights} Đêm",
            "fitness": route_plan["fitness"],
            "total_cost": route_plan.get("total_cost", max(100000, round(route_plan["fitness"] * 1000))),
            "cost_breakdown": route_plan.get("cost_breakdown", {}),
            "route_plan": route_plan["route_plan"],
            "generated_at": datetime.now().isoformat(),
            "hero_image": request.hero_image or get_province_image(destination_name)
        }
        
        # 4. Persistence
        data = get_tours_data()
        data["tours"].insert(0, new_tour)
        data["generated_at"] = datetime.now().isoformat()
        save_tours_data(data)
        
        return {
            "success": True,
            "message": f"Đã tạo tour thành công cho {destination_name}",
            "data": new_tour
        }
        
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Algorithm Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/predict")
async def predict_tour(request: PredictRequest):
    """Endpoint dùng cho AiTourPage khi tìm kiếm từ trang chủ"""
    try:
        result = generate_tour_plan(
            destination=request.destination,
            num_days=request.days or 3
        )
        return {
            "success": True,
            "data": result
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Prediction Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/hotels")
async def get_hotels(destination: str):
    """Endpoint để lấy danh sách các khách sạn thực tế theo tỉnh/thành phố"""
    try:
        norm_dest = normalize_destination(destination)
        pois = load_clean_pois(norm_dest)
        
        hotels = [p for p in pois if classify_poi_type(p) == "hotel"]
        data = []
        for h in hotels:
            data.append({
                "id": h.get("id"),
                "code": h.get("code", ""),
                "name": h.get("name", ""),
                "x": h.get("x"),
                "y": h.get("y"),
                "price": h.get("entry", 1530000.0),
                "province": h.get("province", norm_dest)
            })
        return {
            "success": True,
            "destination": norm_dest,
            "data": data
        }
    except Exception as e:
        print(f"Get Hotels Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/pois")
async def get_pois(destination: str, theme: str = "all", q: Optional[str] = None):
    """Endpoint để lấy danh sách POIs cho autocomplete trong ô chọn địa điểm bắt buộc"""
    try:
        norm_dest = normalize_destination(destination)
        pois = load_clean_pois(norm_dest)
        
        # Fallback sang dữ liệu cũ nếu destination không có trong clean CSV
        if len(pois) == 0:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            base_data_path = os.path.join(script_dir, '../../data_locations')
            json_filename = get_json_filename(destination)
            json_filepath = os.path.join(base_data_path, json_filename)
            if not os.path.exists(json_filepath):
                json_filepath = os.path.join(base_data_path, 'data_VN_24k', json_filename)
            if os.path.exists(json_filepath):
                data = load_data(json_filepath)
                pois = data.get('POIs', [])
            elif os.path.exists(LOCATIONS_CSV):
                pois = load_pois_from_csv(LOCATIONS_CSV, norm_dest)
        
        if len(pois) == 0:
            return {"success": True, "data": []}
        
        # Lọc bỏ khách sạn (chỉ gợi ý điểm tham quan/ăn uống)
        filtered_pois = [poi for poi in pois if classify_poi_type(poi) != 'hotel']
        
        # Lọc theo theme nếu có
        if theme and theme.lower() != "all":
            filtered_pois = filter_pois_for_theme(filtered_pois, theme)
        
        # Tìm kiếm theo từ khóa query
        if q:
            q_lower = remove_accents(q.lower().strip())
            filtered_pois = [
                poi for poi in filtered_pois
                if q_lower in remove_accents(poi.get("name", "").lower())
            ]
        
        # Giới hạn 20 kết quả
        filtered_pois = filtered_pois[:20]
        
        # Format response
        result = []
        for poi in filtered_pois:
            poi_type = classify_poi_type(poi)
            result.append({
                "id": poi.get("id"),
                "code": poi.get("code", ""),
                "name": poi.get("name"),
                "type": poi_type,
                "category": poi.get("category", ""),
                "theme": poi.get("category") or poi_type,
                "rating": poi.get("rating", 0),
                "x": poi.get("x"),
                "y": poi.get("y")
            })
        
        return {"success": True, "data": result}
        
    except Exception as e:
        print(f"Error in /api/pois: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))



@app.get("/api/themes")
async def get_themes():
    """Trả về danh mục các chủ đề tour phong phú (Mục 3)"""
    return {
        "success": True,
        "data": [
            {"value": "all", "label": "Tất cả (Mặc định)", "icon": "travel_explore"},
            {"value": "tam_linh", "label": "Tâm linh & Hành hương", "icon": "temple_buddhist"},
            {"value": "thien_nhien", "label": "Thiên nhiên, Hang động & Sinh thái", "icon": "forest"},
            {"value": "lich_su", "label": "Lịch sử, Bảo tàng & Làng nghề", "icon": "history_edu"},
            {"value": "bien", "label": "Biển & Đảo", "icon": "beach_access"},
            {"value": "vui_choi", "label": "Vui chơi, Chợ & Khám phá", "icon": "attractions"}
        ]
    }

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
