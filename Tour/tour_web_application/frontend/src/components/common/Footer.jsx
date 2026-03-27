export default function Footer() {
  return (
    <footer className="mt-20 border-t border-[#E5E7EB] pt-10 pb-8">
      {" "}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-8 px-4">
        {" "}
        <div className="col-span-1 md:col-span-2">
          {" "}
          <div className="flex items-center gap-4">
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
            <h2 className="text-lg font-bold tracking-tight">
              Du Lịch Việt
            </h2>{" "}
          </div>{" "}
          <p className="mt-4 text-slate-500 text-sm max-w-sm">
            {" "}
            Chuyên cung cấp các tour du lịch chất lượng cao, mang đến những trải
            nghiệm khó quên tại các điểm đến tuyệt vời trên khắp Việt Nam.{" "}
          </p>{" "}
        </div>{" "}
        <div>
          {" "}
          <h4 className="font-bold mb-4">Liên kết nhanh</h4>{" "}
          <ul className="space-y-2 text-sm">
            {" "}
            <li>
              <a
                className="text-slate-500 hover:text-primary transition-colors"
                href="#"
              >
                Về chúng tôi
              </a>
            </li>{" "}
            <li>
              <a
                className="text-slate-500 hover:text-primary transition-colors"
                href="#"
              >
                Các tour nổi bật
              </a>
            </li>{" "}
            <li>
              <a
                className="text-slate-500 hover:text-primary transition-colors"
                href="#"
              >
                Chính sách & Điều khoản
              </a>
            </li>{" "}
            <li>
              <a
                className="text-slate-500 hover:text-primary transition-colors"
                href="#"
              >
                Liên hệ
              </a>
            </li>{" "}
          </ul>{" "}
        </div>{" "}
        <div>
          {" "}
          <h4 className="font-bold mb-4">Liên hệ</h4>{" "}
          <ul className="space-y-2 text-sm text-slate-500">
            {" "}
            <li>Email: contact@dulichviet.com</li>{" "}
            <li>Phone: (+84) 123 456 789</li>{" "}
            <li>Địa chỉ: 123 Đường ABC, Quận 1, TP.HCM</li>{" "}
          </ul>{" "}
        </div>{" "}
      </div>{" "}
      <div className="mt-10 pt-6 border-t border-[#E5E7EB] text-center text-sm text-slate-500">
        {" "}
        <p>© 2024 Du Lịch Việt. All rights reserved.</p>{" "}
      </div>{" "}
    </footer>
  );
}
