import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import TourCard from "../components/common/TourCard";
import { tourService, abcToursService } from "../services/api";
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

const getHeroImage = (tour) => {
  if (tour.hero_image) return tour.hero_image;
  if (tour.images && tour.images.length > 0) {
    return `http://localhost:5000${tour.images[0]}`;
  }
  const dest = tour.destination || tour.city_name || "";
  if (PROVINCE_IMAGES[dest]) return PROVINCE_IMAGES[dest];
  const shortDest = dest.replace(/^(Thành phố |Tỉnh )/, "");
  if (PROVINCE_IMAGES[shortDest]) return PROVINCE_IMAGES[shortDest];
  return DEFAULT_TOUR_IMAGE;
};

export default function HomePage() {
  const [tours, setTours] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [loading, setLoading] = useState(true);
  const [searchTourName, setSearchTourName] = useState("");
  const [selectedDuration, setSelectedDuration] = useState("Tất cả");
  const navigate = useNavigate();

  useEffect(() => {
    const fetchTours = async () => {
      try {
        // Try AI-generated tours first
        const abcData = await abcToursService.getAll();
        if (abcData.success && abcData.data && abcData.data.length > 0) {
          setTours(abcData.data);
        } else {
          // Fallback to MongoDB tours
          const data = await tourService.getTours();
          if (data.success) setTours(data.data);
          else setTours(data);
        }
      } catch (error) {
        // Fallback to MongoDB
        try {
          const data = await tourService.getTours();
          if (data.success) setTours(data.data);
        } catch (e) {
          console.error("Failed to fetch tours:", e);
          toast.error("Không thể tải danh sách tour. Vui lòng thử lại sau.");
        }
      } finally {
        setLoading(false);
      }
    };
    fetchTours();
  }, []);

  const handleSearch = () => {
    if (!searchTerm.trim()) {
      toast.error("Vui lòng nhập địa điểm bạn muốn tìm kiếm");
      return;
    }
    navigate(`/ai-tour?destination=${encodeURIComponent(searchTerm)}`);
  };

  const formatPrice = (price) => {
    return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(price);
  };

  const formatDuration = (days) => {
    if (!days) return "Trong ngày";
    if (days === 1) return "Trong ngày";
    return `${days}N${days - 1}Đ`;
  };

  const filteredTours = (tours || []).filter((tour) => {
    // Tour Name / Destination Search Filter
    const matchesSearch =
      !searchTourName ||
      (tour.title && tour.title.toLowerCase().includes(searchTourName.toLowerCase())) ||
      (tour.destination && tour.destination.toLowerCase().includes(searchTourName.toLowerCase())) ||
      (tour.city_name && tour.city_name.toLowerCase().includes(searchTourName.toLowerCase()));

    // Duration Filter
    let matchesDuration = true;
    if (selectedDuration !== "Tất cả") {
      const days = tour.num_days || tour.days || tour.duration;
      if (selectedDuration === "3 ngày 2 đêm") matchesDuration = days === 3;
      else if (selectedDuration === "2 ngày 1 đêm") matchesDuration = days === 2;
      else if (selectedDuration === "Trong ngày") matchesDuration = days === 1;
    }

    return matchesSearch && matchesDuration;
  });

  return (
    <>
      <div className="@container">
        <div className="@[480px]:p-0">
          <div
            className="relative flex min-h-[480px] flex-col gap-6 bg-cover bg-center bg-no-repeat @[480px]:gap-8 @[480px]:rounded-xl items-center justify-center p-4 overflow-hidden"
            style={{
              backgroundImage:
                'linear-gradient(rgba(0, 0, 0, 0.1) 0%, rgba(0, 0, 0, 0.4) 100%), url("https://lh3.googleusercontent.com/aida-public/AB6AXuDTSqBR0t7JuPVW20Bh7soGw2i_JA0lD-wu8imifMJY47GX-_WH9TAUe9nLFKdjmTWXi6ke2h-ITfY0SSyAhZarosqzpEFUh6hsd4HdO2p4KqjBmDPTHTxeQgZ2SANjUFjTlDlZr3WwsUk3udEiYU6dB-Jd6YFatPaAQQD-vOha8Ct9nPq4ATbwPoz6tkz1OHBr1I6pkBSeHBgzswOICFttcBgx5hjEqpUcG6sWnVD7XlI9P_DneUgZFJfoAsCi2PAWtp6iaAuBgh1S")',
            }}
          >
            <div className="flex flex-col gap-2 text-center text-white z-10">
              <h1 className="text-4xl font-black leading-tight tracking-tighter @[480px]:text-6xl">
                Khám Phá Việt Nam
              </h1>
              <h2 className="text-base font-normal leading-normal @[480px]:text-lg">
                Hành Trình Của Bạn Bắt Đầu Từ Đây
              </h2>
            </div>
            <label className="flex flex-col min-w-40 h-14 w-full max-w-[560px] @[480px]:h-16 z-10">
              <div className="flex w-full flex-1 items-stretch rounded-xl h-full shadow-lg">
                <div className="text-slate-500 flex bg-white items-center justify-center pl-4 rounded-l-xl border-r-0">
                  <span className="material-symbols-outlined">search</span>
                </div>
                <input
                  className="form-input flex w-full min-w-0 flex-1 resize-none overflow-hidden rounded-none text-slate-900 focus:outline-0 focus:ring-0 border-none bg-white h-full placeholder:text-slate-500 px-2 text-base font-normal leading-normal"
                  placeholder="Tìm kiếm điểm đến bằng thuật toán AI (VD: Da Lat)..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') handleSearch();
                  }}
                />
                <div className="flex items-center justify-center rounded-r-xl border-l-0 bg-white pr-2">
                  <button 
                    onClick={handleSearch}
                    className="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-5 @[480px]:h-12 bg-primary text-white text-base font-bold leading-normal tracking-wide hover:bg-opacity-90 transition-colors"
                  >
                    <span className="truncate">Tìm bằng AI</span>
                  </button>
                </div>
              </div>
            </label>
          </div>
        </div>
      </div>
      <section className="mt-12">
        <div className="px-4">
          <h2 className="text-[22px] font-bold leading-tight tracking-tight">
            Khám Phá Các Tour Du Lịch Phổ Biến
          </h2>
          <p className="text-slate-500 mt-1">
            Lọc kết quả để tìm hành trình hoàn hảo cho bạn.
          </p>
        </div>
        <div className="mt-6 flex flex-wrap gap-x-8 gap-y-6 px-4">
          <div className="flex-grow max-w-md">
            <h3 className="font-bold mb-3 text-slate-500 text-sm uppercase tracking-wider">
              Tìm kiếm Tour
            </h3>
            <div className="relative flex items-center">
              <span className="material-symbols-outlined absolute left-4 text-slate-400 select-none">search</span>
              <input
                type="text"
                placeholder="Nhập tên tour hoặc điểm đến..."
                value={searchTourName}
                onChange={(e) => setSearchTourName(e.target.value)}
                className="w-full h-11 pl-11 pr-4 bg-white border border-slate-200 rounded-full text-sm focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-all placeholder:text-slate-400"
              />
            </div>
          </div>
          <div>
            <h3 className="font-bold mb-3 text-slate-500 text-sm uppercase tracking-wider">
              Loại Tour
            </h3>
            <div className="flex gap-2 flex-wrap">
              {["Tất cả", "3 ngày 2 đêm", "2 ngày 1 đêm", "Trong ngày"].map((dur) => (
                <button
                  key={dur}
                  onClick={() => setSelectedDuration(dur)}
                  className={`flex h-9 items-center justify-center rounded-full px-4 border transition-colors text-sm font-medium ${
                    selectedDuration === dur
                      ? "bg-primary text-white border-primary"
                      : "bg-white border-slate-200 hover:bg-slate-50"
                  }`}
                >
                  {dur}
                </button>
              ))}
            </div>
          </div>
        </div>
      </section>
      <section className="mt-8">
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6 p-4">
          {loading ? (
            <div className="col-span-full py-12 flex justify-center">
              <div className="h-10 w-10 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
            </div>
          ) : filteredTours && filteredTours.length > 0 ? (
            filteredTours.map((tour) => (
              <TourCard
                key={tour.id || tour._id}
                id={tour.id || tour._id}
                title={tour.title}
                subtitle={tour.destination
                  ? `${tour.destination} • ${tour.num_days || tour.days}N`
                  : formatDuration(tour.duration)}
                price={tour.total_cost ? formatPrice(calculateBusinessPrice(tour)) : (tour.price ? formatPrice(tour.price) : "Liên hệ")}
                imageUrl={getHeroImage(tour)}
                altText={tour.title}
                linkTo={`/tour/${tour.id || tour._id}`}
              />
            ))
          ) : (
             <div className="col-span-full py-12 text-center text-slate-500">
               Không tìm thấy tour nào trong cơ sở dữ liệu.
             </div>
          )}
        </div>
      </section>
    </>
  );
}
