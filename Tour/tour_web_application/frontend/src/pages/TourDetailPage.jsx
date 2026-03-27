import { useParams, Link } from "react-router-dom";
export default function TourDetailPage() {
  const { id } = useParams();
  return (
    <div className="mx-auto max-w-7xl">
      {" "}
      <div className="flex flex-wrap gap-2 mb-6">
        {" "}
        <Link
          className="text-[#617d89] text-sm font-medium hover:text-primary"
          to="/"
        >
          Trang chủ
        </Link>{" "}
        <span className="text-[#617d89] text-sm font-medium">/</span>{" "}
        <span className="text-[#111618] text-sm font-medium">
          Chi tiết Tour
        </span>{" "}
      </div>{" "}
      <div className="flex flex-wrap justify-between gap-3 mb-4">
        {" "}
        <h1 className="text-[#111618] text-3xl md:text-4xl font-black leading-tight tracking-[-0.033em] min-w-72">
          {" "}
          Khám Phá Tour Du Lịch Pháp - Ý: Kinh Đô Ánh Sáng và Thành Rome Cổ
          Kính{" "}
        </h1>{" "}
      </div>{" "}
      <div className="flex items-center gap-6 text-sm text-[#617d89] mb-6">
        {" "}
        <div className="flex items-center gap-2">
          {" "}
          <span className="material-symbols-outlined">schedule</span>{" "}
          <span>Thời gian: 7 ngày 6 đêm</span>{" "}
        </div>{" "}
        <div className="flex items-center gap-2">
          {" "}
          <span className="material-symbols-outlined">flight_takeoff</span>{" "}
          <span>Khởi hành từ: TP. Hồ Chí Minh</span>{" "}
        </div>{" "}
        <div className="flex items-center gap-2">
          {" "}
          <span
            className="material-symbols-outlined text-primary"
            style={{ fontVariationSettings: "'FILL' 1" }}
          >
            star
          </span>{" "}
          <span>4.8 (25 đánh giá)</span>{" "}
        </div>{" "}
      </div>{" "}
      <div className="grid grid-cols-4 grid-rows-2 gap-4 h-[500px] mb-10">
        {" "}
        <div className="col-span-4 md:col-span-2 row-span-2 rounded-xl overflow-hidden">
          {" "}
          <div
            className="w-full h-full bg-center bg-no-repeat bg-cover"
            style={{
              backgroundImage:
                'url("https://lh3.googleusercontent.com/aida-public/AB6AXuCgK_Wy6i5xTq0juwQUiC7-_xHpzvsAGxVTD0vQE8FgwnUy5dIDJE1xXQN7EdkzVPv6_DSC-gW5tkruTB_oGGa1WgW86njOtOlhDVHh3YqDGcW_HgrwqnaQiPwENTiBu0AdmBNWkHgcYtbfoCqT_FWLPuGCa4u-Uc9DNN8knAx2bWeHJwIbfE5zaeNcrVpsPR-B7JbgqsWK8Lk-QXZcc-gnU2fVVwdO0y3vJJnH2ej071ZMcB3jvTaj1dWSfbZfLE-nokR_rJYp6Yhp")',
            }}
          ></div>{" "}
        </div>{" "}
        {/* Placeholder for smaller grid images */}{" "}
        <div className="col-span-2 md:col-span-1 rounded-xl overflow-hidden">
          {" "}
          <div
            className="w-full h-full bg-center bg-no-repeat bg-cover"
            style={{
              backgroundImage:
                'url("https://lh3.googleusercontent.com/aida-public/AB6AXuDJAm2oKoOgb3bptRSGtOCtYuRyAltG4mYW-kn7BPq38r2g8lulmF2ny812IEUQ4_0c4EKElbF9LSwgVYHDH_vvdf3RB0rDokFSSMySVWSWUOTuxi1AFZ12QszYV6eZmQudwI4rULHd20-g3HiHvTPMV4gpu54syc1__N_3ELdUJ6nl6YC1CYeVxu3Y3C4JN7D0VjldIbNo01dlsIPCQlLpAkRkv8RNi-mb8NAxOCnYBrxkojfMNX5GeBal5J9DU6b3zBv8f0Qix25g")',
            }}
          ></div>{" "}
        </div>{" "}
        <div className="col-span-2 md:col-span-1 rounded-xl overflow-hidden">
          {" "}
          <div
            className="w-full h-full bg-center bg-no-repeat bg-cover"
            style={{
              backgroundImage:
                'url("https://lh3.googleusercontent.com/aida-public/AB6AXuDD2gbdHoWqM9rppuL_2K7nrq6w3VBTLaUMnpXl7rNdNKlsdoNq_E8ci2TLbbYtpmCFE34ydHViwmtvLbfia-zwe30zNLioKInbUXNf6ysAoy8Q07wo-Sg-fmB0uXFNQli-fo4rFXVA6CWu91ORMnhFSUch0ewpo-lJx7KojZaoNFxCnN_9WENtP2L4zD3TMSEyRk5W73gsrQVFYWdpwVHxJn38NaFcUHgOAZfQCVwgTsA0zs84Z3ouPVUZxavT18ncFhor7oi4_r2w")',
            }}
          ></div>{" "}
        </div>{" "}
      </div>{" "}
      <div className="flex flex-col lg:flex-row gap-10">
        {" "}
        <div className="w-full lg:w-2/3">
          {" "}
          <div className="pb-3 sticky top-[73px] bg-background-light z-40">
            {" "}
            <div className="flex border-b border-[#dbe2e6] gap-8">
              {" "}
              <button className="flex flex-col items-center justify-center border-b-[3px] border-b-primary text-primary pb-[13px] pt-4">
                {" "}
                <p className="text-sm font-bold leading-normal tracking-[0.015em]">
                  Lịch trình
                </p>{" "}
              </button>{" "}
            </div>{" "}
          </div>{" "}
          <div className="mt-8 space-y-12">
            {" "}
            <p className="text-[#344046]">
              {" "}
              Chi tiết lịch trình đang được cập nhật...{" "}
            </p>{" "}
          </div>{" "}
        </div>{" "}
        <div className="w-full lg:w-1/3">
          {" "}
          <div className="sticky top-28">
            {" "}
            <div className="bg-white border border-gray-200 rounded-xl p-6 shadow-lg">
              {" "}
              <p className="text-sm text-[#617d89]">Giá chỉ từ</p>{" "}
              <p className="text-3xl font-bold text-primary mb-4">
                69.990.000 VNĐ
                <span className="text-lg font-normal text-[#617d89]">
                  /khách
                </span>
              </p>{" "}
              <div className="space-y-4">
                {" "}
                <div>
                  {" "}
                  <label
                    className="block text-sm font-medium text-[#111618] mb-1"
                    htmlFor="departure-date"
                  >
                    Ngày khởi hành
                  </label>{" "}
                  <input
                    className="w-full rounded-lg border-gray-300 focus:border-primary focus:ring-primary h-10 px-3 border"
                    id="departure-date"
                    type="date"
                  />{" "}
                </div>{" "}
                <div className="grid grid-cols-2 gap-4">
                  {" "}
                  <div>
                    {" "}
                    <label
                      className="block text-sm font-medium text-[#111618] mb-1"
                      htmlFor="adults"
                    >
                      Người lớn
                    </label>{" "}
                    <input
                      className="w-full rounded-lg border-gray-300 focus:border-primary focus:ring-primary h-10 px-3 border"
                      id="adults"
                      type="number"
                      defaultValue="2"
                    />{" "}
                  </div>{" "}
                  <div>
                    {" "}
                    <label
                      className="block text-sm font-medium text-[#111618] mb-1"
                      htmlFor="children"
                    >
                      Trẻ em
                    </label>{" "}
                    <input
                      className="w-full rounded-lg border-gray-300 focus:border-primary focus:ring-primary h-10 px-3 border"
                      id="children"
                      type="number"
                      defaultValue="0"
                    />{" "}
                  </div>{" "}
                </div>{" "}
              </div>{" "}
              <Link
                to={`/book/${id}`}
                className="mt-6 w-full flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-12 px-4 bg-primary text-white text-base font-bold leading-normal tracking-[0.015em] hover:bg-opacity-90"
              >
                {" "}
                <span className="truncate">Đặt Tour Ngay</span>{" "}
              </Link>{" "}
            </div>{" "}
          </div>{" "}
        </div>{" "}
      </div>{" "}
    </div>
  );
}
