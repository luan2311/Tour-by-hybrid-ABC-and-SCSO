import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authService } from "../../services/api";

export default function AdminLoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@tour.vn");
  const [password, setPassword] = useState("admin123");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await authService.login(email, password);

      if (res.data.success) {
        // Lưu thông tin user và token vào localStorage
        localStorage.setItem("userInfo", JSON.stringify(res.data.data));
        navigate("/admin/dashboard");
      } else {
        setError("Đăng nhập thất bại. Vui lòng thử lại.");
      }
    } catch (err) {
      const msg =
        err?.response?.data?.message ||
        err?.response?.data?.detail ||
        "Không thể kết nối đến server. Vui lòng kiểm tra backend.";
      setError(msg);
    } finally {
      setLoading(false);
    }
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

          {/* Hint box */}
          {/* <div className="bg-white/10 backdrop-blur-sm border border-white/20 rounded-xl p-4 mt-6">
            <p className="text-[#dae2ff] text-xs font-bold uppercase tracking-widest mb-2">
              Tài khoản mặc định
            </p>
            <p className="text-white text-sm">
              Email: <span className="font-mono font-bold">admin@tour.vn</span>
            </p>
            <p className="text-white text-sm">
              Mật khẩu: <span className="font-mono font-bold">admin123</span>
            </p>
          </div> */}
        </div>

        {/* Absolute Bottom Navigation Anchor */}
        <div className="absolute bottom-12 left-16 flex items-center gap-3">
          <div className="text-primary size-7 shrink-0 text-white">
            <svg
              fill="currentColor"
              viewBox="0 0 24 24"
              xmlns="http://www.w3.org/2000/svg"
              className="w-7 h-7"
            >
              <path d="M21.928 10.609a1 1 0 0 0-.94-1.253l-5.333-.775-2.385-4.836a1.002 1.002 0 0 0-1.792 0L9.093 8.58l-5.333.775a1 1 0 0 0-.554 1.705l3.859 3.762-.912 5.311a1 1 0 0 0 1.451 1.054L12 18.653l4.768 2.507a1 1 0 0 0 1.451-1.054l-.912-5.311 3.86-3.762a1 1 0 0 0 .161-.453Zm-7.38 3.515a1 1 0 0 0-.288.883l.721 4.192-3.775-1.985a1 1 0 0 0-.932 0l-3.775 1.985.721-4.192a1 1 0 0 0-.288-.883l-3.056-2.98 4.223-.614a1 1 0 0 0 .753-.544l1.888-3.826 1.888 3.826a1 1 0 0 0 .753.544l4.223.614-3.056 2.98Z"></path>
            </svg>
          </div>
          <span className="font-bold text-white text-xl tracking-tight">
            Du Lịch Việt Admin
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

          {error && (
            <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-xl text-red-600 text-sm font-medium">
              {error}
            </div>
          )}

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
                  placeholder="admin@tour.vn"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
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
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <button
              className="w-full bg-gradient-to-r from-[#0040a1] to-[#0056d2] text-white font-['Manrope'] font-bold py-4 px-6 rounded-xl hover:opacity-95 transform active:scale-[0.98] transition-all flex items-center justify-center gap-2 shadow-lg shadow-blue-500/20 disabled:opacity-60 disabled:cursor-not-allowed"
              type="submit"
              disabled={loading}
            >
              {loading ? (
                <>
                  <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  Đang đăng nhập...
                </>
              ) : (
                "Đăng nhập"
              )}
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
