import { useState, useEffect } from "react";
import { abcToursService, tourService } from "../../services/api";
import { toast } from "react-hot-toast";
import { getProvinceImage } from "../TourDetailPage";

// List of provinces supported (63 provinces/cities of Vietnam + popular tourist cities)
const PROVINCES = [
  "Thành phố Bắc Ninh", "Thành phố Cần Thơ", "Thành phố Đà Nẵng", "Thành phố Đồng Nai",
  "Thành phố Hà Nội", "Thành phố Hải Phòng", "Thành phố Hồ Chí Minh", "Thành phố Huế",
  "Thành phố Quảng Ninh", "Tỉnh An Giang", "Tỉnh Cao Bằng", "Tỉnh Cà Mau",
  "Tỉnh Đắk Lắk", "Tỉnh Điện Biên", "Tỉnh Đồng Tháp", "Tỉnh Gia Lai",
  "Tỉnh Hà Tĩnh", "Tỉnh Hưng Yên", "Tỉnh Khánh Hòa", "Tỉnh Lai Châu",
  "Tỉnh Lâm Đồng", "Tỉnh Lạng Sơn", "Tỉnh Lào Cai", "Tỉnh Nghệ An",
  "Tỉnh Ninh Bình", "Tỉnh Phú Thọ", "Tỉnh Quảng Ngãi", "Tỉnh Quảng Trị",
  "Tỉnh Sơn La", "Tỉnh Tây Ninh", "Tỉnh Thái Nguyên", "Tỉnh Thanh Hóa",
  "Tỉnh Tuyên Quang", "Tỉnh Vĩnh Long"
];

const DAYS_OPTIONS = [
  { value: 1, label: "1 ngày (trong ngày)" },
  { value: 2, label: "2 ngày 1 đêm" },
  { value: 3, label: "3 ngày 2 đêm" },
];

const THEMES = [
  { value: "all", label: "Tất cả (Mặc định)", icon: "travel_explore" },
  { value: "tam_linh", label: "Tâm linh & Hành hương", icon: "temple_buddhist" },
  { value: "thien_nhien", label: "Thiên nhiên, Hang động & Sinh thái", icon: "forest" },
  { value: "lich_su", label: "Lịch sử, Bảo tàng & Làng nghề", icon: "history_edu" },
  { value: "bien", label: "Biển & Đảo", icon: "beach_access" },
  { value: "vui_choi", label: "Vui chơi, Chợ & Khám phá", icon: "attractions" },
];

const THEME_LABELS = THEMES.reduce((acc, t) => { acc[t.value] = t.label; return acc; }, {
  "hành_hương": "Hành hương",
  "thiên_nhiên": "Thiên nhiên",
  "bảo_tàng": "Bảo tàng",
  "lịch_sử": "Lịch sử",
  "biển": "Biển"
});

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

export default function ManageTours() {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [tours, setTours] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [destination, setDestination] = useState(PROVINCES[0]);
  const [numDays, setNumDays] = useState(3);
  const [selectedTheme, setSelectedTheme] = useState("all");
  const [selectedTourForDetails, setSelectedTourForDetails] = useState(null);
  const [selectedTourForDelete, setSelectedTourForDelete] = useState(null);
  const [selectedDayIndex, setSelectedDayIndex] = useState(0);
  const [hasError, setHasError] = useState(false); // New state for error
  
  // Required places multi-select
  const [requiredPlaces, setRequiredPlaces] = useState([]);
  const [requiredPlaceInput, setRequiredPlaceInput] = useState("");
  const [poiSuggestions, setPoiSuggestions] = useState([]);
  const [loadingSuggestions, setLoadingSuggestions] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);

  // Hotel selector
  const [hotels, setHotels] = useState([]);
  const [selectedHotelId, setSelectedHotelId] = useState(null);
  const [loadingHotels, setLoadingHotels] = useState(false);

  const fetchHotels = async (dest) => {
    if (!dest) return;
    setLoadingHotels(true);
    try {
      const res = await abcToursService.getHotels(dest);
      if (res.success && res.data) {
        setHotels(res.data);
        if (res.data.length > 0) {
          setSelectedHotelId(res.data[0].id);
        } else {
          setSelectedHotelId(null);
        }
      }
    } catch (err) {
      console.error("Lỗi khi tải danh sách khách sạn:", err);
    } finally {
      setLoadingHotels(false);
    }
  };

  useEffect(() => {
    if (destination) {
      fetchHotels(destination);
    }
  }, [destination]);
  
  const fetchTours = async () => {
    setLoading(true);
    setHasError(false); // Reset error state on new fetch attempt
    try {
      const data = await abcToursService.getAll();
      if (data.success) {
        setTours(data.data || []);
      } else {
        // If success is false but no error thrown, still an issue
        console.error("Failed to load ABC tours, success was false:", data);
        setHasError(true);
        setTours([]); // Clear tours on error
      }
    } catch (err) {
      console.error("Failed to load ABC tours from ABC service:", err);
      // Fallback: try MongoDB tours
      try {
        const fallback = await tourService.getTours();
        if (fallback.success) setTours(fallback.data || []); // Fallback success
      } catch (e) {
        toast.error("Không thể tải danh sách tour");
        setHasError(true); // Set error if fallback also fails
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchTours(); }, []);

  // Fetch POI suggestions for autocomplete
  const fetchPoiSuggestions = async (query) => {
    if (!query || query.length < 2) {
      setPoiSuggestions([]);
      return;
    }
    
    setLoadingSuggestions(true);
    try {
      console.log(`[FRONTEND] fetchPoiSuggestions called: destination=${destination}, query=${query}`);
      const res = await abcToursService.getPois(destination, "all", query);
      console.log("[FRONTEND] POI suggestions response:", res);
      
      if (res.success && res.data) {
        console.log("[FRONTEND] POI data:", res.data);
        // Filter out already selected places
        const selectedNames = requiredPlaces.map(p => p.name.toLowerCase());
        const filtered = res.data.filter(poi => !selectedNames.includes(poi.name.toLowerCase()));
        console.log("[FRONTEND] Filtered suggestions:", filtered);
        setPoiSuggestions(filtered);
      }
    } catch (err) {
      console.error("[FRONTEND] Error fetching POI suggestions:", err);
    } finally {
      setLoadingSuggestions(false);
    }
  };

  const addRequiredPlace = (poi) => {
    setRequiredPlaces([...requiredPlaces, { name: poi.name, type: poi.type, theme: poi.theme }]);
    setRequiredPlaceInput("");
    setPoiSuggestions([]);
    setShowSuggestions(false);
  };

  const removeRequiredPlace = (index) => {
    setRequiredPlaces(requiredPlaces.filter((_, i) => i !== index));
  };

  const handleGenerate = async () => {
    if (!destination || !numDays) {
      toast.error("Vui lòng chọn điểm đến và số ngày");
      return;
    }
    setGenerating(true);
    try {
      toast.loading(`Thuật toán BSCO đang tối ưu tour ${destination}...`, { id: "gen" });
      
      const requiredPlaceParam = requiredPlaces.length > 0
        ? requiredPlaces.map(p => p.name)
        : "";
      
      // Dùng ảnh tỉnh thành tương ứng từ PROVINCE_IMAGES của TourDetailPage
      const heroImage = getProvinceImage(destination);
      const result = await abcToursService.generate(
        destination,
        numDays,
        "all",
        requiredPlaceParam,
        selectedTheme,
        selectedHotelId,
        null,
        heroImage
      );
      if (result.success) {
        toast.success(`Đã tạo tour ${destination} thành công!`, { id: "gen" });
        setShowCreateModal(false);
        setRequiredPlaces([]);
        setRequiredPlaceInput("");
        setSelectedTheme("all");
        await fetchTours();
      }
    } catch (err) {
      toast.error(err?.response?.data?.message || "Lỗi khi chạy thuật toán", { id: "gen" });
    } finally {
      setGenerating(false);
    }
  };

  const handleDelete = (tour) => {
    setSelectedTourForDelete(tour);
  };

  const confirmDelete = async () => {
    if (!selectedTourForDelete) return;
    try {
      const result = await abcToursService.deleteTour(selectedTourForDelete.id);
      if (result.success) {
        toast.success("Đã xóa tour thành công");
        setSelectedTourForDelete(null);
        await fetchTours();
      }
    } catch (err) {
      toast.error(err?.response?.data?.message || "Lỗi khi xóa tour");
    }
  };


  const formatCost = (cost) => {
    if (!cost) return "Chưa cập nhật";
    return new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" }).format(cost);
  };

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

    // 1. Chi phí ước tính trực tiếp: Di chuyển (km xe) + Vé tham quan thực tế
    const directCost = cost;
    // 2. Chi phí ăn uống trọn gói (bữa trưa tiêu chuẩn: 150,000đ/ngày)
    const mealsCost = days * 150000;
    // 3. Chi phí lưu trú khách sạn (450,000đ/đêm/khách cho tour có qua đêm)
    const hotelCost = nights * 450000;
    // 4. Phí dịch vụ điều hành, hướng dẫn viên suốt tuyến & bảo hiểm du lịch (150,000đ/ngày)
    const serviceCost = days * 150000;

    // Giá vốn toàn phần (Base Cost)
    const baseCost = directCost + mealsCost + hotelCost + serviceCost;
    // 5. Biên lợi nhuận định mức doanh nghiệp lữ hành (18%) + thuế phí
    const finalPrice = baseCost * 1.18;

    return Math.ceil(finalPrice / 10000) * 10000;
  };


  const getHeroImage = (tour) => {
    if (tour.hero_image) return tour.hero_image;
    const dest = tour.destination || tour.city_name || "";
    if (PROVINCE_IMAGES[dest]) return PROVINCE_IMAGES[dest];
    const shortDest = dest.replace(/^(Thành phố |Tỉnh )/, "");
    if (PROVINCE_IMAGES[shortDest]) return PROVINCE_IMAGES[shortDest];
    return DEFAULT_TOUR_IMAGE;
  };

  return (
    <div className="flex-1 max-w-[1600px] mx-auto w-full font-['Manrope']">
      {/* Header Section */}
      <div className="flex justify-between items-end mb-10 font-['Manrope']">
        <div>
          <nav className="flex text-[10px] font-bold tracking-widest uppercase text-slate-400 mb-2 gap-2">
            <span>Dashboard</span>
            <span>/</span>
            <span className="text-primary">Tours</span>
          </nav>
          <h2 className="text-4xl font-extrabold text-slate-900 tracking-tight">
            Quản lý Tour
          </h2>
          <p className="text-slate-500 text-sm mt-1">
            Tours được tạo bởi thuật toán <span className="text-primary font-bold">BSCO</span>
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={fetchTours}
            className="flex items-center gap-2 bg-surface-container-lowest px-4 py-2.5 rounded-xl text-sm font-medium text-on-surface shadow-sm border border-outline-variant/10 hover:bg-surface-container-low transition-all"
          >
            <span className="material-symbols-outlined text-lg">refresh</span>
            Làm mới
          </button>
          <button
            onClick={() => setShowCreateModal(true)}
            className="bg-primary text-white px-5 py-2.5 rounded-xl flex items-center gap-2 text-sm font-bold hover:bg-primary-container transition-all"
          >
            <span className="material-symbols-outlined text-lg">auto_awesome</span>
            Tạo Tour Mới
          </button>
        </div>
      </div>

      {/* Tour Grid */}
      {loading ? (
        <div className="flex justify-center items-center py-24">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-primary border-t-transparent"></div>
        </div>
      ) : hasError ? ( // Display error message if hasError is true
        <div className="flex flex-col items-center justify-center py-24 text-center">
          <span className="material-symbols-outlined text-6xl text-red-400 mb-4">error</span>
          <h3 className="text-2xl font-bold text-red-700 mb-2">Đã xảy ra lỗi khi tải tour</h3>
          <p className="text-slate-500 mb-6 max-w-md">
            Vui lòng kiểm tra kết nối mạng hoặc thử lại sau. Nếu vấn đề vẫn tiếp diễn, hãy liên hệ quản trị viên.
          </p>
          <button
            onClick={fetchTours}
            className="bg-red-500 text-white px-6 py-3 rounded-xl font-bold hover:opacity-90 transition-opacity flex items-center gap-2"
          >
            <span className="material-symbols-outlined">refresh</span>
            Thử lại
          </button>
        </div>
      ) : tours.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-24 text-center">
          <span className="material-symbols-outlined text-6xl text-primary/30 mb-4">route</span>
          <h3 className="text-2xl font-bold text-slate-700 mb-2">Chưa có tour nào</h3>
          <p className="text-slate-500 mb-6 max-w-md">
            Nhấn <strong>"Tạo Tour Mới"</strong> để chạy thuật toán BSCO và tạo lịch trình tối ưu đầu tiên.
          </p>
          <button
            onClick={() => setShowCreateModal(true)}
            className="bg-primary text-white px-6 py-3 rounded-xl font-bold hover:opacity-90 transition-opacity flex items-center gap-2"
          >
            <span className="material-symbols-outlined">auto_awesome</span>
            Tạo Tour Đầu Tiên
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {tours.map((tour) => (
            <div
              key={tour.id}
              className="bg-surface-container-lowest rounded-xl overflow-hidden group hover:shadow-xl hover:shadow-primary/5 transition-all duration-300"
            >
              <div className="h-48 relative overflow-hidden">
                <img
                  alt={tour.destination || tour.title}
                  className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                  src={getHeroImage(tour)}
                  onError={(e) => { e.target.src = DEFAULT_TOUR_IMAGE; }}
                />
                <div className="absolute top-4 left-4">
                  <span className="bg-primary text-white text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                    BSCO
                  </span>
                </div>
                {tour.theme && tour.theme !== "all" && (
                  <div className="absolute top-4 left-4 mt-7">
                    <span className="bg-amber-500 text-white text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider shadow-sm">
                      {THEME_LABELS[tour.theme] || tour.theme}
                    </span>
                  </div>
                )}
                <div className="absolute top-4 right-4">
                  <span className="bg-black/50 text-white text-[10px] font-bold px-3 py-1 rounded-full">
                    {tour.num_days || tour.days}N
                  </span>
                </div>
              </div>
              <div className="p-5 flex flex-col h-[calc(100%-12rem)]">
                <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-1">
                  {tour.destination || tour.city_name} • {tour.num_days || tour.days} Ngày {tour.nights || (tour.num_days - 1)} Đêm
                </p>
                <h3 className="text-base font-bold text-on-surface leading-tight mb-3 line-clamp-2">
                  {tour.title}
                </h3>
                
                <div className="mt-auto pt-4 border-t border-outline-variant/10 flex items-center gap-1.5">
                  {/* Estimated Cost */}
                  <div className="flex-1 bg-slate-50 px-2 py-1.5 rounded-lg border border-slate-100">
                    <p className="text-[8px] text-slate-400 uppercase font-black leading-none mb-1">Ước tính</p>
                    <p className="text-[11px] font-bold text-slate-500 leading-none">
                      {formatCost(tour.total_cost || (tour.fitness ? tour.fitness * 1000 : 0)).replace("₫", "")}
                    </p>
                  </div>

                  {/* Business Price */}
                  <div className="flex-[1.2] bg-primary/5 px-2 py-1.5 rounded-lg border border-primary/10">
                    <p className="text-[8px] text-primary uppercase font-extrabold leading-none mb-1">Giá KD</p>
                    <p className="text-[13px] font-black text-primary leading-none">
                      {formatCost(calculateBusinessPrice(tour))}
                    </p>
                  </div>

                  {/* Action Buttons */}
                  <div className="flex gap-1.5 shrink-0">
                    <button
                      onClick={() => {
                        setSelectedTourForDetails(tour);
                        setSelectedDayIndex(0); // Reset to first day
                      }}
                      className="w-8 h-8 flex items-center justify-center bg-blue-50 text-blue-500 rounded-lg hover:bg-blue-500 hover:text-white transition-all shadow-sm"
                      title="Xem"
                    >
                      <span className="material-symbols-outlined text-[18px]">visibility</span>
                    </button>
                    <button
                      onClick={() => handleDelete(tour)}
                      className="w-8 h-8 flex items-center justify-center bg-red-50 text-red-400 rounded-lg hover:bg-red-500 hover:text-white transition-all shadow-sm"
                      title="Xóa"
                    >
                      <span className="material-symbols-outlined text-[18px]">delete</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Generate Tour Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center p-4">
          <div
            className="absolute inset-0 bg-on-surface/40 backdrop-blur-sm"
            onClick={() => !generating && setShowCreateModal(false)}
          ></div>
          <div className="relative w-full max-w-xl max-h-[92vh] flex flex-col bg-surface-container-lowest rounded-2xl shadow-2xl overflow-hidden border border-white/20">
            {/* Modal Header */}
            <div className="px-6 py-3.5 border-b border-outline-variant/15 flex justify-between items-center shrink-0">
              <div>
                <h2 className="text-lg font-bold text-on-surface tracking-tight flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary text-xl">auto_awesome</span>
                  Tạo Tour Mới
                </h2>
                <p className="text-on-surface-variant text-xs">
                  Thuật toán <strong>BSCO</strong> tối ưu lộ trình tự động
                </p>
              </div>
              {!generating && (
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="w-8 h-8 flex items-center justify-center rounded-full hover:bg-surface-container text-outline transition-colors"
                >
                  <span className="material-symbols-outlined text-lg">close</span>
                </button>
              )}
            </div>

            {/* Modal Body */}
            <div className="px-6 py-4 space-y-3.5 overflow-y-auto flex-1">
              {/* Destination & Hotel (2 columns) */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-[10px] font-bold text-outline uppercase tracking-wider mb-1">
                    Điểm đến (Tỉnh / TP)
                  </label>
                  <select
                    value={destination}
                    onChange={(e) => setDestination(e.target.value)}
                    disabled={generating}
                    className="w-full h-9 bg-surface-container-high border-none rounded-lg px-3 text-xs text-on-surface focus:ring-2 focus:ring-primary/20 transition-all font-medium"
                  >
                    {PROVINCES.map((p) => (
                      <option key={p} value={p}>{p}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-[10px] font-bold text-outline uppercase tracking-wider mb-1 flex items-center justify-between">
                    <span>Khách sạn lưu trú</span>
                    <span className="text-[9px] text-primary font-normal">
                      {loadingHotels ? "..." : `(${hotels.length} KS)`}
                    </span>
                  </label>
                  <select
                    value={selectedHotelId || ""}
                    onChange={(e) => setSelectedHotelId(Number(e.target.value))}
                    disabled={generating || loadingHotels || hotels.length === 0}
                    className="w-full h-9 bg-surface-container-high border-none rounded-lg px-3 text-xs text-on-surface focus:ring-2 focus:ring-primary/20 transition-all font-medium truncate"
                  >
                    {hotels.length === 0 ? (
                      <option value="">{loadingHotels ? "Đang tải..." : "Không tìm thấy khách sạn"}</option>
                    ) : (
                      hotels.map((h) => (
                        <option key={h.id} value={h.id}>
                          🏨 {h.name} {h.code ? `(${h.code})` : ""}
                        </option>
                      ))
                    )}
                  </select>
                </div>
              </div>

              {/* Number of Days */}
              <div>
                <label className="block text-[10px] font-bold text-outline uppercase tracking-wider mb-1">
                  Thời lượng tour
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {DAYS_OPTIONS.map((opt) => (
                    <button
                      key={opt.value}
                      type="button"
                      onClick={() => !generating && setNumDays(opt.value)}
                      disabled={generating}
                      className={`py-2 px-3 rounded-lg border text-center transition-all ${numDays === opt.value
                        ? "border-primary bg-primary/10 text-primary font-bold shadow-sm"
                        : "border-outline-variant/20 hover:border-primary/40 text-on-surface"
                        }`}
                    >
                      <div className="text-sm font-black">{opt.value === 1 ? "1 Ngày" : `${opt.value} Ngày ${opt.value - 1} Đêm`}</div>
                    </button>
                  ))}
                </div>
              </div>

              {/* Theme Selector */}
              <div>
                <label className="block text-[10px] font-bold text-outline uppercase tracking-wider mb-1">
                  Chủ đề Tour
                </label>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-1.5">
                  {THEMES.map((t) => (
                    <button
                      key={t.value}
                      type="button"
                      onClick={() => !generating && setSelectedTheme(t.value)}
                      disabled={generating}
                      className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border text-left transition-all text-xs ${selectedTheme === t.value
                        ? "border-primary bg-primary/10 text-primary font-bold shadow-sm"
                        : "border-outline-variant/20 hover:border-primary/40 text-on-surface"
                        }`}
                    >
                      <span className="material-symbols-outlined text-[16px] shrink-0">{t.icon}</span>
                      <span className="truncate">{t.label}</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* Required Places Multi-Select */}
              <div>
                <label className="block text-[10px] font-bold text-outline uppercase tracking-wider mb-1">
                  Điểm bắt buộc (Tùy chọn)
                </label>
                <div className="relative">
                  <input
                    type="text"
                    value={requiredPlaceInput}
                    onChange={(e) => {
                      setRequiredPlaceInput(e.target.value);
                      fetchPoiSuggestions(e.target.value);
                      setShowSuggestions(true);
                    }}
                    onFocus={() => {
                      if (requiredPlaceInput.length >= 2) {
                        fetchPoiSuggestions(requiredPlaceInput);
                        setShowSuggestions(true);
                      }
                    }}
                    onBlur={() => {
                      setTimeout(() => setShowSuggestions(false), 200);
                    }}
                    placeholder="Gõ ≥ 2 ký tự để tìm địa điểm..."
                    disabled={generating}
                    className="w-full h-9 bg-surface-container-high border-none rounded-lg px-3 text-xs text-on-surface focus:ring-2 focus:ring-primary/20 transition-all"
                  />
                  
                  {/* Suggestions Dropdown */}
                  {showSuggestions && poiSuggestions.length > 0 && (
                    <div className="absolute z-[80] w-full mt-1 bg-surface-container-lowest rounded-lg border border-outline-variant/20 shadow-xl max-h-48 overflow-y-auto">
                      {poiSuggestions.map((poi, idx) => (
                        <div
                          key={idx}
                          onMouseDown={() => addRequiredPlace(poi)}
                          className="px-3 py-2 hover:bg-primary/10 cursor-pointer border-b border-outline-variant/10 last:border-b-0 transition-colors"
                        >
                          <div className="flex items-center justify-between">
                            <div>
                              <p className="text-xs font-bold text-on-surface">{poi.name}</p>
                              <p className="text-[9px] text-slate-500 uppercase tracking-wider">{poi.type}</p>
                            </div>
                            <span className="material-symbols-outlined text-primary text-sm">add_circle</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  
                  {loadingSuggestions && (
                    <div className="absolute right-3 top-1/2 -translate-y-1/2">
                      <div className="h-4 w-4 animate-spin rounded-full border-2 border-primary border-t-transparent"></div>
                    </div>
                  )}
                </div>
                
                {/* Selected Places Tags */}
                {requiredPlaces.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mt-2">
                    {requiredPlaces.map((place, idx) => (
                      <span
                        key={idx}
                        className="inline-flex items-center gap-1 bg-primary/10 text-primary text-[11px] font-bold px-2.5 py-1 rounded-md border border-primary/20"
                      >
                        <span className="material-symbols-outlined text-xs">place</span>
                        <span className="max-w-[200px] truncate">{place.name}</span>
                        <button
                          onMouseDown={() => removeRequiredPlace(idx)}
                          disabled={generating}
                          className="hover:text-red-500 transition-colors ml-0.5"
                        >
                          <span className="material-symbols-outlined text-xs">close</span>
                        </button>
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {/* Algorithm info badge */}
              <div className="bg-primary/5 border border-primary/10 rounded-lg px-3 py-2 flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-base shrink-0">speed</span>
                <p className="text-[11px] text-slate-600 leading-tight">
                  Thuật toán <strong>BSCO</strong> sẽ tối ưu lịch trình cho {destination} trong khoảng <strong>~15–30s</strong>.
                </p>
              </div>
            </div>

            {/* Modal Footer */}
            <div className="px-6 py-3 bg-surface-container-low flex justify-end items-center gap-3 shrink-0 border-t border-outline-variant/10">
              {!generating && (
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="text-on-surface font-semibold text-xs px-3 py-1.5 hover:text-primary transition-colors"
                >
                  Huỷ bỏ
                </button>
              )}
              <button
                onClick={handleGenerate}
                disabled={generating}
                className="bg-primary hover:bg-primary-container text-white px-6 py-2.5 rounded-full font-bold text-xs shadow-md shadow-primary/20 flex items-center gap-2 transition-all active:scale-95 disabled:opacity-70 disabled:cursor-not-allowed"
              >
                {generating ? (
                  <>
                    <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
                    <span>Đang chạy thuật toán...</span>
                  </>
                ) : (
                  <>
                    <span className="material-symbols-outlined text-base">psychology</span>
                    <span>Chạy BSCO</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {selectedTourForDelete && (
        <div className="fixed inset-0 z-[80] flex items-center justify-center p-6">
          <div
            className="absolute inset-0 bg-on-surface/60 backdrop-blur-sm"
            onClick={() => setSelectedTourForDelete(null)}
          ></div>
          <div className="relative w-full max-w-sm bg-surface-container-lowest rounded-[1.5rem] shadow-2xl border border-white/20 overflow-hidden animate-in fade-in zoom-in duration-200">
            <div className="p-8 text-center">
              <div className="w-16 h-16 bg-red-100 text-red-600 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="material-symbols-outlined text-3xl">delete_forever</span>
              </div>
              <h3 className="text-xl font-bold text-on-surface mb-2">Xác nhận xóa tour?</h3>
              <p className="text-sm text-slate-500 leading-relaxed">
                Bạn có chắc chắn muốn xóa tour <span className="font-bold text-on-surface">"{selectedTourForDelete.title}"</span>? Hành động này không thể hoàn tác.
              </p>
            </div>
            <div className="p-6 bg-surface-container-low flex flex-col gap-2">
              <button
                onClick={confirmDelete}
                className="w-full py-3 bg-red-500 hover:bg-red-600 text-white rounded-xl font-bold text-sm transition-all shadow-lg shadow-red-200 active:scale-[0.98]"
              >
                Xác nhận xóa
              </button>
              <button
                onClick={() => setSelectedTourForDelete(null)}
                className="w-full py-3 bg-white hover:bg-slate-50 text-slate-700 rounded-xl font-bold text-sm border border-outline-variant/30 transition-all active:scale-[0.98]"
              >
                Hủy bỏ
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Tour Details Timeline Modal */}
      {selectedTourForDetails && (
        <div className="fixed inset-0 z-[70] flex items-center justify-center p-6">
          <div
            className="absolute inset-0 bg-on-surface/60 backdrop-blur-sm font-['Manrope']"
            onClick={() => {
              setSelectedTourForDetails(null);
              setSelectedDayIndex(0);
            }}
          ></div>
          <div className="relative w-full max-w-6xl h-[90vh] flex flex-col bg-surface-container-lowest rounded-[1.5rem] shadow-2xl border border-white/20 font-['Manrope']">
            {/* Modal Header */}
            <div className="p-6 border-b border-outline-variant/15 flex justify-between items-start shrink-0">
              <div className="flex-1 pr-4">
                <span className="bg-primary/10 text-primary text-[10px] font-extrabold px-3 py-1 rounded-full uppercase tracking-wider mb-2 inline-block">
                  Chi tiết Lịch trình
                </span>
                <h2 className="text-3xl font-extrabold text-on-surface leading-tight tracking-tight">
                  {selectedTourForDetails.title}
                </h2>
              </div>
              <button
                onClick={() => {
                  setSelectedTourForDetails(null);
                  setSelectedDayIndex(0);
                }}
                className="w-10 h-10 flex items-center justify-center rounded-full bg-surface-container-low hover:bg-surface-container transition-colors shrink-0 outline-none"
              >
                <span className="material-symbols-outlined text-outline">close</span>
              </button>
            </div>

            {/* Modal Body - 2 Columns */}
            <div className="flex-1 grid grid-cols-12 gap-0 overflow-hidden">
              {/* Left Column: Day Selector & Info */}
              <div className="col-span-4 bg-surface-container-low p-6 flex flex-col border-r border-outline-variant/15">
                <div className="shrink-0 mb-4">
                  <h3 className="text-sm font-bold text-outline uppercase tracking-widest mb-4">Hành trình</h3>
                  <div className="grid grid-cols-3 gap-3">
                    {(selectedTourForDetails.route_plan || []).map((dayPlan, index) => (
                      <button
                        key={index}
                        type="button"
                        onClick={() => setSelectedDayIndex(index)}
                        className={`h-12 rounded-xl border-2 font-bold transition-all ${selectedDayIndex === index
                          ? "border-primary bg-primary/10 text-primary"
                          : "border-outline-variant/20 bg-surface-container text-on-surface hover:border-primary/40"
                        }`}
                      >
                        Ngày {dayPlan.day}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex-1 overflow-y-auto custom-scrollbar -mr-6 pr-4">
                  {/* This space can be used for other info if needed, or just to push the price down */}
                </div>

                <div className="mt-auto space-y-4">
                  <div className="bg-surface-container p-4 rounded-xl">
                    <p className="text-[10px] text-outline uppercase font-bold mb-1">Chi phí ước tính</p>
                    <p className="text-xl font-bold text-on-surface-variant">
                      {formatCost(selectedTourForDetails.total_cost || (selectedTourForDetails.fitness ? selectedTourForDetails.fitness * 1000 : 0))}
                    </p>
                  </div>
                  <div className="bg-primary/10 border border-primary/20 p-4 rounded-xl">
                    <p className="text-[10px] text-primary uppercase font-bold mb-1">Giá kinh doanh</p>
                    <p className="text-2xl font-extrabold text-primary">
                      {formatCost(calculateBusinessPrice(selectedTourForDetails))}
                    </p>
                  </div>
                </div>
              </div>

              {/* Right Column: Timeline Details */}
              <div className="col-span-8 p-8 overflow-y-auto custom-scrollbar">
                {!selectedTourForDetails.route_plan || selectedTourForDetails.route_plan.length === 0 ? (
                  <div className="text-center py-10 text-slate-500 h-full flex flex-col items-center justify-center">
                    <span className="material-symbols-outlined text-5xl mb-3 opacity-50">event_busy</span>
                    <p className="font-bold text-lg">Không có dữ liệu lịch trình</p>
                    <p className="text-sm">Lịch trình chi tiết cho tour này không có sẵn.</p>
                  </div>
                ) : (
                  <div className="relative">
                    {/* Vertical line */}
                    <div className="absolute left-[18px] top-0 bottom-0 w-0.5 bg-primary/10 rounded-full"></div>

                    {(selectedTourForDetails.route_plan[selectedDayIndex]?.timeline || [])
                      .filter(item => item.type !== 'Travel') // Lọc bỏ các mục "Travel"
                      .map((item, idx) => {
                      const getIconForType = (type) => ({
                        Hotel: "hotel", Travel: "directions_car", Visit: "place",
                        Dining: "restaurant", Wait: "schedule",
                      }[type] || "info");
  
                      const getColorForType = (type) => ({
                        Hotel: "bg-blue-100 text-blue-600", Travel: "bg-amber-100 text-amber-600",
                        Visit: "bg-primary/10 text-primary", Dining: "bg-green-100 text-green-600",
                        Wait: "bg-slate-100 text-slate-500",
                      }[type] || "bg-slate-100 text-slate-500");
  
                      return (
                        <div key={idx} className="relative flex items-start gap-4 pb-8 last:pb-0">
                          {/* Icon */}
                          <div className={`relative shrink-0 w-10 h-10 rounded-full flex items-center justify-center z-10 border-4 border-surface-container-lowest ${getColorForType(item.type)}`}>
                            <span className="material-symbols-outlined text-lg font-semibold">
                              {getIconForType(item.type)}
                            </span>
                          </div>

                          {/* Content */}
                          <div className="flex-1">
                            <p className="text-xs font-bold text-outline uppercase tracking-wider mb-1 pt-1">
                              {item.time}
                            </p>
                            <p className="text-base font-bold text-on-surface mb-1">
                              {item.activity}
                            </p>
                            <p className="text-sm text-slate-500">
                              {item.location}
                            </p>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}