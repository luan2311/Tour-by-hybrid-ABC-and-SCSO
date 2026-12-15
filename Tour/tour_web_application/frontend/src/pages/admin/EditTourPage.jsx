import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { abcToursService } from "../../services/api";
import { toast } from "react-hot-toast";

const PROVINCE_IMAGES = {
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

const DEFAULT_TOUR_IMAGE = "https://images.unsplash.com/photo-1528127269322-539801943592?auto=format&fit=crop&w=800&q=80";

const getHeroImage = (tour) => {
  if (!tour) return DEFAULT_TOUR_IMAGE;
  if (tour.hero_image) return tour.hero_image;
  const dest = tour.destination || tour.city_name || "";
  if (PROVINCE_IMAGES[dest]) return PROVINCE_IMAGES[dest];
  const shortDest = dest.replace(/^(Thành phố |Tỉnh )/, "");
  if (PROVINCE_IMAGES[shortDest]) return PROVINCE_IMAGES[shortDest];
  return DEFAULT_TOUR_IMAGE;
};

export default function EditTourPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [tour, setTour] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchTour = async () => {
      try {
        const data = await abcToursService.getById(decodeURIComponent(id));
        if (data.success) setTour(data.data);
        else toast.error("Không tìm thấy tour");
      } catch (err) {
        toast.error("Không thể tải thông tin tour");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchTour();
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="h-12 w-12 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
      </div>
    );
  }

  if (!tour) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] text-center">
        <span className="material-symbols-outlined text-5xl text-slate-300 mb-4">error_outline</span>
        <h2 className="text-2xl font-bold text-slate-700 mb-2">Không tìm thấy tour</h2>
        <button onClick={() => navigate(-1)} className="text-primary font-medium hover:underline">
          Quay lại
        </button>
      </div>
    );
  }

  const nights = tour.nights ?? (tour.num_days ? tour.num_days - 1 : 0);

  return (
    <div className="max-w-[1600px] mx-auto w-full font-['Manrope']">
      {/* Page Header */}
      <div className="px-12 pt-12 pb-6 flex justify-between items-end">
        <div>
          <nav className="flex items-center gap-2 text-outline mb-2 uppercase tracking-widest font-label text-[10px]">
            <span>Tour Manager</span>
            <span className="material-symbols-outlined text-[12px]">chevron_right</span>
            <span className="text-primary font-bold">Chi tiết Tour</span>
          </nav>
          <h2 className="text-4xl font-extrabold text-slate-900 tracking-tight">
            {tour.title}
          </h2>
          <p className="text-slate-500 text-sm mt-1">
            Tour ID: <code className="text-primary bg-primary/10 px-1.5 py-0.5 rounded text-xs">{tour.id}</code>
          </p>
        </div>
        <div className="flex gap-4">
          <button
            onClick={() => navigate(-1)}
            className="px-8 py-3 rounded-xl font-bold text-on-surface hover:bg-surface-container transition-colors"
          >
            Quay lại
          </button>
        </div>
      </div>

      <div className="px-12 pb-24 grid grid-cols-12 gap-8 items-start">
        {/* Left: Itinerary / Route Plan */}
        <div className="col-span-12 lg:col-span-8 space-y-6">
          {/* Tour Info */}
          <section className="bg-surface-container-lowest p-6 rounded-xl shadow-sm grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-primary/5 rounded-xl p-4 text-center">
              <p className="text-xs font-bold text-outline uppercase tracking-wider mb-1">Điểm đến</p>
              <p className="text-lg font-extrabold text-primary">{tour.destination || tour.city_name}</p>
            </div>
            <div className="bg-primary/5 rounded-xl p-4 text-center">
              <p className="text-xs font-bold text-outline uppercase tracking-wider mb-1">Số ngày</p>
              <p className="text-lg font-extrabold text-primary">{tour.num_days || tour.days}N{nights}Đ</p>
            </div>
            <div className="bg-primary/5 rounded-xl p-4 text-center">
              <p className="text-xs font-bold text-outline uppercase tracking-wider mb-1">Độ tối ưu</p>
              <p className="text-lg font-extrabold text-primary">
                {tour.fitness ? tour.fitness.toFixed(2) : "—"}
              </p>
            </div>
            <div className="bg-primary/5 rounded-xl p-4 text-center">
              <p className="text-xs font-bold text-outline uppercase tracking-wider mb-1">Chi phí</p>
              <p className="text-base font-extrabold text-primary">
                {tour.total_cost
                  ? new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" }).format(tour.total_cost)
                  : "Tính theo lịch trình"}
              </p>
            </div>
          </section>

          {/* Route Plan / Itinerary */}
          <section className="space-y-4">
            <h3 className="text-xl font-bold flex items-center gap-3">
              <span className="material-symbols-outlined text-primary" style={{ fontVariationSettings: "'FILL' 1" }}>route</span>
              Lịch Trình Chi Tiết (BSCO)
            </h3>

            {/* Handle route_plan format (from optimizer.py) */}
            {tour.route_plan && tour.route_plan.map((dayPlan, dIdx) => (
              <div key={dIdx} className="bg-surface-container-lowest rounded-xl shadow-sm overflow-hidden">
                <div className="bg-primary px-6 py-4 flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-white text-primary font-extrabold flex items-center justify-center text-sm">
                    {dayPlan.day}
                  </div>
                  <h4 className="text-white font-bold">Ngày {dayPlan.day}</h4>
                </div>
                <div className="divide-y divide-slate-100">
                  {(dayPlan.timeline || dayPlan.stops || []).map((item, iIdx) => {
                    const isHotel = item.type === "Hotel";
                    const isTravel = item.type === "Travel";
                    return (
                      <div key={iIdx} className={`px-6 py-4 flex gap-4 items-start ${isTravel ? "bg-slate-50/50" : ""}`}>
                        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center mt-0.5 ${
                          isHotel ? "bg-amber-100" : isTravel ? "bg-slate-200" : "bg-primary/10"
                        }`}>
                          <span className={`material-symbols-outlined text-[14px] ${
                            isHotel ? "text-amber-600" : isTravel ? "text-slate-500" : "text-primary"
                          }`}>
                            {isHotel ? "hotel" : isTravel ? "directions_car" : "location_on"}
                          </span>
                        </div>
                        <div className="flex-grow min-w-0">
                          <p className="text-[11px] font-bold text-outline uppercase tracking-wider">
                            {item.time}
                          </p>
                          <p className="font-semibold text-on-surface mt-0.5">
                            {item.location || item.name}
                          </p>
                          {item.activity && !isHotel && (
                            <p className="text-sm text-slate-500 mt-0.5">{item.activity}</p>
                          )}
                          {item.description && (
                            <p className="text-sm text-slate-500 mt-0.5">{item.description}</p>
                          )}
                        </div>
                        {item.type && (
                          <span className={`flex-shrink-0 text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider ${
                            isHotel  ? "bg-amber-100 text-amber-700" :
                            isTravel ? "bg-slate-200 text-slate-600" :
                            "bg-primary/10 text-primary"
                          }`}>
                            {item.type === "Visit" ? "Tham quan" :
                             item.type === "Travel" ? "Di chuyển" :
                             item.type === "Hotel" ? "Khách sạn" :
                             item.type === "Wait" ? "Chờ" : item.type}
                          </span>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}

            {/* Handle itinerary format (from abc_tour.py tours_output) */}
            {tour.itinerary && tour.itinerary.map((dayPlan, dIdx) => (
              <div key={dIdx} className="bg-surface-container-lowest rounded-xl shadow-sm overflow-hidden">
                <div className="bg-primary px-6 py-4 flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-white text-primary font-extrabold flex items-center justify-center text-sm">
                    {dayPlan.day}
                  </div>
                  <h4 className="text-white font-bold">Ngày {dayPlan.day}</h4>
                </div>
                <div className="divide-y divide-slate-100">
                  {(dayPlan.stops || []).map((stop, sIdx) => (
                    <div key={sIdx} className="px-6 py-4 flex gap-4 items-start">
                      <div className="flex-shrink-0 mt-0.5 text-center w-14">
                        <span className="text-xs font-bold text-primary">{stop.arrive !== "--" ? stop.arrive : "Khởi hành"}</span>
                        {stop.depart !== "--" && <span className="block text-[10px] text-slate-400">{stop.depart}</span>}
                      </div>
                      <div className="flex-grow">
                        <p className="font-semibold text-on-surface">{stop.name}</p>
                        {stop.description && <p className="text-sm text-slate-500 mt-0.5">{stop.description}</p>}
                        {stop.cost > 0 && (
                          <p className="text-xs text-primary font-bold mt-1">
                            {new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" }).format(stop.cost)}
                          </p>
                        )}
                      </div>
                      {stop.category && (
                        <span className="flex-shrink-0 text-[10px] font-bold px-2 py-0.5 rounded-full bg-primary/10 text-primary uppercase tracking-wider">
                          {stop.category}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </section>
        </div>

        {/* Right: Tour Summary */}
        <div className="col-span-12 lg:col-span-4 space-y-6 lg:sticky lg:top-24">
          {(tour.hero_image || PROVINCE_IMAGES[tour.destination || tour.city_name]) && (
            <div className="rounded-xl overflow-hidden aspect-video shadow-md border border-outline-variant/10">
              <img 
                src={getHeroImage(tour)} 
                alt={tour.title} 
                className="w-full h-full object-cover" 
                onError={(e) => { e.target.src = DEFAULT_TOUR_IMAGE; }}
              />
            </div>
          )}

          <div className="bg-surface-container-lowest p-6 rounded-xl shadow-sm space-y-4">
            <h3 className="text-lg font-bold">Thông tin tour</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-slate-500">Thuật toán</span>
                <span className="font-bold text-primary">BSCO</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Điểm đến</span>
                <span className="font-bold">{tour.destination || tour.city_name}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Thời gian</span>
                <span className="font-bold">{tour.num_days || tour.days} ngày {nights} đêm</span>
              </div>
              {tour.total_distance && (
                <div className="flex justify-between">
                  <span className="text-slate-500">Tổng quãng đường</span>
                  <span className="font-bold">{tour.total_distance.toFixed(1)} km</span>
                </div>
              )}
              {tour.generated_at && (
                <div className="flex justify-between">
                  <span className="text-slate-500">Tạo lúc</span>
                  <span className="font-bold text-xs text-slate-600">
                    {new Date(tour.generated_at).toLocaleString("vi-VN")}
                  </span>
                </div>
              )}
            </div>
          </div>

          <div className="p-5 bg-primary/5 border border-primary/10 rounded-xl">
            <p className="text-xs font-bold text-primary uppercase tracking-widest mb-2">
              Lưu ý
            </p>
            <p className="text-xs text-slate-500 leading-relaxed">
              Tour này được tạo tự động bởi thuật toán BSCO. 
              Lịch trình đã được tối ưu hóa về khoảng cách và thời gian theo ràng buộc thực tế.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
