import { useState, useEffect } from "react";
import { abcToursService, tourService } from "../../services/api";
import { toast } from "react-hot-toast";

// List of provinces supported (63 provinces/cities of Vietnam + popular tourist cities)
const PROVINCES = [
  "An Giang", "Bà Rịa - Vũng Tàu", "Bình Dương", "Bình Phước", "Bình Thuận",
  "Bình Định", "Bạc Liêu", "Bắc Giang", "Bắc Kạn", "Bắc Ninh",
  "Bến Tre", "Cao Bằng", "Cà Mau", "Cần Thơ", "Đà Lạt", "Đà Nẵng",
  "Đắk Lắk", "Đắk Nông", "Điện Biên", "Đồng Nai", "Đồng Tháp",
  "Gia Lai", "Hà Giang", "Hà Nam", "Hà Nội", "Hà Tĩnh",
  "Hải Dương", "Hải Phòng", "Hậu Giang", "Hòa Bình", "Hội An",
  "Huế", "Hưng Yên", "Khánh Hòa", "Kiên Giang", "Kon Tum",
  "Lai Châu", "Lâm Đồng", "Lạng Sơn", "Lào Cai", "Long An",
  "Nam Định", "Nghệ An", "Ninh Bình", "Ninh Thuận", "Phú Thọ",
  "Phú Yên", "Quảng Bình", "Quảng Nam", "Quảng Ngãi", "Quảng Ninh",
  "Quảng Trị", "Sóc Trăng", "Sơn La", "Tây Ninh", "Thái Bình",
  "Thái Nguyên", "Thanh Hóa", "Thừa Thiên Huế", "Tiền Giang", "TP. Hồ Chí Minh",
  "Trà Vinh", "Tuyên Quang", "Vĩnh Long", "Vĩnh Phúc", "Yên Bái"
];

const DAYS_OPTIONS = [
  { value: 1, label: "1 ngày (trong ngày)" },
  { value: 2, label: "2 ngày 1 đêm" },
  { value: 3, label: "3 ngày 2 đêm" },
];

const THEMES = [
  { value: "all", label: "Tất cả (Mặc định)", icon: "travel_explore" },
  { value: "hành_hương", label: "Hành hương", icon: "temple_buddhist" },
  { value: "thiên_nhiên", label: "Thiên nhiên", icon: "forest" },
  { value: "bảo_tàng", label: "Bảo tàng", icon: "museum" },
  { value: "lịch_sử", label: "Lịch sử", icon: "history_edu" },
  { value: "biển", label: "Biển", icon: "beach_access" },
];

const THEME_LABELS = THEMES.reduce((acc, t) => { acc[t.value] = t.label; return acc; }, {});

const PROVINCE_IMAGES = {
  "An Giang": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-an-giang-phan-van-travel-2.webp?v=1762164736520",
  "Bà Rịa - Vũng Tàu": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-vung-tau-phan-van-travel-2.webp?v=1763784157770",
  "Bạc Liêu": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-bac-lieu-phan-van-travel-1.webp?v=1762941570530",
  "Bến Tre": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-ben-tre-phan-van-travel-1.webp?v=1763027166113",
  "Bình Dương": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-binh-duong-phan-van-travel-1.webp?v=1763543443213",
  "Bình Thuận": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-phan-thiet-phan-van-travel-1.webp?v=1761899120610",
  "Cà Mau": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-ca-mau-phan-van-travel-1.webp?v=1762941570183",
  "Cần Thơ": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-can-tho-phan-van-travel-0.webp?v=1761214041077",
  "Đà Lạt": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-da-lat-phan-van-travel-0.webp?v=1760453493537",
  "Đà Nẵng": "https://bizweb.dktcdn.net/100/422/449/files/dong-huyen-khong-trong-day-ngu-hanh-son.jpg?v=1670300080530",
  "Đồng Nai": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-dong-nai-phan-van-travel-1.webp?v=1763543443213",
  "Đồng Tháp": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-dong-thap-phan-van-travel-1.webp?v=1762164736520",
  "Gia Lai": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-gia-lai-1.webp?v=1773219757497",
  "Hà Nội": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-1.webp?v=1774949662293",
  "Hải Phòng": "https://bizweb.dktcdn.net/100/514/927/files/dao-cat-ba-hai-phong.jpg?v=1756439259277",
  "Hội An": "https://bizweb.dktcdn.net/100/514/927/files/hoi-an-mua-nao-dep-2.webp?v=1773198947820",
  "Huế": "https://bizweb.dktcdn.net/100/562/154/articles/tour-du-lich-hue-1.jpg?v=1752679538593",
  "Kiên Giang": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-kien-giang-1.webp?v=1774255978373",
  "Khánh Hòa": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-nha-trang-phan-van-travel-1.webp?v=1766565423093",
  "Long An": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-long-an-phan-van-travel-1.webp?v=1762854742577",
  "Ninh Bình": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-6.webp?v=1774949662160",
  "Quảng Nam": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-quang-nam-phan-van-travel-1.webp?v=1768814518747",
  "Quảng Ninh": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-2-9-mien-bac-4.webp?v=1774949662210",
  "Sóc Trăng": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-soc-trang-phan-van-travel-1.webp?v=1762595746980",
  "Tây Ninh": "https://bizweb.dktcdn.net/100/101/075/files/du-lich-nui-ba-den.jpg?v=1729413654736",
  "Tiền Giang": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-tien-giang-phan-van-travel-1.webp?v=1765355972347",
  "TP. Hồ Chí Minh": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-sai-gon-phan-van-travel-1.webp?v=1763614051053",
  "Trà Vinh": "https://bizweb.dktcdn.net/100/514/927/files/dia-diem-du-lich-tra-vinh-phan-van-travel-1.webp?v=1763027166903",
  "Vĩnh Long": "https://bizweb.dktcdn.net/100/514/927/files/du-lich-vinh-long-phan-van-travel-1.webp?v=1763113659747"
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
      toast.loading(`Thuật toán Hybrid ABC-SCSO đang tối ưu tour ${destination}...`, { id: "gen" });
      
      const requiredPlaceParam = requiredPlaces.length > 0
        ? requiredPlaces.map(p => p.name)
        : "";
      
      const result = await abcToursService.generate(destination, numDays, "all", requiredPlaceParam, selectedTheme);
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

  const calculateBusinessPrice = (cost) => {
    if (!cost) return 0;
    // Formula: 2,000,000 + cost + rounded up cost to nearest 10k
    // Then round everything to nearest 10k as requested
    const rawPrice = 2000000 + cost + Math.ceil(cost / 10000) * 10000;
    return Math.ceil(rawPrice / 10000) * 10000;
  };


  const getHeroImage = (tour) => {
    if (tour.hero_image) return tour.hero_image;
    const dest = tour.destination || tour.city_name || "";
    return PROVINCE_IMAGES[dest] || DEFAULT_TOUR_IMAGE;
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
          <h2 className="text-4xl font-extrabold text-on-surface tracking-tight">
            Quản lý Tour
          </h2>
          <p className="text-slate-500 text-sm mt-1">
            Tours được tạo bởi thuật toán <span className="text-primary font-bold">Hybrid ABC-SCSO</span>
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
            Nhấn <strong>"Tạo Tour Mới"</strong> để chạy thuật toán Hybrid ABC-SCSO và tạo lịch trình tối ưu đầu tiên.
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
                    ABC-SCSO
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
                      {formatCost(calculateBusinessPrice(tour.total_cost || (tour.fitness ? tour.fitness * 1000 : 0)))}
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
        <div className="fixed inset-0 z-[60] flex items-center justify-center p-6">
          <div
            className="absolute inset-0 bg-on-surface/40 backdrop-blur-sm"
            onClick={() => !generating && setShowCreateModal(false)}
          ></div>
          <div className="relative w-full max-w-3xl bg-surface-container-lowest rounded-[1.5rem] shadow-2xl overflow-hidden border border-white/20">
            <div className="p-8 border-b border-outline-variant/15 flex justify-between items-center">
              <div>
                <h2 className="text-2xl font-extrabold text-on-surface tracking-tight flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary">auto_awesome</span>
                  Tạo Tour Mới
                </h2>
                <p className="text-on-surface-variant text-sm mt-1">
                  Thuật toán <strong>Hybrid ABC-SCSO</strong> sẽ tối ưu lịch trình
                </p>
              </div>
              {!generating && (
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="w-10 h-10 flex items-center justify-center rounded-full hover:bg-surface-container transition-colors"
                >
                  <span className="material-symbols-outlined text-outline">close</span>
                </button>
              )}
            </div>

            <div className="p-8 space-y-6">
              {/* Destination */}
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2">
                  Điểm đến (Tỉnh / Thành phố)
                </label>
                <select
                  value={destination}
                  onChange={(e) => setDestination(e.target.value)}
                  disabled={generating}
                  className="w-full h-12 bg-surface-container-high border-none rounded-xl px-4 text-on-surface focus:ring-2 focus:ring-primary/20 transition-all"
                >
                  {PROVINCES.map((p) => (
                    <option key={p} value={p}>{p}</option>
                  ))}
                </select>
              </div>

              {/* Number of Days */}
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2">
                  Loại Tour
                </label>
                <div className="grid grid-cols-3 gap-3">
                  {DAYS_OPTIONS.map((opt) => (
                    <button
                      key={opt.value}
                      onClick={() => !generating && setNumDays(opt.value)}
                      disabled={generating}
                      className={`p-3 rounded-xl border-2 text-center transition-all ${numDays === opt.value
                        ? "border-primary bg-primary/10 text-primary font-bold"
                        : "border-outline-variant/20 hover:border-primary/40 text-on-surface"
                        }`}
                    >
                      <div className="text-xl font-extrabold">{opt.value}</div>
                      <div className="text-[10px] uppercase tracking-wide">{opt.value === 1 ? "Ngày" : `N${opt.value - 1}Đ`}</div>
                    </button>
                  ))}
                </div>
              </div>

              {/* Theme Selector */}
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2">
                  Chủ đề Tour
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {THEMES.map((t) => (
                    <button
                      key={t.value}
                      type="button"
                      onClick={() => !generating && setSelectedTheme(t.value)}
                      disabled={generating}
                      className={`flex items-center justify-center gap-1.5 p-2.5 rounded-xl border-2 text-center transition-all text-xs font-semibold ${selectedTheme === t.value
                        ? "border-primary bg-primary/10 text-primary"
                        : "border-outline-variant/20 hover:border-primary/40 text-on-surface"
                        }`}
                    >
                      <span className="material-symbols-outlined text-[18px]">{t.icon}</span>
                      {t.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Required Places Multi-Select */}
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2">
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
                      // Delay to allow click on suggestion
                      setTimeout(() => setShowSuggestions(false), 200);
                    }}
                    placeholder="Gõ ≥ 2 ký tự để tìm địa điểm..."
                    disabled={generating}
                    className="w-full h-12 bg-surface-container-high border-none rounded-xl px-4 text-on-surface focus:ring-2 focus:ring-primary/20 transition-all"
                  />
                  
                  {/* Suggestions Dropdown */}
                  {showSuggestions && poiSuggestions.length > 0 && (
                    <div className="absolute z-[80] w-full mt-2 bg-surface-container-lowest rounded-xl border border-outline-variant/20 shadow-xl max-h-60 overflow-y-auto">
                      {poiSuggestions.map((poi, idx) => (
                        <div
                          key={idx}
                          onMouseDown={() => addRequiredPlace(poi)}
                          className="px-4 py-3 hover:bg-primary/10 cursor-pointer border-b border-outline-variant/10 last:border-b-0 transition-colors"
                        >
                          <div className="flex items-center justify-between">
                            <div>
                              <p className="text-sm font-bold text-on-surface">{poi.name}</p>
                              <p className="text-[10px] text-slate-500 uppercase tracking-wider">{poi.type}</p>
                            </div>
                            <span className="material-symbols-outlined text-primary">add_circle</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  
                  {loadingSuggestions && (
                    <div className="absolute right-3 top-1/2 -translate-y-1/2">
                      <div className="h-5 w-5 animate-spin rounded-full border-2 border-primary border-t-transparent"></div>
                    </div>
                  )}
                </div>
                
                {/* Selected Places Tags */}
                {requiredPlaces.length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-3">
                    {requiredPlaces.map((place, idx) => (
                      <span
                        key={idx}
                        className="inline-flex items-center gap-1.5 bg-primary/10 text-primary text-xs font-bold px-3 py-1.5 rounded-lg border border-primary/20"
                      >
                        <span className="material-symbols-outlined text-sm">place</span>
                        {place.name}
                        <button
                          onMouseDown={() => removeRequiredPlace(idx)}
                          disabled={generating}
                          className="hover:text-red-500 transition-colors"
                        >
                          <span className="material-symbols-outlined text-sm">close</span>
                        </button>
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {/* Algorithm info */}
              <div className="bg-primary/5 border border-primary/10 rounded-xl p-4">
                <p className="text-xs font-bold text-primary uppercase tracking-widest mb-1">Về thuật toán</p>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Hệ thống sẽ chạy thuật toán <strong>Hybrid ABC-SCSO</strong> (Artificial Bee Colony +
                  Sand Cat Swarm Optimization) để tìm lịch trình tối ưu nhất cho {destination}.
                  Thời gian: <strong>~30–60 giây</strong>.
                </p>
              </div>
            </div>

            <div className="p-8 bg-surface-container-low flex justify-end items-center gap-4">
              {!generating && (
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="text-on-surface font-bold text-sm hover:text-primary transition-colors"
                >
                  Huỷ bỏ
                </button>
              )}
              <button
                onClick={handleGenerate}
                disabled={generating}
                className="bg-primary hover:bg-primary-container text-white px-8 py-4 rounded-full font-bold text-sm shadow-lg shadow-primary/20 flex items-center gap-3 transition-all active:scale-95 disabled:opacity-70 disabled:cursor-not-allowed"
              >
                {generating ? (
                  <>
                    <div className="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
                    <span>Đang chạy thuật toán...</span>
                  </>
                ) : (
                  <>
                    <span className="material-symbols-outlined text-lg">psychology</span>
                    <span>Chạy ABC-SCSO</span>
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
                      {formatCost(calculateBusinessPrice(selectedTourForDetails.total_cost || (selectedTourForDetails.fitness ? selectedTourForDetails.fitness * 1000 : 0)))}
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