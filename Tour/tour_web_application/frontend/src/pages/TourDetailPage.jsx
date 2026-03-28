import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import { tourService } from "../services/api";

export default function TourDetailPage() {
  const { id } = useParams();
  const [tour, setTour] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchTour = async () => {
      try {
        const data = await tourService.getTourById(id);
        if (data.success) {
          setTour(data.data);
        } else {
          setTour(data);
        }
      } catch (err) {
        setError("Failed to load tour details");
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

  const mainImage = tour.images && tour.images.length > 0 ? `http://localhost:5000${tour.images[0]}` : "https://placehold.co/800x600?text=No+Image";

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
          <span className="font-medium text-slate-700">{tour.duration}N{tour.duration - 1}Đ</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="material-symbols-outlined text-primary">location_on</span>
          <span className="font-medium text-slate-700">{tour.location}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="material-symbols-outlined text-primary">group</span>
          <span className="font-medium text-slate-700">Tối đa {tour.maxGroupSize} khách</span>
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
              <p className="mb-6 whitespace-pre-wrap">{tour.description}</p>
            </div>
            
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
          </div>
        </div>
        
        <div className="w-full lg:w-1/3">
          <div className="sticky top-28">
            <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-xl shadow-slate-200/50">
              <p className="text-sm font-medium text-[#617d89]">Giá tour trọn gói</p>
              <p className="text-3xl font-bold text-primary mb-6">
                {formatPrice(tour.price)}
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
              
              <Link
                to={`/book/${id}`}
                className="mt-8 w-full flex cursor-pointer items-center justify-center overflow-hidden rounded-xl h-14 px-6 bg-primary text-white text-base font-bold leading-normal tracking-wide shadow-lg shadow-primary/30 hover:bg-primary/90 hover:shadow-primary/40 hover:-translate-y-0.5 transition-all"
              >
                Đặt Tour Ngay
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
