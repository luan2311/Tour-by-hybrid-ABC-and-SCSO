import { Link, useNavigate } from "react-router-dom";

export default function AdminLoginPage() {
  const navigate = useNavigate();

  const handleLogin = (e) => {
    e.preventDefault();
    navigate("/admin/dashboard");
  };

  return (
    <div className="min-h-screen flex overflow-hidden bg-[#f8f9ff] font-['Inter'] text-[#0b1c30]">
      {/* Left Side: Editorial Visual Anchor */}
      <section className="hidden lg:flex lg:w-7/12 relative bg-[#213145] items-center justify-center">
        <div className="absolute inset-0 z-0">
          <img
            className="w-full h-full object-cover opacity-80 mix-blend-luminosity"
            alt="Cinematic wide shot of Ha Long Bay limestone karsts at sunrise"
            src="https://lh3.googleusercontent.com/aida-public/AB6AXuBflJDZaUejDZLLBu6B3Yzb-B8HPljOlJ0k4FLVWPexhNz95D-_IIHkmIB4jSiq1A_6Qm5MFryYFzBfwKAcg647vtTsuSlOlQWGPVto2d1_k-nHLu5Alv0XlHfqAW7qCd8gXcrvOlo-jKKI5A2ALKF-dbjdf9Ln5ZE1giYbw5q6IAj1wCbj3ALxzOCZzW3MK7U2VZapJ-SkzyMUFTDJleCtVAM7zI40l0FvCtBecDjJV82GVuJmE6P56dY8COUgu3mCvYIOXc6-Obe4"
          />
          <div className="absolute inset-0 bg-gradient-to-tr from-[#213145] via-transparent to-transparent opacity-60"></div>
        </div>
        <div className="relative z-10 px-16 max-w-2xl">
          <div className="mb-8">
            <span className="text-[#dae2ff] font-['Manrope'] font-bold tracking-[0.2em] uppercase text-xs mb-4 block">
              Cartographic Excellence
            </span>
            <h1 className="text-5xl font-['Manrope'] font-extrabold text-white leading-tight tracking-tight">
              Kiến tạo hành trình <br />
              <span className="text-[#6ffbbe]">vượt thời gian.</span>
            </h1>
          </div>
        </div>
        {/* Absolute Bottom Navigation Anchor */}
        <div className="absolute bottom-12 left-16 flex items-center gap-2">
          <div className="w-3 h-3 bg-[#6ffbbe] rounded-full"></div>
          <span className="font-['Manrope'] font-black text-white text-xl tracking-tight">
            VietVoyage Admin
          </span>
        </div>
      </section>

      {/* Right Side: Minimalist Login Form */}
      <section className="w-full lg:w-5/12 bg-[#f8f9ff] flex flex-col justify-center px-8 sm:px-16 md:px-24 lg:px-20 xl:px-32">
        <div className="max-w-md w-full mx-auto lg:mx-0">
          <header className="mb-10">
            <h2 className="text-3xl font-['Manrope'] font-bold text-[#0b1c30] mb-3 tracking-tight">
              Chào mừng bạn trở lại!
            </h2>
            <p className="text-[#424654] leading-relaxed">
              Vui lòng nhập thông tin để truy cập hệ thống quản trị.
            </p>
          </header>

          <form className="space-y-6" onSubmit={handleLogin}>
            <div className="space-y-2">
              <label
                className="block text-xs font-bold uppercase tracking-wider text-[#737785]"
                htmlFor="email"
              >
                Email / Tên đăng nhập
              </label>
              <div className="relative group">
                <input
                  className="w-full bg-[#dce9ff] border-none rounded-xl py-3.5 px-4 focus:ring-0 focus:bg-[#e5eeff] transition-all text-[#0b1c30] placeholder:text-gray-500"
                  id="email"
                  type="email"
                  placeholder="admin@vietvoyage.vn"
                  required
                />
              </div>
            </div>

            <div className="space-y-2">
              <label
                className="block text-xs font-bold uppercase tracking-wider text-[#737785]"
                htmlFor="password"
              >
                Mật khẩu
              </label>
              <div className="relative group">
                <input
                  className="w-full bg-[#dce9ff] border-none rounded-xl py-3.5 px-4 focus:ring-0 focus:bg-[#e5eeff] transition-all text-[#0b1c30] placeholder:text-gray-500"
                  id="password"
                  type="password"
                  placeholder="••••••••"
                  required
                />
              </div>
            </div>

            <button
              className="w-full bg-gradient-to-r from-[#0040a1] to-[#0056d2] text-white font-['Manrope'] font-bold py-4 px-6 rounded-xl hover:opacity-95 transform active:scale-[0.98] transition-all flex items-center justify-center gap-2 shadow-lg shadow-blue-500/20"
              type="submit"
            >
              Đăng nhập
            </button>
          </form>

          <div className="mt-8 text-center">
            <Link
              to="/"
              className="text-sm font-semibold text-[#0040a1] hover:underline"
            >
              Quay về trang chủ
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
