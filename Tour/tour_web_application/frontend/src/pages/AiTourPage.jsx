import { useState, useEffect } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { tourService } from "../services/api";
import { toast } from "react-hot-toast";

export default function AiTourPage() {
  const [searchParams] = useSearchParams();
  const destination = searchParams.get("destination");
  const navigate = useNavigate();

  const [loading, setLoading] = useState(true);
  const [tourPlan, setTourPlan] = useState(null);

  useEffect(() => {
    if (!destination) {
      navigate("/");
      return;
    }

    const generateTour = async () => {
      try {
        setLoading(true);
        const data = await tourService.predictTour(destination, 3);
        // The prediction endpoint returns: { success: true, data: { status: 'success', route_plan: [...] } }
        if (data && data.success && data.data) {
          setTourPlan(data.data.route_plan || data.data.optimized_tour || data.data);
          toast.success("Đã tạo lịch trình thành công!");
        } else {
          toast.error("Không thể tạo lịch trình, vui lòng thử lại.");
        }
      } catch (error) {
        console.error("AI Generation Error:", error);
        toast.error(error.message || "Đã xảy ra lỗi khi tạo lịch trình AI");
      } finally {
        setLoading(false);
      }
    };

    generateTour();
  }, [destination, navigate]);

  return (
    <div className="container mx-auto px-4 py-8 max-w-5xl">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 mb-2">
            Lịch Trình thuật toán Gợi Ý
          </h1>
          <p className="text-slate-600">
            Khám phá <strong>{destination}</strong> với lịch trình tối ưu được thiết kế riêng.
          </p>
        </div>
        <button
          onClick={() => navigate('/')}
          className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium rounded-lg transition-colors"
        >
          Trở về trang chủ
        </button>
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center min-h-[400px] bg-white rounded-2xl shadow-sm border border-slate-100 p-12">
          <div className="relative mb-6">
            <div className="absolute inset-0 border-4 border-primary/20 rounded-full"></div>
            <div className="h-16 w-16 animate-spin rounded-full border-4 border-primary border-t-transparent relative z-10"></div>
          </div>
          <h3 className="text-xl font-bold text-slate-900 mb-2">Đang thiết kế lịch trình...</h3>
          <p className="text-slate-500 text-center max-w-md">
            Hệ thống AI (Thuật toán SCSO & ABC) đang tìm kiếm các địa điểm tối ưu nhất tại {destination} để tạo ra chuyến đi hoàn hảo cho bạn.
          </p>
        </div>
      ) : tourPlan ? (
        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
          {(!tourPlan || tourPlan.length === 0) ? (
            <div className="p-8 text-center text-slate-500">
              Không tìm thấy địa điểm nào phù hợp ở {destination}. Bạn hãy thử một địa điểm khác nhé.
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {tourPlan.map((dayPlan, index) => (
                <div key={index} className="p-6 md:p-8 hover:bg-slate-50/50 transition-colors">
                  <h3 className="text-xl font-bold text-primary flex items-center gap-2 border-b border-slate-100 pb-4 mb-6">
                    <span className="material-symbols-outlined">calendar_today</span>
                    Ngày {dayPlan.day || (index + 1)}
                  </h3>

                  <div className="relative pl-8 space-y-8 before:absolute before:inset-y-0 before:left-[11px] before:w-[2px] before:bg-slate-100">
                    {dayPlan.route && dayPlan.route.map((place, pIndex) => (
                      <div key={pIndex} className="relative">
                        <div className="absolute -left-[37px] top-1 h-5 w-5 rounded-full border-4 border-white bg-primary shadow-sm z-10"></div>
                        <div className="bg-white rounded-xl shadow-sm border border-slate-100 p-5 hover:shadow-md transition-shadow">
                          <h4 className="font-bold text-lg text-slate-900 mb-1 flex items-center justify-between">
                            {place.name || place.poi_name || 'Địa điểm tham quan'}
                            {place.type && (
                              <span className="text-xs font-medium px-2.5 py-1 bg-primary/10 text-primary rounded-full">
                                {place.type}
                              </span>
                            )}
                          </h4>
                          {place.description && (
                            <p className="text-slate-600 mb-4 text-sm leading-relaxed">{place.description}</p>
                          )}
                          <div className="flex flex-wrap gap-4 text-sm text-slate-500 bg-slate-50 p-3 rounded-lg">
                            {(place.rating || place.rating_score) && (
                              <div className="flex items-center gap-1 font-medium text-amber-600">
                                <span className="material-symbols-outlined text-[18px]">star</span>
                                {place.rating || place.rating_score}
                              </div>
                            )}
                            {(place.time_spent || place.visit_duration) && (
                              <div className="flex items-center gap-1">
                                <span className="material-symbols-outlined text-[18px]">schedule</span>
                                Khoảng {place.time_spent || place.visit_duration} phút
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
}
