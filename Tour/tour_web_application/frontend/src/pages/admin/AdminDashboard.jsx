import { useState, useEffect } from "react";
import { Link } from "react-router-dom";

export default function AdminDashboard() {
  // Current time ticker for live telemetry feel
  const [currentTime, setCurrentTime] = useState(new Date());
  const [timeframe, setTimeframe] = useState("30d");
  const [chartMetric, setChartMetric] = useState("revenue"); // "revenue" | "bookings"
  const [bookingFilter, setBookingFilter] = useState("all"); // "all" | "paid" | "pending" | "cancelled"
  const [hoveredBar, setHoveredBar] = useState(null);

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  // Time formatter
  const formattedTime = currentTime.toLocaleTimeString("vi-VN", {
    hour12: false,
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
  const formattedDate = currentTime.toLocaleDateString("vi-VN", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });

  // Chart data
  const chartData = [
    { month: "T1", label: "Tháng 1", revenue: 160, bookings: 75, target: 150 },
    { month: "T2", label: "Tháng 2", revenue: 210, bookings: 98, target: 180 },
    { month: "T3", label: "Tháng 3", revenue: 185, bookings: 88, target: 190 },
    { month: "T4", label: "Tháng 4", revenue: 245, bookings: 120, target: 200 },
    { month: "T5", label: "Tháng 5", revenue: 320, bookings: 145, target: 220 },
    { month: "T6", label: "Tháng 6", revenue: 270, bookings: 130, target: 240 },
  ];

  // Bookings mock data
  const bookings = [
    {
      id: "DV-9482",
      customer: "Nguyễn Văn Hùng",
      email: "hung.nv@email.com",
      tour: "Khám phá Paris hoa lệ",
      duration: "5N4Đ • Khách đoàn",
      date: "24/10/2026",
      amount: "45.000.000 ₫",
      status: "paid",
      initials: "NH",
    },
    {
      id: "DV-9481",
      customer: "Trần Thị Lan",
      email: "lan.tt@email.com",
      tour: "Hành trình Di sản miền Trung",
      duration: "3N2Đ • Gia đình",
      date: "22/10/2026",
      amount: "12.500.000 ₫",
      status: "pending",
      initials: "TL",
    },
    {
      id: "DV-9480",
      customer: "Lê Quốc Duy",
      email: "duy.q@email.com",
      tour: "Sapa - Mùa lúa chín",
      duration: "Daily Tour • Cặp đôi",
      date: "20/10/2026",
      amount: "3.200.000 ₫",
      status: "cancelled",
      initials: "QD",
    },
    {
      id: "DV-9479",
      customer: "Phạm Minh Hoàng",
      email: "hoang.pm@email.com",
      tour: "Ninh Bình Tràng An Tuyệt Tác",
      duration: "2N1Đ • Cá nhân",
      date: "19/10/2026",
      amount: "5.800.000 ₫",
      status: "paid",
      initials: "MH",
    },
    {
      id: "DV-9478",
      customer: "Vũ Phương Mai",
      email: "mai.vp@email.com",
      tour: "Đà Lạt Mộng Mơ & Trà",
      duration: "3N2Đ • Bạn bè",
      date: "18/10/2026",
      amount: "8.600.000 ₫",
      status: "paid",
      initials: "PM",
    },
  ];

  // Filtered bookings
  const filteredBookings =
    bookingFilter === "all"
      ? bookings
      : bookings.filter((b) => b.status === bookingFilter);

  // Live system logs
  const systemLogs = [
    {
      tag: "VNPAY",
      color: "text-emerald-700 bg-emerald-50 border-emerald-200",
      time: "14:08:12",
      text: "Xác thực thanh toán #DV-9482 (45.000.000 ₫)",
    },
    {
      tag: "AI GEN",
      color: "text-blue-700 bg-blue-50 border-blue-200",
      time: "13:54:02",
      text: "Hoàn tất sinh 4 hành trình tự động tại Đà Lạt",
    },
    {
      tag: "TOUR EDIT",
      color: "text-amber-800 bg-amber-50 border-amber-200",
      time: "12:30:45",
      text: "Cập nhật chính sách giá mùa cao điểm cho Tour Phú Quốc",
    },
    {
      tag: "SECURITY",
      color: "text-indigo-700 bg-indigo-50 border-indigo-200",
      time: "11:15:20",
      text: "Xác thực phiên làm việc Quản trị viên cấp 4",
    },
  ];

  return (
    <div className="space-y-8 max-w-[1680px] mx-auto w-full">
      {/* 1. TOP COMMAND BAR & LIVE TELEMETRY */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 pb-6 border-b border-slate-200/90">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-500 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-600"></span>
            </span>
            <span className="text-[11px] font-mono tracking-widest text-emerald-700 font-bold uppercase bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
              VIETVOYAGE OPS COMMAND • LIVE TELEMETRY
            </span>
            <span className="text-slate-300 hidden sm:inline">•</span>
            <span className="font-mono text-[11px] text-slate-500 hidden sm:inline">
              NODE: SGN-DC01 (GMT+7)
            </span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight font-['Plus_Jakarta_Sans']">
            Trung Tâm  Chỉ  Huy  Vận Hành
          </h1>
          <p className="text-sm text-slate-500 mt-1 font-medium">
            Giám sát thời gian thực doanh thu, lượt đặt vé và hiệu suất du lịch toàn quốc.
          </p>
        </div>

        {/* Right side controls: Clock + Timeframe tabs + Actions */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Digital Clock Box */}
          <div className="px-3.5 py-2 rounded-xl bg-white border border-slate-200/90 flex items-center gap-2.5 shadow-xs">
            <span className="material-symbols-outlined text-blue-600 text-lg">
              schedule
            </span>
            <div className="flex flex-col">
              <span className="font-mono text-sm font-bold text-slate-900 tracking-wider">
                {formattedTime}
              </span>
              <span className="text-[9px] font-mono text-slate-500 uppercase tracking-tight">
                {formattedDate}
              </span>
            </div>
          </div>

          {/* Timeframe Selector */}
          <div className="flex items-center p-1 bg-slate-100/80 rounded-xl border border-slate-200">
            {[
              { id: "24h", label: "24H" },
              { id: "7d", label: "7N" },
              { id: "30d", label: "30N" },
              { id: "q4", label: "Quý IV" },
              { id: "all", label: "Năm" },
            ].map((t) => (
              <button
                key={t.id}
                onClick={() => setTimeframe(t.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 ${
                  timeframe === t.id
                    ? "bg-white text-blue-700 font-bold shadow-xs border border-slate-200/80"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          {/* Action CTAs */}
          <Link
            to="/admin/tour/new"
            className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white rounded-xl text-xs font-bold shadow-md shadow-blue-500/20 active:scale-95 transition-all"
          >
            <span className="material-symbols-outlined text-base">add_circle</span>
            <span>Tạo Tour Mới</span>
          </Link>
        </div>
      </div>

      {/* 2. FOUR HERO METRICS TELEMETRY CARDS (Crisp White & Minimal Shadow) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {/* Metric 1: Total Revenue */}
        <div className="relative group p-6 rounded-2xl bg-white border border-slate-200/90 hover:border-blue-400/60 transition-all duration-300 shadow-[0_2px_12px_rgba(0,0,0,0.03)] hover:shadow-md overflow-hidden">
          <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/5 rounded-full blur-2xl group-hover:bg-blue-500/10 transition-colors"></div>

          <div className="flex items-center justify-between mb-4">
            <div className="w-10 h-10 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-600">
              <span className="material-symbols-outlined text-xl">payments</span>
            </div>
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold font-mono bg-emerald-50 text-emerald-700 border border-emerald-200">
              <span className="material-symbols-outlined text-sm">trending_up</span>
              +15.4%
            </span>
          </div>

          <p className="text-[11px] font-mono uppercase tracking-wider text-slate-500 font-bold mb-1">
            Tổng Doanh Thu Vận Hành
          </p>
          <p className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight font-['Plus_Jakarta_Sans']">
            1.250.000.000 ₫
          </p>

          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-medium text-slate-500">
            <span>Mục tiêu Q4: 1.8 tỷ</span>
            <span className="text-emerald-700 font-mono font-bold">69.4% đạt</span>
          </div>
          <div className="w-full h-1.5 bg-slate-100 rounded-full mt-1.5 overflow-hidden">
            <div className="h-full bg-gradient-to-r from-blue-600 to-indigo-600 rounded-full w-[69.4%]"></div>
          </div>
        </div>

        {/* Metric 2: Active Bookings */}
        <div className="relative group p-6 rounded-2xl bg-white border border-slate-200/90 hover:border-emerald-400/60 transition-all duration-300 shadow-[0_2px_12px_rgba(0,0,0,0.03)] hover:shadow-md overflow-hidden">
          <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-500/5 rounded-full blur-2xl group-hover:bg-emerald-500/10 transition-colors"></div>

          <div className="flex items-center justify-between mb-4">
            <div className="w-10 h-10 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-600">
              <span className="material-symbols-outlined text-xl">
                confirmation_number
              </span>
            </div>
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold font-mono bg-blue-50 text-blue-700 border border-blue-200">
              <span className="material-symbols-outlined text-sm">trending_up</span>
              +8.2%
            </span>
          </div>

          <p className="text-[11px] font-mono uppercase tracking-wider text-slate-500 font-bold mb-1">
            Lượt Đặt Tour Hoạt Động
          </p>
          <p className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight font-['Plus_Jakarta_Sans']">
            145 <span className="text-sm font-normal text-slate-500">Đơn hàng</span>
          </p>

          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-medium text-slate-500">
            <span>28 chờ duyệt</span>
            <span className="text-blue-700 font-mono font-bold">117 hoàn tất</span>
          </div>
          <div className="w-full h-1.5 bg-slate-100 rounded-full mt-1.5 overflow-hidden">
            <div className="h-full bg-gradient-to-r from-emerald-500 to-teal-500 rounded-full w-[80.6%]"></div>
          </div>
        </div>

        {/* Metric 3: Best Selling Tour */}
        <div className="relative group p-6 rounded-2xl bg-white border border-slate-200/90 hover:border-amber-400/60 transition-all duration-300 shadow-[0_2px_12px_rgba(0,0,0,0.03)] hover:shadow-md overflow-hidden">
          <div className="absolute top-0 right-0 w-32 h-32 bg-amber-500/5 rounded-full blur-2xl group-hover:bg-amber-500/10 transition-colors"></div>

          <div className="flex items-center justify-between mb-4">
            <div className="w-10 h-10 rounded-xl bg-amber-50 border border-amber-100 flex items-center justify-center text-amber-600">
              <span className="material-symbols-outlined text-xl">military_tech</span>
            </div>
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold font-mono bg-amber-50 text-amber-800 border border-amber-200">
              Top 1 Doanh Thu
            </span>
          </div>

          <p className="text-[11px] font-mono uppercase tracking-wider text-slate-500 font-bold mb-1">
            Tour Bán Chạy Nhất
          </p>
          <p className="text-lg sm:text-xl font-extrabold text-slate-900 tracking-tight truncate font-['Plus_Jakarta_Sans']">
            Khám phá Paris hoa lệ
          </p>

          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-medium text-slate-500">
            <span>42 lượt đặt</span>
            <span className="text-amber-800 font-mono font-bold">380M ₫ doanh thu</span>
          </div>
          <div className="w-full h-1.5 bg-slate-100 rounded-full mt-1.5 overflow-hidden">
            <div className="h-full bg-gradient-to-r from-amber-500 to-orange-500 rounded-full w-[92%]"></div>
          </div>
        </div>

        {/* Metric 4: Customer Satisfaction / CSAT */}
        <div className="relative group p-6 rounded-2xl bg-white border border-slate-200/90 hover:border-indigo-400/60 transition-all duration-300 shadow-[0_2px_12px_rgba(0,0,0,0.03)] hover:shadow-md overflow-hidden">
          <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-500/5 rounded-full blur-2xl group-hover:bg-indigo-500/10 transition-colors"></div>

          <div className="flex items-center justify-between mb-4">
            <div className="w-10 h-10 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600">
              <span className="material-symbols-outlined text-xl">verified</span>
            </div>
            <div className="flex gap-0.5 text-amber-500">
              {[...Array(5)].map((_, i) => (
                <span
                  key={i}
                  className="material-symbols-outlined text-xs"
                  style={{ fontVariationSettings: "'FILL' 1" }}
                >
                  star
                </span>
              ))}
            </div>
          </div>

          <p className="text-[11px] font-mono uppercase tracking-wider text-slate-500 font-bold mb-1">
            Chỉ Số Hài Lòng & Vận Hành
          </p>
          <p className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight font-['Plus_Jakarta_Sans']">
            4.85 <span className="text-sm font-normal text-slate-500">/ 5.0</span>
          </p>

          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-medium text-slate-500">
            <span>98.6% đánh giá tích cực</span>
            <span className="text-emerald-700 font-mono font-bold">Tối ưu</span>
          </div>
          <div className="w-full h-1.5 bg-slate-100 rounded-full mt-1.5 overflow-hidden">
            <div className="h-full bg-gradient-to-r from-indigo-500 to-blue-500 rounded-full w-[97%]"></div>
          </div>
        </div>
      </div>

      {/* 3. MAIN ANALYTICS GRID: REVENUE TRENDS & CATEGORY BREAKDOWN */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Interactive Telemetry Bar Chart */}
        <div className="lg:col-span-8 p-6 sm:p-8 rounded-2xl bg-white border border-slate-200/90 shadow-[0_2px_12px_rgba(0,0,0,0.03)] relative overflow-hidden">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
            <div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-blue-600"></span>
                <h3 className="text-xl font-bold text-slate-900 tracking-tight">
                  Biểu Đồ Hiệu Suất Kinh Doanh
                </h3>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                So sánh số liệu Doanh thu & Lượt đặt qua 6 chu kỳ hoạt động gần nhất
              </p>
            </div>

            {/* Metric Switcher */}
            <div className="flex items-center p-1 bg-slate-100 rounded-xl border border-slate-200 text-xs">
              <button
                onClick={() => setChartMetric("revenue")}
                className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${
                  chartMetric === "revenue"
                    ? "bg-white text-blue-700 font-bold shadow-xs border border-slate-200"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                Doanh Thu (Triệu VNĐ)
              </button>
              <button
                onClick={() => setChartMetric("bookings")}
                className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${
                  chartMetric === "bookings"
                    ? "bg-white text-emerald-700 font-bold shadow-xs border border-slate-200"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                Số Lượng Đơn
              </button>
            </div>
          </div>

          {/* Bar Chart Canvas */}
          <div className="h-64 flex items-end justify-between gap-3 sm:gap-6 px-2 sm:px-6 relative border-b border-slate-200">
            {/* Horizontal Grid lines */}
            <div className="absolute inset-x-0 top-0 border-b border-slate-100"></div>
            <div className="absolute inset-x-0 top-1/2 border-b border-slate-100"></div>

            {chartData.map((d, idx) => {
              const val = chartMetric === "revenue" ? d.revenue : d.bookings;
              const maxVal = chartMetric === "revenue" ? 350 : 160;
              const heightPct = Math.round((val / maxVal) * 100);
              const isHovered = hoveredBar === idx;

              return (
                <div
                  key={idx}
                  onMouseEnter={() => setHoveredBar(idx)}
                  onMouseLeave={() => setHoveredBar(null)}
                  className="flex-1 flex flex-col items-center group cursor-pointer relative h-full justify-end"
                >
                  {/* Floating Tooltip */}
                  {isHovered && (
                    <div className="absolute -top-12 z-20 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-mono shadow-xl text-center whitespace-nowrap animate-fade-in">
                      <span className="font-bold">
                        {chartMetric === "revenue" ? `${val} Triệu ₫` : `${val} Đơn`}
                      </span>
                    </div>
                  )}

                  {/* The Bar */}
                  <div
                    style={{ height: `${heightPct}%` }}
                    className={`w-full max-w-[48px] rounded-t-xl transition-all duration-300 relative ${
                      chartMetric === "revenue"
                        ? "bg-gradient-to-t from-blue-600/30 to-blue-600 group-hover:to-blue-700"
                        : "bg-gradient-to-t from-emerald-600/30 to-emerald-600 group-hover:to-emerald-700"
                    } ${isHovered ? "ring-2 ring-blue-500/40 shadow-md shadow-blue-500/20" : ""}`}
                  >
                    {/* Top Accent Cap */}
                    <div
                      className={`absolute inset-x-0 top-0 h-1.5 rounded-t-xl ${
                        chartMetric === "revenue" ? "bg-blue-700" : "bg-emerald-700"
                      }`}
                    ></div>
                  </div>

                  {/* Label under bar */}
                  <div className="mt-3 text-[11px] font-mono font-bold text-slate-500 group-hover:text-blue-700 transition-colors">
                    {d.month}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Bottom Chart Legend & Peak Highlight */}
          <div className="mt-6 flex flex-wrap items-center justify-between gap-4 text-xs font-mono text-slate-500 pt-2">
            <div className="flex items-center gap-4">
              <span className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded bg-blue-600"></span>
                <span className="font-semibold text-slate-700">Thực tế</span>
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded bg-slate-300"></span>
                <span>Chỉ tiêu kỳ</span>
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-emerald-700 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                ● Đỉnh điểm: Tháng 5 (320M ₫)
              </span>
            </div>
          </div>
        </div>

        {/* Right Column: Tour Category Distribution */}
        <div className="lg:col-span-4 p-6 sm:p-8 rounded-2xl bg-white border border-slate-200/90 shadow-[0_2px_12px_rgba(0,0,0,0.03)] flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-600"></span>
              <h3 className="text-xl font-bold text-slate-900 tracking-tight">
                Phân Khúc Thời Lượng
              </h3>
            </div>
            <p className="text-xs text-slate-500 mb-6">
              Tỷ trọng danh mục gói tour trên hệ thống
            </p>

            {/* Donut Dial Graphic */}
            <div className="relative w-44 h-44 mx-auto my-4 flex items-center justify-center">
              <div
                className="absolute inset-0 rounded-full"
                style={{
                  background:
                    "conic-gradient(#2563eb 0% 55%, #10b981 55% 85%, #f59e0b 85% 100%)",
                }}
              ></div>
              {/* Inner core circle */}
              <div className="absolute inset-4 rounded-full bg-white border border-slate-200 flex flex-col items-center justify-center shadow-xs">
                <span className="text-3xl font-extrabold text-slate-900 font-mono">
                  320
                </span>
                <span className="text-[10px] font-mono uppercase tracking-wider text-slate-500 font-semibold">
                  TỔNG TOURS
                </span>
              </div>
            </div>
          </div>

          {/* Breakdown Items */}
          <div className="space-y-3 mt-6">
            <div className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <span className="w-3 h-3 rounded-full bg-blue-600"></span>
                <span className="text-xs font-semibold text-slate-800">
                  3 Ngày 2 Đêm (3N2Đ)
                </span>
              </div>
              <div className="flex items-center gap-2 font-mono text-xs">
                <span className="text-slate-500">176 tours</span>
                <span className="font-bold text-blue-700">55%</span>
              </div>
            </div>

            <div className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <span className="w-3 h-3 rounded-full bg-emerald-600"></span>
                <span className="text-xs font-semibold text-slate-800">
                  2 Ngày 1 Đêm (2N1Đ)
                </span>
              </div>
              <div className="flex items-center gap-2 font-mono text-xs">
                <span className="text-slate-500">96 tours</span>
                <span className="font-bold text-emerald-700">30%</span>
              </div>
            </div>

            <div className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <span className="w-3 h-3 rounded-full bg-amber-500"></span>
                <span className="text-xs font-semibold text-slate-800">
                  Daily Tour (Trong ngày)
                </span>
              </div>
              <div className="flex items-center gap-2 font-mono text-xs">
                <span className="text-slate-500">48 tours</span>
                <span className="font-bold text-amber-700">15%</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 4. TWO-COLUMN LOWER OPERATIONS TERMINAL: BOOKINGS TABLE & LIVE AUDIT STREAM */}
      <div id="recent-bookings" className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Recent Bookings Table (8 Cols) */}
        <section className="lg:col-span-8 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h3 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <span className="material-symbols-outlined text-blue-600">receipt_long</span>
                Đơn Đặt Tour Gần Đây
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Danh sách các giao dịch phát sinh trong 24 giờ qua
              </p>
            </div>

            {/* Filter Tabs */}
            <div className="flex items-center p-1 bg-slate-100 rounded-xl border border-slate-200 text-xs">
              {[
                { id: "all", label: "Tất cả" },
                { id: "paid", label: "Đã TT" },
                { id: "pending", label: "Chờ xử lý" },
                { id: "cancelled", label: "Đã hủy" },
              ].map((f) => (
                <button
                  key={f.id}
                  onClick={() => setBookingFilter(f.id)}
                  className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
                    bookingFilter === f.id
                      ? "bg-white text-blue-700 font-bold shadow-xs border border-slate-200"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>
          </div>

          {/* Table Container */}
          <div className="bg-white rounded-2xl border border-slate-200/90 shadow-[0_2px_12px_rgba(0,0,0,0.03)] overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-50 border-b border-slate-200 text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500">
                    <th className="px-6 py-4">Mã Đơn</th>
                    <th className="px-6 py-4">Khách Hàng</th>
                    <th className="px-6 py-4">Tour Đặt</th>
                    <th className="px-6 py-4">Ngày Khởi Hành</th>
                    <th className="px-6 py-4">Giá Trị</th>
                    <th className="px-6 py-4 text-center">Trạng Thái</th>
                    <th className="px-6 py-4 text-right">Thao Tác</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {filteredBookings.map((b) => (
                    <tr
                      key={b.id}
                      className="hover:bg-slate-50/80 transition-colors group"
                    >
                      {/* Order ID */}
                      <td className="px-6 py-4 font-mono font-bold text-blue-600">
                        #{b.id}
                      </td>

                      {/* Customer */}
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-2.5">
                          <div className="w-7 h-7 rounded-lg bg-gradient-to-tr from-blue-600 to-indigo-600 text-white font-mono font-bold text-[10px] flex items-center justify-center shrink-0">
                            {b.initials}
                          </div>
                          <div>
                            <p className="font-bold text-slate-800">
                              {b.customer}
                            </p>
                            <p className="text-[10px] text-slate-500 font-mono">
                              {b.email}
                            </p>
                          </div>
                        </div>
                      </td>

                      {/* Tour Package */}
                      <td className="px-6 py-4">
                        <p className="font-semibold text-slate-800 truncate max-w-[180px]">
                          {b.tour}
                        </p>
                        <p className="text-[10px] text-slate-500 font-mono">
                          {b.duration}
                        </p>
                      </td>

                      {/* Date */}
                      <td className="px-6 py-4 font-mono text-slate-600">
                        {b.date}
                      </td>

                      {/* Amount */}
                      <td className="px-6 py-4 font-mono font-bold text-slate-900">
                        {b.amount}
                      </td>

                      {/* Status */}
                      <td className="px-6 py-4 text-center">
                        {b.status === "paid" && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
                            PAID
                          </span>
                        )}
                        {b.status === "pending" && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-50 text-amber-800 border border-amber-200">
                            <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
                            PENDING
                          </span>
                        )}
                        {b.status === "cancelled" && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-rose-50 text-rose-700 border border-rose-200">
                            <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span>
                            CANCELLED
                          </span>
                        )}
                      </td>

                      {/* Action */}
                      <td className="px-6 py-4 text-right">
                        <button
                          onClick={() => alert(`Xem chi tiết đơn ${b.id}`)}
                          className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-mono text-[11px] font-semibold transition-colors"
                        >
                          Chi Tiết
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* Live System Stream / Audit Log (4 Cols) */}
        <section className="lg:col-span-4 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span className="material-symbols-outlined text-emerald-600">sensors</span>
              Nhật Ký Vận Hành
            </h3>
            <span className="text-[10px] font-mono text-emerald-700 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
              STREAM LIVE
            </span>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200/90 shadow-[0_2px_12px_rgba(0,0,0,0.03)] p-4 sm:p-5 space-y-4">
            <div className="space-y-3">
              {systemLogs.map((log, idx) => (
                <div
                  key={idx}
                  className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 hover:border-slate-300 transition-all flex flex-col gap-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span
                      className={`text-[9px] font-mono font-bold px-2 py-0.5 rounded border ${log.color}`}
                    >
                      {log.tag}
                    </span>
                    <span className="font-mono text-[10px] text-slate-500">
                      {log.time}
                    </span>
                  </div>
                  <p className="text-xs text-slate-800 font-medium leading-relaxed">
                    {log.text}
                  </p>
                </div>
              ))}
            </div>

            {/* Quick System Diagnostics */}
            <div className="pt-4 border-t border-slate-100 space-y-2 text-xs font-mono">
              <div className="flex justify-between text-slate-600">
                <span>AI ROUTE GENERATOR</span>
                <span className="text-emerald-600 font-bold">ONLINE (100%)</span>
              </div>
              <div className="flex justify-between text-slate-600">
                <span>DATABASE LATENCY</span>
                <span className="text-blue-600 font-bold">18ms (OPTIMAL)</span>
              </div>
              <div className="flex justify-between text-slate-600">
                <span>PAYMENT GATEWAY</span>
                <span className="text-emerald-600 font-bold">CONNECTED</span>
              </div>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
