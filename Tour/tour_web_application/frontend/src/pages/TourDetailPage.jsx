import { useState, useEffect } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import { tourService, abcToursService } from "../services/api";
import { toast } from "react-hot-toast";

export const PROVINCE_IMAGES = {
  // 34 tỉnh/thành phố trong hệ thống dữ liệu (diem_du_lich_schema_nhom.json & provinces.json)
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

  // Các điểm đến và tỉnh thành du lịch mở rộng khác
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
};

export const DEFAULT_TOUR_IMAGE = "https://images.unsplash.com/photo-1528127269322-539801943592?auto=format&fit=crop&w=800&q=80";

const calculateBusinessPrice = (costOrTour, optDays = 1, optNights) => {
  let cost = 0;
  let days = 1;
  let nights = 0;

  if (typeof costOrTour === 'object' && costOrTour !== null) {
    cost = Number(costOrTour.total_cost || (costOrTour.fitness ? costOrTour.fitness * 1000 : 0)) || 0;
    days = Number(costOrTour.num_days || costOrTour.days) || 1;
    nights = costOrTour.nights !== undefined ? Number(costOrTour.nights) : Math.max(0, days - 1);
  } else {
    cost = Number(costOrTour) || 0;
    days = Number(optDays) || 1;
    nights = optNights !== undefined ? Number(optNights) : Math.max(0, days - 1);
  }

  if (cost <= 0) return 0;

  // 1. Chi phí trực tiếp: Di chuyển + Vé tham quan
  const directCost = cost;
  // 2. Chi phí ăn uống trọn gói (150,000đ/ngày)
  const mealsCost = days * 150000;
  // 3. Chi phí lưu trú khách sạn (450,000đ/đêm/khách cho tour có qua đêm)
  const hotelCost = nights * 450000;
  // 4. Phí điều hành, HDV & bảo hiểm du lịch (150,000đ/ngày)
  const serviceCost = days * 150000;

  // Giá vốn toàn phần
  const baseCost = directCost + mealsCost + hotelCost + serviceCost;
  // 5. Biên lợi nhuận định mức (18%)
  const finalPrice = baseCost * 1.18;

  return Math.ceil(finalPrice / 10000) * 10000;
};

export const getProvinceImage = (destination) => {
  if (!destination) return DEFAULT_TOUR_IMAGE;
  if (PROVINCE_IMAGES[destination]) return PROVINCE_IMAGES[destination];
  const shortDest = destination.replace(/^(Thành phố |Tỉnh )/, "").trim();
  if (PROVINCE_IMAGES[shortDest]) return PROVINCE_IMAGES[shortDest];

  if (destination.includes("Hồ Chí Minh") || destination.includes("Sài Gòn")) {
    return PROVINCE_IMAGES["TP. Hồ Chí Minh"];
  }
  if (destination.includes("Đà Lạt") || destination.includes("Lâm Đồng")) {
    return PROVINCE_IMAGES["Đà Lạt"];
  }
  if (destination.includes("Hội An") || destination.includes("Quảng Nam")) {
    return PROVINCE_IMAGES["Hội An"] || PROVINCE_IMAGES["Quảng Nam"];
  }
  if (destination.includes("Nha Trang") || destination.includes("Khánh Hòa")) {
    return PROVINCE_IMAGES["Khánh Hòa"];
  }
  if (destination.includes("Phú Quốc") || destination.includes("Kiên Giang")) {
    return PROVINCE_IMAGES["Kiên Giang"];
  }
  if (destination.includes("Vũng Tàu")) {
    return PROVINCE_IMAGES["Bà Rịa - Vũng Tàu"];
  }
  for (const [key, url] of Object.entries(PROVINCE_IMAGES)) {
    if (destination.toLowerCase().includes(key.toLowerCase()) || key.toLowerCase().includes(destination.toLowerCase())) {
      return url;
    }
  }


  return DEFAULT_TOUR_IMAGE;
};

export const getHeroImage = (tour) => {
  if (tour.hero_image) return tour.hero_image;
  if (tour.images && tour.images.length > 0) {
    return `http://localhost:5000${tour.images[0]}`;
  }
  const dest = tour.destination || tour.city_name || "";
  return getProvinceImage(dest);



};

export default function TourDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [tour, setTour] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [departureDate, setDepartureDate] = useState("");

  const todayStr = new Date().toLocaleDateString('en-CA');

  const handleBookTour = () => {
    if (!departureDate) {
      toast.error("Vui lòng chọn ngày khởi hành!");
      return;
    }

    if (departureDate < todayStr) {
      toast.error("Không thể đặt tour vào ngày trong quá khứ!");
      return;
    }

    navigate(`/book/${id}?date=${departureDate}`);
  };

  useEffect(() => {
    const fetchTour = async () => {
      try {
        setLoading(true);
        // Determine if it's an AI tour
        const isAiTour = id.includes("_") || id.length !== 24;
        if (isAiTour) {
          const res = await abcToursService.getById(id);
          if (res.success && res.data) {
            setTour(res.data);
          } else {
            setError("Không tìm thấy tour");
          }
        } else {
          const data = await tourService.getTourById(id);
          if (data.success) {
            setTour(data.data);
          } else {
            setTour(data);
          }
        }
      } catch (err) {
        setError("Không thể tải thông tin chi tiết của tour");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchTour();
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-[50vh]">
        <div className="h-10 w-10 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
      </div>
    );
  }

  if (error || !tour) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] text-center">
        <h2 className="text-2xl font-bold text-slate-800 mb-4">{error || "Tour not found"}</h2>
        <Link to="/" className="text-primary hover:underline font-medium">
          Quay lại trang chủ
        </Link>
      </div>
    );
  }

  const formatPrice = (price) => {
    return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(price);
  };

  const mainImage = getHeroImage(tour);
  const displayPrice = tour.total_cost ? calculateBusinessPrice(tour) : (tour.price || 0);
  const durationText = tour.num_days 
    ? `${tour.num_days} Ngày ${tour.nights || (tour.num_days - 1)} Đêm` 
    : `${tour.duration}N${tour.duration - 1}Đ`;
  const locationText = tour.destination || tour.location || "";
  const maxGroupText = tour.maxGroupSize ? `Tối đa ${tour.maxGroupSize} khách` : "Tối đa 10 khách";
  const descText = tour.description || `Lịch trình chi tiết khám phá ${locationText} trong ${tour.num_days || tour.duration} ngày ${tour.nights || (tour.num_days ? tour.num_days - 1 : 0)} đêm tối ưu bằng thuật toán AI (BSCO).`;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="flex flex-wrap gap-2 mb-6">
        <Link
          className="text-[#617d89] text-sm font-medium hover:text-primary transition-colors"
          to="/"
        >
          Trang chủ
        </Link>
        <span className="text-[#617d89] text-sm font-medium">/</span>
        <span className="text-[#111618] text-sm font-medium">
          {tour.title}
        </span>
      </div>
      
      <div className="flex flex-wrap justify-between gap-3 mb-4">
        <h1 className="text-[#111618] text-3xl md:text-4xl font-black leading-tight tracking-[-0.033em]">
          {tour.title}
        </h1>
      </div>
      
      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 text-sm text-[#617d89] mb-8">
        <div className="flex items-center gap-2">
          <span className="material-symbols-outlined text-primary">schedule</span>
          <span className="font-medium text-slate-700">{durationText}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="material-symbols-outlined text-primary">location_on</span>
          <span className="font-medium text-slate-700">{locationText}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="material-symbols-outlined text-primary">group</span>
          <span className="font-medium text-slate-700">{maxGroupText}</span>
        </div>
      </div>
      
      <div className="w-full rounded-2xl overflow-hidden mb-12 h-[400px] md:h-[500px]">
        <div
          className="w-full h-full bg-center bg-no-repeat bg-cover hover:scale-105 transition-transform duration-700"
          style={{ backgroundImage: `url("${mainImage}")` }}
        ></div>
      </div>
      
      <div className="flex flex-col lg:flex-row gap-10">
        <div className="w-full lg:w-2/3">
          <div className="pb-3 sticky top-[73px] bg-white z-40">
            <div className="flex border-b border-[#dbe2e6] gap-8">
              <button className="flex flex-col items-center justify-center border-b-[3px] border-b-primary text-primary pb-3 pt-4">
                <p className="text-sm font-bold leading-normal tracking-[0.015em]">
                  Lịch trình
                </p>
              </button>
            </div>
          </div>
          
          <div className="mt-8">
            <div className="prose prose-slate max-w-none text-slate-700 leading-relaxed">
              <p className="mb-6 whitespace-pre-wrap">{descText}</p>
            </div>

            {/* Standard tour itinerary */}
            {tour.itinerary && tour.itinerary.length > 0 && (
               <div className="mt-10 divide-y divide-slate-100">
                  {tour.itinerary.map((dayPlan, index) => (
                    <div key={index} className="py-8 first:pt-0">
                      <h3 className="text-xl font-bold text-primary flex items-center gap-2 mb-4">
                        <span className="material-symbols-outlined">calendar_today</span>
                        Ngày {dayPlan.day} - {dayPlan.title}
                      </h3>
                      <div className="pl-8 text-slate-600 leading-relaxed whitespace-pre-wrap">
                        {dayPlan.details}
                      </div>
                    </div>
                  ))}
               </div>
            )}

            {/* AI optimized tour route plan */}
            {tour.route_plan && tour.route_plan.length > 0 && (
               <div className="mt-10 space-y-12">
                  {tour.route_plan.map((dayPlan, index) => (
                    <div key={index} className="border border-slate-100 rounded-2xl p-6 bg-slate-50/30 hover:bg-slate-50/70 transition-colors">
                      <h3 className="text-xl font-bold text-primary flex items-center gap-3 border-b border-slate-100 pb-4 mb-6">
                        <span className="w-8 h-8 rounded-full bg-primary text-white font-extrabold flex items-center justify-center text-sm">
                          {dayPlan.day || (index + 1)}
                        </span>
                        <span>Ngày {dayPlan.day || (index + 1)}</span>
                      </h3>
                      
                      <div className="relative pl-8 space-y-8 before:absolute before:inset-y-0 before:left-[11px] before:w-[2px] before:bg-slate-100">
                        {(dayPlan.timeline || dayPlan.stops || []).map((item, pIndex) => {
                          const isHotel = item.type === "Hotel";
                          const isTravel = item.type === "Travel";
                          const isLunch = item.type === "Lunch" || item.type === "Dining";
                          
                          if (isTravel) return null;
                          
                          return (
                            <div key={pIndex} className="relative">
                              <div className={`absolute -left-[37px] top-1 h-5 w-5 rounded-full border-4 border-white shadow-sm z-10 ${
                                isHotel ? "bg-amber-500" : isLunch ? "bg-teal-500" : "bg-primary"
                              }`}></div>
                              <div className="bg-white rounded-xl shadow-sm border border-slate-100 p-5 hover:shadow-md transition-shadow">
                                <div className="flex justify-between items-start gap-4">
                                  <div className="min-w-0 flex-grow">
                                    <span className="text-xs font-bold text-slate-400 block tracking-wide mb-1">{item.time}</span>
                                    <h4 className="font-bold text-slate-800 text-base">{item.location || item.name}</h4>
                                    <p className="text-slate-600 mt-1 text-sm">{item.activity}</p>
                                    {item.description && <p className="text-slate-500 mt-1.5 text-xs leading-relaxed">{item.description}</p>}
                                  </div>
                                  {item.type && (
                                    <span className={`flex-shrink-0 text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider ${
                                      isHotel ? "bg-amber-100 text-amber-700" :
                                      isLunch ? "bg-teal-100 text-teal-700" :
                                      "bg-primary/10 text-primary"
                                    }`}>
                                      {item.type === "Visit" ? "Tham quan" :
                                       item.type === "Hotel" ? "Khách sạn" :
                                       item.type === "Lunch" || item.type === "Dining" ? "Ăn uống" : item.type}
                                    </span>
                                  )}
                                </div>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  ))}
               </div>
            )}
          </div>
        </div>
        
        <div className="w-full lg:w-1/3">
          <div className="sticky top-28">
            <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-xl shadow-slate-200/50">
              <p className="text-sm font-medium text-[#617d89]">Giá tour trọn gói</p>
              <p className="text-3xl font-bold text-primary mb-6">
                {formatPrice(displayPrice)}
                <span className="text-lg font-medium text-[#617d89]">
                  /khách
                </span>
              </p>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-bold text-slate-700 mb-1.5" htmlFor="departure-date">
                    Ngày khởi hành dự kiến
                  </label>
                  <input
                    className="w-full rounded-xl border-slate-300 focus:border-primary focus:ring-primary h-12 px-4 border bg-slate-50 font-medium"
                    id="departure-date"
                    type="date"
                    min={todayStr}
                    value={departureDate}
                    onChange={(e) => setDepartureDate(e.target.value)}
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-bold text-slate-700 mb-1.5" htmlFor="adults">
                      Người lớn
                    </label>
                    <input
                      className="w-full rounded-xl border-slate-300 focus:border-primary focus:ring-primary h-12 px-4 border bg-slate-50 font-medium"
                      id="adults"
                      type="number"
                      min="1"
                      defaultValue="2"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-bold text-slate-700 mb-1.5" htmlFor="children">
                      Trẻ em
                    </label>
                    <input
                      className="w-full rounded-xl border-slate-300 focus:border-primary focus:ring-primary h-12 px-4 border bg-slate-50 font-medium"
                      id="children"
                      type="number"
                      min="0"
                      defaultValue="0"
                    />
                  </div>
                </div>
              </div>
              
              <button
                onClick={handleBookTour}
                className="mt-8 w-full flex cursor-pointer items-center justify-center overflow-hidden rounded-xl h-14 px-6 bg-primary text-white text-base font-bold leading-normal tracking-wide shadow-lg shadow-primary/30 hover:bg-primary/90 hover:shadow-primary/40 hover:-translate-y-0.5 transition-all"
              >
                Đặt Tour Ngay
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};


