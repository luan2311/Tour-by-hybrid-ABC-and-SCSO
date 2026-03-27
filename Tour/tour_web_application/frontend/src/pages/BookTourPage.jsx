import { Link } from "react-router-dom";
export default function BookTourPage() {
  return (
    <div className="mx-auto max-w-3xl bg-white border border-gray-200 rounded-xl p-8 shadow-lg mt-10">
      {" "}
      <h1 className="text-3xl font-black text-center mb-8">
        Thông Tin Đặt Tour
      </h1>{" "}
      <form className="space-y-6">
        {" "}
        <div className="space-y-4">
          {" "}
          <h3 className="font-bold text-lg border-b pb-2">
            Thông tin liên hệ
          </h3>{" "}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {" "}
            <div>
              {" "}
              <label className="block text-sm font-medium mb-1">
                Họ và tên *
              </label>{" "}
              <input
                type="text"
                className="w-full rounded-lg border-gray-300 h-10 px-3 border"
                required
              />{" "}
            </div>{" "}
            <div>
              {" "}
              <label className="block text-sm font-medium mb-1">
                Email *
              </label>{" "}
              <input
                type="email"
                className="w-full rounded-lg border-gray-300 h-10 px-3 border"
                required
              />{" "}
            </div>{" "}
            <div>
              {" "}
              <label className="block text-sm font-medium mb-1">
                Số điện thoại *
              </label>{" "}
              <input
                type="tel"
                className="w-full rounded-lg border-gray-300 h-10 px-3 border"
                required
              />{" "}
            </div>{" "}
            <div>
              {" "}
              <label className="block text-sm font-medium mb-1">
                Địa chỉ
              </label>{" "}
              <input
                type="text"
                className="w-full rounded-lg border-gray-300 h-10 px-3 border"
              />{" "}
            </div>{" "}
          </div>{" "}
        </div>{" "}
        <div className="space-y-4">
          {" "}
          <h3 className="font-bold text-lg border-b pb-2">
            Số lượng khách
          </h3>{" "}
          <div className="grid grid-cols-2 gap-4">
            {" "}
            <div>
              {" "}
              <label className="block text-sm font-medium mb-1">
                Người lớn
              </label>{" "}
              <input
                type="number"
                defaultValue="2"
                min="1"
                className="w-full rounded-lg border-gray-300 h-10 px-3 border"
              />{" "}
            </div>{" "}
            <div>
              {" "}
              <label className="block text-sm font-medium mb-1">
                Trẻ em (Dưới 12 tuổi)
              </label>{" "}
              <input
                type="number"
                defaultValue="0"
                min="0"
                className="w-full rounded-lg border-gray-300 h-10 px-3 border"
              />{" "}
            </div>{" "}
          </div>{" "}
        </div>{" "}
        <div className="pt-4 flex justify-end gap-4">
          {" "}
          <Link
            to="/"
            className="flex items-center justify-center rounded-lg h-12 px-6 bg-gray-200 text-[#111618] font-bold hover:bg-gray-300 transition-colors"
          >
            {" "}
            Hủy{" "}
          </Link>{" "}
          <button
            type="submit"
            className="flex items-center justify-center rounded-lg h-12 px-8 bg-primary text-white font-bold hover:bg-opacity-90 transition-colors"
          >
            {" "}
            Xác Nhận Đặt Tour{" "}
          </button>{" "}
        </div>{" "}
      </form>{" "}
    </div>
  );
}
