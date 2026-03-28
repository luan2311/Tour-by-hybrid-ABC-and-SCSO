import { Outlet, Link, useLocation } from "react-router-dom";

export default function AdminLayout() {
  const location = useLocation();

  return (
    <div className="bg-surface text-on-surface flex min-h-screen">
      {/* SideNavBar Component */}
      <aside className="bg-[#213145] dark:bg-slate-950 h-screen w-64 fixed left-0 top-0 overflow-y-auto flex flex-col py-6 z-50">
        <div className="px-6 mb-10">
          <h1 className="text-xl font-black text-white tracking-tight">
            Viet Navigator
          </h1>
          <p className="text-xs font-['Manrope'] font-bold text-[#dae2ff] tracking-widest uppercase opacity-70">
            Operational Suite
          </p>
        </div>
        <nav className="flex-1 space-y-1">
          <Link
            to="/admin/dashboard"
            className={`flex items-center gap-3 px-4 py-3 mx-2 my-1 rounded-full font-['Manrope'] font-bold text-sm tracking-wide transition-all duration-200 ${location.pathname === "/admin/dashboard" ? "bg-[#dae2ff] text-[#001847]" : "text-slate-300 hover:text-white hover:bg-white/10"}`}
          >
            <span className="material-symbols-outlined">dashboard</span>
            <span>Dashboard</span>
          </Link>
          <Link
            to="/admin/tours"
            className={`flex items-center gap-3 px-4 py-3 mx-2 my-1 rounded-full font-['Manrope'] font-bold text-sm tracking-wide transition-all duration-200 ${location.pathname === "/admin/tours" ? "bg-[#dae2ff] text-[#001847]" : "text-slate-300 hover:text-white hover:bg-white/10"}`}
          >
            <span
              className="material-symbols-outlined"
              style={
                location.pathname === "/admin/tours"
                  ? { fontVariationSettings: "'FILL' 1" }
                  : {}
              }
            >
              explore
            </span>
            <span>Tours</span>
          </Link>
          <Link
            to="#"
            className="flex items-center gap-3 text-slate-300 hover:text-white px-4 py-3 mx-2 my-1 hover:bg-white/10 rounded-full transition-all duration-200 font-['Manrope'] font-bold text-sm tracking-wide"
          >
            <span className="material-symbols-outlined">shopping_cart</span>
            <span>Orders</span>
          </Link>
          <Link
            to="#"
            className="flex items-center gap-3 text-slate-300 hover:text-white px-4 py-3 mx-2 my-1 hover:bg-white/10 rounded-full transition-all duration-200 font-['Manrope'] font-bold text-sm tracking-wide"
          >
            <span className="material-symbols-outlined">group</span>
            <span>Customers</span>
          </Link>
          <Link
            to="#"
            className="flex items-center gap-3 text-slate-300 hover:text-white px-4 py-3 mx-2 my-1 hover:bg-white/10 rounded-full transition-all duration-200 font-['Manrope'] font-bold text-sm tracking-wide"
          >
            <span className="material-symbols-outlined">analytics</span>
            <span>Reports</span>
          </Link>
        </nav>
        <div className="mt-auto pt-6 border-t border-white/10">
          {/* <button className="w-[calc(100%-2rem)] mx-4 mb-6 bg-primary text-white rounded-full py-3 px-6 flex items-center justify-center gap-2 font-bold text-sm transition-transform active:scale-95 shadow-lg shadow-primary/20">
            <span
              className="material-symbols-outlined"
              style={{ fontVariationSettings: "'wght' 600" }}
            >
              add
            </span>
            <span>Create New Tour</span>
          </button>
          <Link
            to="/"
            className="flex items-center gap-3 text-slate-300 hover:text-white px-4 py-2 mx-2 mb-2 transition-colors font-['Manrope'] font-bold text-xs uppercase tracking-widest"
          >
            <span className="material-symbols-outlined text-lg">public</span>
            <span>Client Site</span>
          </Link> */}
          <Link
            to="/admin/login"
            className="flex items-center gap-3 text-slate-300 hover:text-white px-4 py-2 mx-2 mb-4 transition-colors font-['Manrope'] font-bold text-xs uppercase tracking-widest"
          >
            <span className="material-symbols-outlined text-lg">logout</span>
            <span>Logout</span>
          </Link>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="ml-64 flex-1 flex flex-col min-h-[100vh]">
        {/* TopNavBar Component */}
        <header className="fixed top-0 right-0 w-[calc(100%-16rem)] h-16 z-40 bg-[#f8f9ff]/80 backdrop-blur-xl border-b border-[#c3c6d6]/15 flex justify-between items-center px-8">
          <div className="flex items-center gap-4">
            <div className="relative focus-within:ring-2 focus-within:ring-primary/20 rounded-lg">
              <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-outline">
                search
              </span>
              <input
                className="bg-surface-container-high border-none rounded-lg pl-10 pr-4 py-2 text-sm w-80 focus:ring-0"
                placeholder="Search itineraries, customers..."
                type="text"
              />
            </div>
          </div>
          <div className="flex items-center gap-6">
            <div className="flex gap-4">
              <button className="text-on-surface-variant hover:bg-surface-container-low p-2 rounded-lg transition-colors">
                <span className="material-symbols-outlined">notifications</span>
              </button>
              <button className="text-on-surface-variant hover:bg-surface-container-low p-2 rounded-lg transition-colors">
                <span className="material-symbols-outlined">help_outline</span>
              </button>
            </div>
            <div className="h-8 w-[1px] bg-outline-variant/30"></div>
            <div className="flex items-center gap-3 cursor-pointer group">
              <div className="text-right">
                <p className="text-xs font-bold text-on-surface leading-tight">
                  Admin Navigator
                </p>
                <p className="text-[10px] text-outline uppercase tracking-tighter">
                  System Manager
                </p>
              </div>
              <img
                alt="Administrator Profile"
                className="w-10 h-10 rounded-full object-cover border-2 border-primary-fixed"
                src="https://lh3.googleusercontent.com/aida-public/AB6AXuDpookIqQsLbVCCe9K9sn1dY_FlopIGtIs7o1y1NWSRNVGJYauqnMsv_Metr3jDxA00Y8RBZhSMSWYSLbo4TvQzcX8UasCQSeMPQyqefzFabh6AVpNmsQb-S6bTfjtUlQFbC55ODL8i8IQCtch0MKpwOadZnwQ3rpDbudh8FGFj_eXztoVhs6ipghHkD6OTSaRUfNLIFHFE9LG3HKUWsorjDTrfutaQ05BYBpvgOoBZlH0QNN2LN8JUfxJs2-vZ4gyk8gbPfwUz_MMu"
              />
            </div>
          </div>
        </header>

        {/* Page Canvas */}
        <div className="mt-16 p-8 flex-1">
          <Outlet />
        </div>

        {/* Footer Spacer */}
        <footer className="py-12 px-8 flex justify-between items-center text-outline text-[10px] font-bold uppercase tracking-[0.2em] mt-auto">
          <div>© 2023 Du Lịch Việt • Navigator Operational Suite</div>
          <div className="flex gap-8">
            <a className="hover:text-primary" href="#">
              Terms of Service
            </a>
            <a className="hover:text-primary" href="#">
              Data Protection
            </a>
            <a className="hover:text-primary" href="#">
              System Status
            </a>
          </div>
        </footer>
      </main>
    </div>
  );
}
