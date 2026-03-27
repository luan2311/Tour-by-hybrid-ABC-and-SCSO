import { Link } from "react-router-dom";
export default function Header() {
  return (
    <header className="flex items-center justify-between whitespace-nowrap border-b border-solid border-[#E5E7EB] px-6 py-4 bg-white/80 backdrop-blur-sm sticky top-0 z-50">
      {" "}
      <Link to="/" className="flex items-center gap-4">
        {" "}
        <div className="text-primary size-7">
          {" "}
          <svg
            fill="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            {" "}
            <path d="M21.928 10.609a1 1 0 0 0-.94-1.253l-5.333-.775-2.385-4.836a1.002 1.002 0 0 0-1.792 0L9.093 8.58l-5.333.775a1 1 0 0 0-.554 1.705l3.859 3.762-.912 5.311a1 1 0 0 0 1.451 1.054L12 18.653l4.768 2.507a1 1 0 0 0 1.451-1.054l-.912-5.311 3.86-3.762a1 1 0 0 0 .161-.453Zm-7.38 3.515a1 1 0 0 0-.288.883l.721 4.192-3.775-1.985a1 1 0 0 0-.932 0l-3.775 1.985.721-4.192a1 1 0 0 0-.288-.883l-3.056-2.98 4.223-.614a1 1 0 0 0 .753-.544l1.888-3.826 1.888 3.826a1 1 0 0 0 .753.544l4.223.614-3.056 2.98Z"></path>{" "}
          </svg>{" "}
        </div>{" "}
        <h2 className="text-lg font-bold tracking-tight">Du Lịch Việt</h2>{" "}
      </Link>{" "}
      <nav className="hidden md:flex flex-1 justify-center gap-9">
        {" "}
        <Link
          className="text-sm font-medium hover:text-primary transition-colors"
          to="/"
        >
          Trang chủ
        </Link>{" "}
        <Link
          className="text-sm font-medium hover:text-primary transition-colors"
          to="/about"
        >
          Giới thiệu
        </Link>{" "}
        <Link
          className="text-sm font-medium hover:text-primary transition-colors"
          to="/contact"
        >
          Liên hệ
        </Link>{" "}
      </nav>{" "}
      <div className="flex gap-4 items-center">
        {" "}
        <Link
          to="/admin/login"
          className="text-sm font-medium text-slate-500 hover:text-primary transition-colors"
        >
          Admin Login
        </Link>{" "}
      </div>{" "}
    </header>
  );
}
