import { useState, useEffect } from "react";
import { Outlet, Link, useLocation, useNavigate } from "react-router-dom";

export default function AdminLayout() {
  const location = useLocation();
  const navigate = useNavigate();

  // Sidebar collapse state (saved in localStorage for persistence)
  const [collapsed, setCollapsed] = useState(() => {
    return localStorage.getItem("vietvoyage_sidebar_collapsed") === "true";
  });

  // Mobile drawer state
  const [mobileOpen, setMobileOpen] = useState(false);

  // User menu & notifications popovers
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  // Persist sidebar state
  useEffect(() => {
    localStorage.setItem("vietvoyage_sidebar_collapsed", collapsed);
  }, [collapsed]);

  // Close mobile drawer on route change
  useEffect(() => {
    setMobileOpen(false);
    setUserMenuOpen(false);
    setNotifOpen(false);
  }, [location.pathname]);

  // Keyboard shortcut listener: Ctrl+B to toggle sidebar, Ctrl+K or / to focus search
  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "b") {
        e.preventDefault();
        setCollapsed((prev) => !prev);
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        const searchInput = document.getElementById("admin-global-search");
        if (searchInput) searchInput.focus();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  // Determine current page title for breadcrumb
  const getBreadcrumb = () => {
    const path = location.pathname;
    if (path.includes("/admin/dashboard")) {
      return { title: "Dashboard Điều Hành", icon: "space_dashboard", category: "Giám Sát" };
    }
    if (path.includes("/admin/tour/new")) {
      return { title: "Tạo Tour Mới (AI)", icon: "add_circle", category: "Sản Phẩm" };
    }
    if (path.includes("/admin/tour/") && path.includes("/edit")) {
      return { title: "Chỉnh Sửa Tour", icon: "edit_note", category: "Sản Phẩm" };
    }
    if (path.includes("/admin/tours")) {
      return { title: "Quản Lý Danh Sách Tours", icon: "travel_explore", category: "Sản Phẩm" };
    }
    return { title: "Quản Trị Hệ Thống", icon: "terminal", category: "Vận Hành" };
  };

  const breadcrumb = getBreadcrumb();

  const handleLogout = () => {
    localStorage.removeItem("userInfo");
    navigate("/admin/login");
  };

  // Nav item definition
  const navSections = [
    {
      group: "TỔNG QUAN",
      items: [
        {
          to: "/admin/dashboard",
          label: "Dashboard",
          icon: "space_dashboard",
          badge: "Live",
          badgeColor: "bg-emerald-50 text-emerald-700 border border-emerald-200",
        },
        {
          to: "/admin/tours",
          label: "Quản lý Tours",
          icon: "travel_explore",
          badge: "320",
          badgeColor: "bg-blue-50 text-blue-700 border border-blue-200",
        },
        // {
        //   to: "/admin/tour/new",
        //   label: "Tạo Tour AI",
        //   icon: "add_circle",
        //   badge: "New",
        //   badgeColor: "bg-amber-50 text-amber-800 border border-amber-200",
        // },
      ],
    },
    {
      group: "KINH DOANH & ĐƠN HÀNG",
      items: [
        {
          to: "#orders",
          label: "Đơn Đặt Tour",
          icon: "receipt_long",
          badge: "145",
          badgeColor: "bg-slate-100 text-slate-700 border border-slate-200",
          onClick: (e) => {
            e.preventDefault();
            navigate("/admin/dashboard#recent-bookings");
          },
        },
        {
          to: "#customers",
          label: "Khách Hàng",
          icon: "groups",
          onClick: (e) => e.preventDefault(),
        },
        {
          to: "#analytics",
          label: "Báo Cáo Doanh Thu",
          icon: "insights",
          onClick: (e) => e.preventDefault(),
        },
      ],
    },
  ];

  return (
    <div className="min-h-screen bg-white text-slate-800 flex flex-col font-['Plus_Jakarta_Sans',sans-serif] selection:bg-blue-500/20 selection:text-blue-900">
      {/* Background Subtle Ambient Tone & Mesh Grid */}
      <div className="fixed inset-0 pointer-events-none z-0 overflow-hidden bg-[#fafbfc]">
        <div className="absolute -top-40 -left-40 w-96 h-96 bg-blue-500/5 rounded-full blur-[128px]"></div>
        <div className="absolute top-1/3 -right-40 w-96 h-96 bg-emerald-500/5 rounded-full blur-[140px]"></div>
        <div className="absolute inset-0 bg-[radial-gradient(#e2e8f0_1px,transparent_1px)] [background-size:24px_24px] opacity-40"></div>
      </div>

      {/* Mobile Drawer Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50 lg:hidden transition-opacity"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* SIDEBAR COMPONENT (Light Porcelain / Crisp White) */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 flex flex-col bg-white/95 backdrop-blur-2xl border-r border-slate-200/90 shadow-sm transition-all duration-300 ease-in-out ${
          collapsed ? "w-[76px]" : "w-64"
        } ${mobileOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}`}
      >
        {/* Brand & Logo Header */}
        <div className="h-16 px-4 border-b border-slate-200/80 flex items-center justify-between">
          <Link
            to="/admin/dashboard"
            className="flex items-center gap-3 overflow-hidden group"
          >
            {/* Brand Star Icon matching Client Header */}
            <div className="text-primary size-7 shrink-0 flex items-center justify-center">
              <svg
                fill="currentColor"
                viewBox="0 0 24 24"
                xmlns="http://www.w3.org/2000/svg"
                className="w-7 h-7"
              >
                <path d="M21.928 10.609a1 1 0 0 0-.94-1.253l-5.333-.775-2.385-4.836a1.002 1.002 0 0 0-1.792 0L9.093 8.58l-5.333.775a1 1 0 0 0-.554 1.705l3.859 3.762-.912 5.311a1 1 0 0 0 1.451 1.054L12 18.653l4.768 2.507a1 1 0 0 0 1.451-1.054l-.912-5.311 3.86-3.762a1 1 0 0 0 .161-.453Zm-7.38 3.515a1 1 0 0 0-.288.883l.721 4.192-3.775-1.985a1 1 0 0 0-.932 0l-3.775 1.985.721-4.192a1 1 0 0 0-.288-.883l-3.056-2.98 4.223-.614a1 1 0 0 0 .753-.544l1.888-3.826 1.888 3.826a1 1 0 0 0 .753.544l4.223.614-3.056 2.98Z"></path>
              </svg>
            </div>

            {/* Brand Title (Hidden when collapsed) */}
            {!collapsed && (
              <div className="flex items-center gap-2 min-w-0">
                <h2 className="text-lg font-bold tracking-tight text-slate-900 whitespace-nowrap font-['Plus_Jakarta_Sans']">
                  Du Lịch Việt
                </h2>
                <span className="text-[10px] font-bold font-mono tracking-wider uppercase px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                  Admin
                </span>
              </div>
            )}
          </Link>

          {/* Collapse Toggle (Desktop only) */}
          <button
            onClick={() => setCollapsed(!collapsed)}
            title={collapsed ? "Mở rộng sidebar (Ctrl+B)" : "Thu gọn sidebar (Ctrl+B)"}
            className="hidden lg:flex items-center justify-center w-7 h-7 rounded-lg text-slate-400 hover:text-slate-800 hover:bg-slate-100 transition-colors"
          >
            <span className="material-symbols-outlined text-lg">
              {collapsed ? "last_page" : "first_page"}
            </span>
          </button>
        </div>

        {/* Live Operational Status Strip */}
        {!collapsed && (
          <div className="mx-3 my-3 px-3 py-2 rounded-xl bg-slate-50 border border-slate-200/80 flex items-center justify-between text-[11px]">
            <div className="flex items-center gap-2">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-500 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-600"></span>
              </span>
              <span className="font-mono text-slate-700 font-semibold tracking-wider text-[10px]">
                OPS TELEMETRY
              </span>
            </div>
            <span className="font-mono text-[10px] text-emerald-700 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
              STABLE
            </span>
          </div>
        )}

        {/* Navigation Items */}
        <nav className="flex-1 overflow-y-auto px-2 py-2 space-y-6">
          {navSections.map((section, idx) => (
            <div key={idx} className="space-y-1">
              {!collapsed && (
                <div className="px-3 pb-1 text-[10px] font-mono font-bold tracking-widest uppercase text-slate-500">
                  {section.group}
                </div>
              )}

              {section.items.map((item, itemIdx) => {
                const isActive =
                  location.pathname === item.to ||
                  (item.to === "/admin/tours" &&
                    location.pathname.startsWith("/admin/tour/") &&
                    !location.pathname.includes("/new"));

                return (
                  <div key={itemIdx} className="relative group">
                    <Link
                      to={item.to}
                      onClick={item.onClick}
                      className={`relative flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold transition-all duration-200 ${
                        isActive
                          ? "bg-blue-50/90 text-blue-700 border border-blue-200/90 shadow-sm shadow-blue-500/5 font-bold"
                          : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/80"
                      } ${collapsed ? "justify-center" : ""}`}
                    >
                      {/* Active Indicator Bar on Left */}
                      {isActive && (
                        <span className="absolute left-0 top-1/2 -translate-y-1/2 w-1.5 h-5 bg-gradient-to-b from-blue-600 to-indigo-600 rounded-r-full shadow-sm"></span>
                      )}

                      <span
                        className={`material-symbols-outlined text-[22px] transition-transform duration-200 ${
                          isActive
                            ? "text-blue-600 scale-105"
                            : "text-slate-500 group-hover:text-slate-800 group-hover:scale-105"
                        }`}
                      >
                        {item.icon}
                      </span>

                      {!collapsed && (
                        <span className="truncate flex-1 font-medium">
                          {item.label}
                        </span>
                      )}

                      {!collapsed && item.badge && (
                        <span
                          className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded-full ${item.badgeColor}`}
                        >
                          {item.badge}
                        </span>
                      )}
                    </Link>

                    {/* Floating Tooltip in Collapsed Rail Mode */}
                    {collapsed && (
                      <div className="absolute left-full top-1/2 -translate-y-1/2 ml-3 px-3 py-1.5 bg-slate-900 text-white text-xs font-semibold rounded-lg shadow-xl border border-slate-800 whitespace-nowrap opacity-0 group-hover:opacity-100 pointer-events-none transition-opacity duration-200 z-50 flex items-center gap-2">
                        <span>{item.label}</span>
                        {item.badge && (
                          <span
                            className={`text-[10px] font-mono px-1.5 py-0.2 rounded ${item.badgeColor}`}
                          >
                            {item.badge}
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          ))}

        </nav>

        {/* Footer Actions & Operator Profile */}
        <div className="p-3 border-t border-slate-200/90 bg-slate-50/60 space-y-2">
          {/* Quick Client Site Link */}
          <Link
            to="/"
            target="_blank"
            rel="noreferrer"
            className={`flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:text-blue-700 hover:bg-slate-100 transition-colors ${
              collapsed ? "justify-center" : ""
            }`}
            title="Mở giao diện khách hàng"
          >
            <span className="material-symbols-outlined text-lg">open_in_new</span>
            {!collapsed && <span>Xem Trang Khách Hàng</span>}
          </Link>

          {/* Operator Profile Card */}
          <div
            className={`flex items-center gap-3 p-2 rounded-xl bg-white border border-slate-200/80 shadow-xs ${
              collapsed ? "justify-center" : ""
            }`}
          >
            <div className="relative shrink-0">
              <img
                src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=120&q=80"
                alt="Avatar"
                className="w-8 h-8 rounded-full object-cover ring-2 ring-blue-500/30"
              />
              <span className="absolute bottom-0 right-0 w-2.5 h-2.5 rounded-full bg-emerald-500 ring-2 ring-white"></span>
            </div>

            {!collapsed && (
              <div className="flex-1 min-w-0">
                <p className="text-xs font-bold text-slate-900 truncate">
                  Admin Navigator
                </p>
                <p className="text-[10px] text-slate-500 truncate font-mono">
                  Super Operator
                </p>
              </div>
            )}

            {!collapsed && (
              <button
                onClick={handleLogout}
                title="Đăng xuất"
                className="text-slate-400 hover:text-rose-600 p-1.5 rounded-lg hover:bg-rose-50 transition-colors"
              >
                <span className="material-symbols-outlined text-base">logout</span>
              </button>
            )}
          </div>
        </div>
      </aside>

      {/* TOP COMMAND HEADER (Crisp Light Translucent) */}
      <header
        className={`fixed top-0 right-0 z-40 h-16 bg-white/85 backdrop-blur-xl border-b border-slate-200/90 shadow-xs transition-all duration-300 flex items-center justify-between px-4 lg:px-8 ${
          collapsed ? "left-0 lg:left-[76px]" : "left-0 lg:left-64"
        }`}
      >
        {/* Left: Mobile Toggle & Breadcrumb */}
        <div className="flex items-center gap-4">
          {/* Hamburger button for mobile */}
          <button
            onClick={() => setMobileOpen(true)}
            className="lg:hidden p-2 text-slate-600 hover:text-slate-900 rounded-lg hover:bg-slate-100 transition-colors"
          >
            <span className="material-symbols-outlined text-2xl">menu</span>
          </button>

          {/* Breadcrumb Display */}
          <div className="flex items-center gap-2 text-xs">
            <span className="font-mono text-slate-500 uppercase tracking-wider hidden sm:inline">
              DU LỊCH VIỆT
            </span>
            <span className="text-slate-400 hidden sm:inline">/</span>
            <span className="font-mono px-2 py-0.5 rounded bg-slate-100 text-blue-700 font-bold text-[11px] border border-slate-200">
              {breadcrumb.category}
            </span>
            <span className="text-slate-400">/</span>
            <div className="flex items-center gap-1.5 text-slate-900 font-bold text-sm">
              <span className="material-symbols-outlined text-blue-600 text-lg">
                {breadcrumb.icon}
              </span>
              <span>{breadcrumb.title}</span>
            </div>
          </div>
        </div>

        {/* Center / Right Controls */}
        <div className="flex items-center gap-3">
          {/* Global Search Bar */}
          <div className="relative hidden md:block w-72">
            <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 text-lg">
              search
            </span>
            <input
              id="admin-global-search"
              type="text"
              placeholder="Tìm tour, đơn hàng, khách... (Ctrl+K)"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-slate-50 hover:bg-slate-100/80 focus:bg-white text-xs text-slate-800 placeholder-slate-400 pl-9 pr-12 py-2 rounded-xl border border-slate-200 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500/20 transition-all font-medium"
            />
            <kbd className="absolute right-2.5 top-1/2 -translate-y-1/2 px-1.5 py-0.5 bg-white border border-slate-200 rounded text-[10px] font-mono text-slate-400 pointer-events-none shadow-xs">
              ⌘K
            </kbd>
          </div>

          {/* Live Node Telemetry Chip */}
          <div className="hidden xl:flex items-center gap-2 px-2.5 py-1.5 rounded-lg bg-slate-50 border border-slate-200 text-[11px] font-mono text-slate-600">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
            <span>PING: 24ms</span>
          </div>

          {/* Notification Button & Dropdown */}
          <div className="relative">
            <button
              onClick={() => {
                setNotifOpen(!notifOpen);
                setUserMenuOpen(false);
              }}
              title="Thông báo hệ thống"
              className="relative p-2 rounded-xl text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition-colors border border-transparent hover:border-slate-200"
            >
              <span className="material-symbols-outlined text-xl">notifications</span>
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-blue-600 ring-2 ring-white"></span>
            </button>

            {notifOpen && (
              <div className="absolute right-0 mt-2 w-80 bg-white border border-slate-200 rounded-2xl shadow-xl p-4 z-50 space-y-3 font-sans">
                <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                  <span className="text-xs font-bold text-slate-900 uppercase tracking-wider font-mono">
                    Thông báo trực tiếp (3)
                  </span>
                  <span className="text-[10px] text-blue-600 cursor-pointer hover:underline font-semibold">
                    Đã đọc tất cả
                  </span>
                </div>
                <div className="space-y-2 text-xs">
                  <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 flex gap-2.5">
                    <span className="material-symbols-outlined text-emerald-600 text-base shrink-0">
                      check_circle
                    </span>
                    <div>
                      <p className="font-semibold text-slate-800">
                        Đơn #DV-9482 đã thanh toán
                      </p>
                      <p className="text-[10px] text-slate-500 font-mono">
                        45.000.000 ₫ • 5 phút trước
                      </p>
                    </div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 flex gap-2.5">
                    <span className="material-symbols-outlined text-blue-600 text-base shrink-0">
                      auto_awesome
                    </span>
                    <div>
                      <p className="font-semibold text-slate-800">
                        AI sinh thành công Tour Ninh Bình
                      </p>
                      <p className="text-[10px] text-slate-500 font-mono">
                        Tự động tối ưu lộ trình • 24 phút trước
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>

          <div className="h-6 w-[1px] bg-slate-200"></div>

          {/* User Profile Popover */}
          <div className="relative">
            <button
              onClick={() => {
                setUserMenuOpen(!userMenuOpen);
                setNotifOpen(false);
              }}
              className="flex items-center gap-2.5 pl-1.5 pr-2 py-1 rounded-xl hover:bg-slate-100 transition-colors border border-transparent hover:border-slate-200 group"
            >
              <img
                src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=120&q=80"
                alt="Admin"
                className="w-8 h-8 rounded-full object-cover ring-2 ring-blue-500/20 group-hover:ring-blue-500 transition-all"
              />
              <div className="hidden sm:block text-left">
                <p className="text-xs font-bold text-slate-900 leading-tight">
                  Admin Navigator
                </p>
                <p className="text-[10px] text-emerald-600 font-mono font-semibold">
                  Super Admin
                </p>
              </div>
              <span className="material-symbols-outlined text-slate-400 text-base">
                expand_more
              </span>
            </button>

            {userMenuOpen && (
              <div className="absolute right-0 mt-2 w-56 bg-white border border-slate-200 rounded-2xl shadow-xl p-2 z-50 space-y-1 font-sans">
                <div className="px-3 py-2 border-b border-slate-100">
                  <p className="text-xs font-bold text-slate-900">Admin Navigator</p>
                  <p className="text-[11px] text-slate-500 font-mono">admin@tour.vn</p>
                </div>
                <Link
                  to="/"
                  target="_blank"
                  className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs text-slate-700 hover:text-blue-700 hover:bg-blue-50 transition-colors"
                >
                  <span className="material-symbols-outlined text-base">public</span>
                  <span>Mở Trang Khách Hàng</span>
                </Link>
                <Link
                  to="/admin/tours"
                  className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs text-slate-700 hover:text-blue-700 hover:bg-blue-50 transition-colors"
                >
                  <span className="material-symbols-outlined text-base">travel_explore</span>
                  <span>Kho Dữ Liệu Tour</span>
                </Link>
                <div className="border-t border-slate-100 my-1"></div>
                <button
                  onClick={handleLogout}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs text-rose-600 hover:bg-rose-50 transition-colors text-left font-semibold"
                >
                  <span className="material-symbols-outlined text-base">logout</span>
                  <span>Đăng Xuất Hệ Thống</span>
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* MAIN CONTENT STAGE */}
      <main
        className={`flex-1 flex flex-col pt-16 transition-all duration-300 ease-in-out relative z-10 ${
          collapsed ? "lg:pl-[76px]" : "lg:pl-64"
        }`}
      >
        <div className="p-4 sm:p-6 lg:p-8 flex-1 max-w-[1680px] w-full mx-auto">
          <Outlet />
        </div>

        {/* TELEMETRY FOOTER (Clean White / Slate) */}
        <footer className="mt-auto px-6 lg:px-8 py-5 border-t border-slate-200/90 bg-white/90 backdrop-blur-md flex flex-col sm:flex-row items-center justify-between gap-4 text-[11px] font-mono text-slate-500">
          <div className="flex items-center gap-3">
            <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
            <span className="font-semibold text-slate-700">DU LỊCH VIỆT • ADMIN SUITE • V2.6.4</span>
            <span className="text-slate-300">|</span>
            <span className="text-slate-500">SECURE SHELL LVL 4</span>
          </div>

          <div className="flex items-center gap-6 text-slate-500">
            <Link to="/admin/dashboard" className="hover:text-blue-600 transition-colors">
              Bảng Giám Sát
            </Link>
            <Link to="/admin/tours" className="hover:text-blue-600 transition-colors">
              Kho Tour
            </Link>
            <a
              href="https://github.com"
              target="_blank"
              rel="noreferrer"
              className="hover:text-blue-600 transition-colors"
            >
              Tài Liệu API
            </a>
            <span className="text-slate-300">|</span>
            <span className="text-slate-400">© 2026 DU LỊCH VIỆT TECH</span>
          </div>
        </footer>
      </main>
    </div>
  );
}
