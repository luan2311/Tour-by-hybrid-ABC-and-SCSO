import { useState, useEffect } from "react";
import { abcToursService, tourService } from "../../services/api";
import { toast } from "react-hot-toast";

// List of provinces supported by DuLieuDuLich.csv (common ones)
const PROVINCES = [
  "An Giang", "Bà Rịa - Vũng Tàu", "Bạc Liêu", "Bến Tre", "Bình Dương",
  "Bình Thuận", "Cà Mau", "Cần Thơ", "Đà Lạt", "Đà Nẵng",
  "Đồng Nai", "Đồng Tháp", "Gia Lai", "Hà Nội", "Hải Phòng",
  "Hội An", "Huế", "Kiên Giang", "Khánh Hòa", "Long An",
  "Ninh Bình", "Quảng Nam", "Quảng Ninh", "Sóc Trăng", "Tiền Giang",
  "TP. Hồ Chí Minh", "Trà Vinh", "Vĩnh Long"
];

const DAYS_OPTIONS = [
  { value: 1, label: "1 ngày (trong ngày)" },
  { value: 2, label: "2 ngày 1 đêm" },
  { value: 3, label: "3 ngày 2 đêm" },
];

export default function ManageTours() {
  const [showModal, setShowModal] = useState(false);
  const [tours, setTours] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [destination, setDestination] = useState(PROVINCES[0]);
  const [numDays, setNumDays] = useState(3);
  const [selectedTourForDetails, setSelectedTourForDetails] = useState(null);

  const fetchTours = async () => {
    setLoading(true);
    try {
      const data = await abcToursService.getAll();
      if (data.success) setTours(data.data || []);
    } catch (err) {
      console.error("Failed to load ABC tours:", err);
      // Fallback: try MongoDB tours
      try {
        const fallback = await tourService.getTours();
        if (fallback.success) setTours(fallback.data || []);
      } catch (e) {
        toast.error("Không thể tải danh sách tour");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchTours(); }, []);

  const handleGenerate = async () => {
    if (!destination || !numDays) {
      toast.error("Vui lòng chọn điểm đến và số ngày");
      return;
    }
    setGenerating(true);
    try {
      toast.loading(`Thuật toán Hybrid ABC-SCSO đang tối ưu tour ${destination}...`, { id: "gen" });
      const result = await abcToursService.generate(destination, numDays);
      if (result.success) {
        toast.success(`Đã tạo tour ${destination} thành công!`, { id: "gen" });
        setShowModal(false);
        await fetchTours();
      }
    } catch (err) {
      toast.error(err?.response?.data?.message || "Lỗi khi chạy thuật toán", { id: "gen" });
    } finally {
      setGenerating(false);
    }
  };

  const handleDelete = async (tourId, tourTitle) => {
    if (!window.confirm(`Bạn có chắc muốn xóa tour "${tourTitle}"?`)) return;
    try {
      const result = await abcToursService.deleteTour(tourId);
      if (result.success) {
        toast.success("Đã xóa tour thành công");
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


  const getHeroImage = (tour) => {
    // route_plan tours don't have hero_image, use a dynamic placeholder
    return tour.hero_image || `https://placehold.co/400x300/10b981/white?text=${encodeURIComponent(tour.destination || tour.title || "Tour")}`;
  };

  return (
    <div className="flex-1 max-w-[1600px] mx-auto w-full">
      {/* Header Section */}
      <div className="flex justify-between items-end mb-10">
        <div>
          <nav className="flex text-[10px] font-bold tracking-widest uppercase text-slate-400 mb-2 gap-2">
            <span>Dashboard</span>
            <span>/</span>
            <span className="text-primary">Tours</span>
          </nav>
          <h2 className="text-4xl font-extrabold text-on-surface tracking-tight font-headline">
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
            onClick={() => setShowModal(true)}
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
      ) : tours.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-24 text-center">
          <span className="material-symbols-outlined text-6xl text-primary/30 mb-4">route</span>
          <h3 className="text-2xl font-bold text-slate-700 mb-2">Chưa có tour nào</h3>
          <p className="text-slate-500 mb-6 max-w-md">
            Nhấn <strong>"Tạo Tour Mới"</strong> để chạy thuật toán Hybrid ABC-SCSO và tạo lịch trình tối ưu đầu tiên.
          </p>
          <button
            onClick={() => setShowModal(true)}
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
                  onError={(e) => { e.target.src = `https://placehold.co/400x300/10b981/white?text=Tour`; }}
                />
                <div className="absolute top-4 left-4">
                  <span className="bg-primary text-white text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                    ABC-SCSO
                  </span>
                </div>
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
                {tour.fitness && (
                  <p className="text-[10px] text-slate-500 mb-2">
                    🧬 Fitness: <span className="font-bold text-primary">{tour.fitness.toFixed(2)}</span>
                  </p>
                )}
                <div className="flex items-center justify-between mt-auto">
                  <div>
                    <p className="text-[10px] text-slate-500 uppercase">Chi phí ước tính</p>
                    <p className="text-base font-extrabold text-primary">
                      {formatCost(tour.total_cost || (tour.fitness ? tour.fitness * 1000 : 0))}
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => setSelectedTourForDetails(tour)}
                      className="p-2 bg-surface-container-low text-blue-500 rounded-lg hover:bg-blue-500 hover:text-white transition-all flex items-center justify-center"
                      title="Xem chi tiết"
                    >
                      <span className="material-symbols-outlined">visibility</span>
                    </button>
                    <button
                      onClick={() => handleDelete(tour.id, tour.title)}
                      className="p-2 bg-surface-container-low text-red-400 rounded-lg hover:bg-red-500 hover:text-white transition-all flex items-center justify-center"
                      title="Xóa tour"
                    >
                      <span className="material-symbols-outlined">delete</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Generate Tour Modal */}
      {showModal && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center p-6">
          <div
            className="absolute inset-0 bg-on-surface/40 backdrop-blur-sm"
            onClick={() => !generating && setShowModal(false)}
          ></div>
          <div className="relative w-full max-w-lg bg-surface-container-lowest rounded-[1.5rem] shadow-2xl overflow-hidden border border-white/20">
            <div className="p-8 border-b border-outline-variant/15 flex justify-between items-center">
              <div>
                <h2 className="text-2xl font-extrabold text-on-surface font-headline tracking-tight flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary">auto_awesome</span>
                  Tạo Tour Mới
                </h2>
                <p className="text-on-surface-variant text-sm mt-1">
                  Thuật toán <strong>Hybrid ABC-SCSO</strong> sẽ tối ưu lịch trình
                </p>
              </div>
              {!generating && (
                <button
                  onClick={() => setShowModal(false)}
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
                  onClick={() => setShowModal(false)}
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

      {/* Tour Details Timeline Modal */}
      {selectedTourForDetails && (
        <div className="fixed inset-0 z-[70] flex items-center justify-center p-6">
          <div
            className="absolute inset-0 bg-on-surface/60 backdrop-blur-sm"
            onClick={() => setSelectedTourForDetails(null)}
          ></div>
          <div className="relative w-full max-w-4xl max-h-[90vh] flex flex-col bg-surface-container-lowest rounded-[1.5rem] shadow-2xl border border-white/20">
            {/* Modal Header */}
            <div className="p-6 md:p-8 border-b border-outline-variant/15 flex justify-between items-start sticky top-0 bg-surface-container-lowest z-10 rounded-t-[1.5rem]">
              <div>
                <span className="bg-primary/10 text-primary text-[10px] font-extrabold px-3 py-1 rounded-full uppercase tracking-wider mb-3 inline-block">
                  Chi tiết Lịch trình
                </span>
                <h2 className="text-2xl font-extrabold text-on-surface font-headline leading-tight mt-1">
                  {selectedTourForDetails.title}
                </h2>
                <div className="flex gap-4 mt-2">
                  <p className="text-sm font-medium text-slate-500 flex items-center gap-1.5">
                    <span className="material-symbols-outlined text-lg">payments</span>
                    {formatCost(selectedTourForDetails.total_cost || (selectedTourForDetails.fitness ? selectedTourForDetails.fitness * 1000 : 0))}
                  </p>
                  <p className="text-sm font-medium text-slate-500 flex items-center gap-1.5">
                    <span className="material-symbols-outlined text-lg focus_monitor">map_search</span>
                    Fitness: <span className="text-primary font-bold">{selectedTourForDetails.fitness?.toFixed(2)}</span>
                  </p>
                </div>
              </div>
              <button
                onClick={() => setSelectedTourForDetails(null)}
                className="w-10 h-10 flex items-center justify-center rounded-full bg-surface-container-low hover:bg-surface-container transition-colors shrink-0 outline-none"
              >
                <span className="material-symbols-outlined text-outline">close</span>
              </button>
            </div>

            {/* Modal Body - Timeline */}
            <div className="p-6 md:p-8 overflow-y-auto custom-scrollbar flex-1 bg-surface-container-lowest rounded-b-[1.5rem]">
              {!selectedTourForDetails.route_plan || selectedTourForDetails.route_plan.length === 0 ? (
                <div className="text-center py-10 text-slate-500">
                  <span className="material-symbols-outlined text-4xl mb-3 opacity-50">event_busy</span>
                  <p>Không có dữ liệu lịch trình chi tiết cho tour này.</p>
                </div>
              ) : (
                <div className="space-y-10">
                  {selectedTourForDetails.route_plan.map((dayPlan, index) => (
                    <div key={index} className="relative">
                      {/* Day Header */}
                      <div className="sticky top-0 z-10 bg-surface-container-lowest/90 backdrop-blur-md py-3 border-b-2 border-primary/20 mb-6">
                        <h3 className="text-lg font-bold text-primary flex items-center gap-2">
                          <span className="material-symbols-outlined shrink-0 text-xl">today</span>
                          Ngày {dayPlan.day || index + 1}
                        </h3>
                      </div>

                      {/* Timeline Events */}
                      <div className="relative pl-6 md:pl-8 space-y-6">
                        {/* Vertical line connecting events */}
                        <div className="absolute top-2 bottom-6 left-[11px] md:left-[15px] w-0.5 bg-outline-variant/30"></div>

                        {dayPlan.timeline && dayPlan.timeline
                          .filter(event => event.type !== 'Travel' && event.type !== 'Wait')
                          .map((event, eIndex) => {
                          const isHotel = event.type === 'Hotel';
                          const isVisit = event.type === 'Visit';
                          const isLunch = event.type === 'Lunch';

                          let icon = 'location_on';
                          let iconColor = 'bg-primary text-white';
                          
                          if (isLunch) {
                            icon = 'restaurant';
                            iconColor = 'bg-orange-500 text-white';
                          } else if (isHotel) {
                            icon = 'hotel';
                            iconColor = 'bg-blue-500 text-white';
                          } else if (isVisit) {
                            icon = 'tour';
                            iconColor = 'bg-green-500 text-white';
                          }

                          return (
                            <div key={eIndex} className="relative group">
                              {/* Timeline dot/icon */}
                              <div className={`absolute -left-6 md:-left-8 w-6 h-6 md:w-8 md:h-8 rounded-full flex items-center justify-center z-10 shadow-sm border-2 border-white transform transition-transform group-hover:scale-110 ${iconColor}`}>
                                <span className="material-symbols-outlined text-[14px] md:text-[18px]">{icon}</span>
                              </div>

                              {/* Event Content */}
                              <div className={`bg-surface-container-lowest rounded-xl p-4 md:p-5 border border-outline-variant/20 shadow-sm transition-all hover:shadow-md hover:border-outline-variant/50 ${isTravel ? 'opacity-80' : ''}`}>
                                <div className="flex flex-col md:flex-row md:items-start gap-2 md:gap-4">
                                  {/* Time block */}
                                  <div className="shrink-0 w-32">
                                    <span className="inline-block px-3 py-1 bg-surface-container-high rounded-md text-xs font-bold text-on-surface tracking-wider">
                                      {event.time}
                                    </span>
                                  </div>
                                  
                                  {/* Details */}
                                  <div className="flex-1">
                                    <h4 className="text-base font-bold text-on-surface mb-1">
                                      {event.activity}
                                    </h4>
                                    {event.location && (
                                      <p className="text-sm text-slate-500 flex items-start gap-1">
                                        <span className="material-symbols-outlined text-[16px] shrink-0 mt-0.5">place</span>
                                        <span>{event.location}</span>
                                      </p>
                                    )}
                                  </div>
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
        </div>
      )}
    </div>
  );
}
