import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import TourCard from "../components/common/TourCard";
import { tourService, abcToursService } from "../services/api";
import { toast } from "react-hot-toast";

export default function HomePage() {
  const [tours, setTours] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [loading, setLoading] = useState(true);
  const [selectedLocation, setSelectedLocation] = useState("Tất cả");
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
    // Location Filter
    const matchesLocation =
      selectedLocation === "Tất cả" ||
      (tour.destination && tour.destination.toLowerCase().includes(selectedLocation.toLowerCase())) ||
      (tour.city_name && tour.city_name.toLowerCase().includes(selectedLocation.toLowerCase()));

    // Duration Filter
    let matchesDuration = true;
    if (selectedDuration !== "Tất cả") {
      const days = tour.num_days || tour.days || tour.duration;
      if (selectedDuration === "3 ngày 2 đêm") matchesDuration = days === 3;
      else if (selectedDuration === "2 ngày 1 đêm") matchesDuration = days === 2;
      else if (selectedDuration === "Trong ngày") matchesDuration = days === 1;
    }

    return matchesLocation && matchesDuration;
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
          <div>
            <h3 className="font-bold mb-3 text-slate-500 text-sm uppercase tracking-wider">
              Địa Điểm
            </h3>
            <div className="flex gap-2 flex-wrap">
              {["Tất cả", "Thành phố Hồ Chí Minh", "Cần Thơ", "Đà Lạt"].map((loc) => (
                <button
                  key={loc}
                  onClick={() => setSelectedLocation(loc)}
                  className={`flex h-9 items-center justify-center rounded-full px-4 border transition-colors text-sm font-medium ${
                    selectedLocation === loc
                      ? "bg-primary text-white border-primary"
                      : "bg-white border-slate-200 hover:bg-slate-50"
                  }`}
                >
                  {loc}
                </button>
              ))}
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
                price={tour.total_cost ? formatPrice(tour.total_cost) : (tour.price ? formatPrice(tour.price) : "Liên hệ")}
                imageUrl={
                  tour.hero_image ||
                  (tour.images && tour.images.length > 0 ? `http://localhost:5000${tour.images[0]}` : null) ||
                  `https://placehold.co/400x300/10b981/white?text=${encodeURIComponent(tour.destination || tour.title || "Tour")}`
                }
                altText={tour.title}
                linkTo={tour.id ? `/ai-tour?destination=${encodeURIComponent(tour.destination)}&id=${tour.id}` : `/tour/${tour._id}`}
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
