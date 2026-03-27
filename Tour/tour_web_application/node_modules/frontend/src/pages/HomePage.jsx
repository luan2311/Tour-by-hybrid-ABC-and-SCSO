import TourCard from "../components/common/TourCard";
export default function HomePage() {
  const tours = [
    {
      id: 1,
      title: "Nghỉ Dưỡng Đà Lạt 3N2Đ",
      subtitle: "3N2Đ",
      price: "2,500,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuDSKDoraT5NYnXeVC7ht74WOmwTjrOvTMVlnFeWrEhU3x2NLgRgSr7q-b7XIuhn9CkxGDhX9T8m87bpbBpJYINWnLc6xyTxrV5-IwS-4Df3dJnQYtf6PgsdLqqTOUG7TpTM8N3qI5fM049kmbZw9TJ8Mvj08359NtdWUDv2-urWcLXoh1HrFLtVUZX9TjMk69TgD7UcmxO-09KnWK-5xIFYs1c8Wh5tX1Y_wrzQ_ESS-AFJIseK7TpO5bMp2gzq3_Cs06toc7tOW6yd",
      altText: "A tranquil lake surrounded by pine forests in Da Lat",
    },
    {
      id: 2,
      title: "Khám Phá Miền Tây Sông Nước 2N1Đ",
      subtitle: "2N1Đ",
      price: "1,800,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuDzf7iDXok0ZRFlKiyCmLht5VMPzEYpnRzQBZahfW4ts6xcn58mwsd2afemwzW1vOZJMmDBPYvMRvb1yC0snZjfmk-53Rv4Ys0FVQeCEJdNzUcIs9mCEb6LfOQAgdS117ca5lOYXrrV4OCwpi1Hsrh7YlJVf3WMwuGYX3dEZXm4dcY0xB4RoX1C3_newloF87Ztb-2gGUaWHAoZG-Qla919Xm7DhTKy4GlPhmVKfpvRX9uRSq9YqpMzCQODzLNEIOZjL__GQz0wwpNE",
      altText:
        "A boat navigating through the lush green canals of the Mekong Delta",
    },
    {
      id: 3,
      title: "Tour trong ngày Củ Chi",
      subtitle: "Trong ngày",
      price: "800,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuBWL773VRCHXESAShDjBCXt9JMDhgLV_Ik7a2308t4LemOYiuBnOrGkVWV_6VD8_jYQytcA4WIK-5rquBPYcpEA9_wzzrj8RsXGXCfk_kxAT3Yj8boGFtioFJxXuAGvrCnW7PhE1kBSPJfb0Nv60OH7JDD6LJpyaR2ER0UKxjzkEHU6RLeIn2Sa6vfvxfQ-gs8KfBNTgi0aRqcaJqnyzrWtXoqZluqHmfLGO0pW6RPOtU5u4YS6EyOuTwnURUgbmyqHF9TnB7C0k6j4",
      altText: "The historical Cu Chi Tunnels entrance",
    },
    {
      id: 4,
      title: "Tour 3N2Đ Phan Thiết Mũi Né",
      subtitle: "3N2Đ",
      price: "2,700,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuB2K4pR2HJCx2tSSs_3_3lFmDGEis8T_auU6sJraImmbRvsV0fwu6KJj48lerCqzHmG1hyXZaZJ6kE3LCRRd1oCy7Ea_cIDbJhBWaHJpPr08Pk-WHSwnaUuaAVhlxtdvt-eG7FtAov9qhyNgMs_xsiPVJExaaQLmX0nQI50t4pQlOpD98ACaWe_Kttx7g2nvQKfl5kaDq4GxKrv-j1V0RSRPV4Ydy5Gw173urR9TCmM7H8Pdl33Hu1qSUZs-udB3gHBDfk-i4twZDol",
      altText: "The red sand dunes of Mui Ne",
    },
    {
      id: 5,
      title: "Khám phá Cần Thơ 2N1Đ",
      subtitle: "2N1Đ",
      price: "1,900,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuD-3-SmU2S3bcK5mfGufs_XOwB4bmhP4DVylrTvP3VOY3byDP6kdeAePuYzCqKOzVtrHXYVbwbnTM5SE4KehesKKqhfzVgPWKLDqX0E7b30WrJZnuKBNMmu3DuMe0pD0Omvh8somd_xP5EW30vqwuiMKXmL73Xjd8h6eAY09Kl20Q94bSGoPX6QHUYBWI29S7JRr3wRvTPoDKymITEBASWp-chWhZ7Wfvw9O-MoGttwBSSteifTnTrAxZRVkxwCz_LB9anrHzEpqVGe",
      altText: "Cai Rang floating market in Can Tho",
    },
    {
      id: 6,
      title: "City Tour Sài Gòn Năng Động",
      subtitle: "Trong ngày",
      price: "950,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuDhAJoSk4rgYJuy3oIJCR_jvdUXPs0cm8Ez2nvNI8U3pB968t5fX7CECyjlE8tFhWVUoVkMzpS-LkeJ6rA0USDc28ckNfiznB2vo0uN60dmXE52iyUcX7x6Dkh-Nqh7kzevOF-MoK5MOydXLaM5jqIWj6JkBRLExSoudYnpRSKIdJVGqeZiCHOp1N_86VPp8D02sjP2m4yzkK-9e1ycaN0exwEwgpPjJNiOFjNbqfloYDlL-gPMyESEEo1tf0B3TU8U2Q4DjHvYROAe",
      altText: "Modern high-rise buildings in Ho Chi Minh City skyline",
    },
    {
      id: 7,
      title: "Check-in Đà Lạt trong ngày",
      subtitle: "Trong ngày",
      price: "950,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuB4NoKFB38KTqVMK-6arOV29QEuD_h0uQAKHmQsd0y9r1VAwTLPoSJ-tuylGiebQcj0vGdSi01Q_DEyYwtfclxjfo1pFUIXn0JIvVuuj4dNXSs1L_0tpOzUeZCn8FPD3tgPADrTRvB5NEI_IRV4ok1leKHPVDCRRjcOIUHMddL-pxP3OMQY4v-29KcLx_fzTevkxXoDJ3wa_8NE8QXuA8gZAFP8aiDd1c9hYOQWGd081V-aKliE2Lp6PA-M_xhPgttp3GmaS7Gyoe26",
      altText: "A beautiful pagoda in Da Lat amidst green hills",
    },
    {
      id: 8,
      title: "Hoàng hôn trên Sông Cần Thơ",
      subtitle: "Trong ngày",
      price: "750,000đ",
      imageUrl:
        "https://lh3.googleusercontent.com/aida-public/AB6AXuBiv4ssSQOhHaxXNufpvWekScHywRTLUa_eq2Z-K5VhbOb6-A84hpXu4lRE1vmlxYaPfYf29JC3Kxe3JgO1rGJt7XsHlZg5CMXOQ_0XMiVqxCtpknjfaj2ifElOw4Ls3dIlcAhsztvT17BBrMbsw8lSSYBcVce7vCExOLim49qGAcTpdNEfUoM9RwDpBHLureq2dnoM4rLxnxDcAJTZBEPUE18fMcZoKk6f-wHN-yxVVdM6jLJgBGwIdtOyeLUpEyJWIwLF5akER82u",
      altText: "A serene view of the Mekong River at sunset",
    },
  ];
  return (
    <>
      {" "}
      <div className="@container">
        {" "}
        <div className="@[480px]:p-0">
          {" "}
          <div
            className="relative flex min-h-[480px] flex-col gap-6 bg-cover bg-center bg-no-repeat @[480px]:gap-8 @[480px]:rounded-xl items-center justify-center p-4 overflow-hidden"
            style={{
              backgroundImage:
                'linear-gradient(rgba(0, 0, 0, 0.1) 0%, rgba(0, 0, 0, 0.4) 100%), url("https://lh3.googleusercontent.com/aida-public/AB6AXuDTSqBR0t7JuPVW20Bh7soGw2i_JA0lD-wu8imifMJY47GX-_WH9TAUe9nLFKdjmTWXi6ke2h-ITfY0SSyAhZarosqzpEFUh6hsd4HdO2p4KqjBmDPTHTxeQgZ2SANjUFjTlDlZr3WwsUk3udEiYU6dB-Jd6YFatPaAQQD-vOha8Ct9nPq4ATbwPoz6tkz1OHBr1I6pkBSeHBgzswOICFttcBgx5hjEqpUcG6sWnVD7XlI9P_DneUgZFJfoAsCi2PAWtp6iaAuBgh1S")',
            }}
          >
            {" "}
            <div className="flex flex-col gap-2 text-center text-white z-10">
              {" "}
              <h1 className="text-4xl font-black leading-tight tracking-tighter @[480px]:text-6xl">
                Khám Phá Việt Nam
              </h1>{" "}
              <h2 className="text-base font-normal leading-normal @[480px]:text-lg">
                Hành Trình Của Bạn Bắt Đầu Từ Đây
              </h2>{" "}
            </div>{" "}
            <label className="flex flex-col min-w-40 h-14 w-full max-w-[560px] @[480px]:h-16 z-10">
              {" "}
              <div className="flex w-full flex-1 items-stretch rounded-xl h-full shadow-lg">
                {" "}
                <div className="text-slate-500 flex bg-white items-center justify-center pl-4 rounded-l-xl border-r-0">
                  {" "}
                  <span className="material-symbols-outlined">search</span>{" "}
                </div>{" "}
                <input
                  className="form-input flex w-full min-w-0 flex-1 resize-none overflow-hidden rounded-none text-slate-900 focus:outline-0 focus:ring-0 border-none bg-white h-full placeholder:text-slate-500 px-2 text-base font-normal leading-normal"
                  placeholder="Tìm kiếm điểm đến, tour du lịch..."
                />{" "}
                <div className="flex items-center justify-center rounded-r-xl border-l-0 bg-white pr-2">
                  {" "}
                  <button className="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-5 @[480px]:h-12 bg-primary text-white text-base font-bold leading-normal tracking-wide hover:bg-opacity-90 transition-colors">
                    {" "}
                    <span className="truncate">Tìm kiếm</span>{" "}
                  </button>{" "}
                </div>{" "}
              </div>{" "}
            </label>{" "}
          </div>{" "}
        </div>{" "}
      </div>{" "}
      <section className="mt-12">
        {" "}
        <div className="px-4">
          {" "}
          <h2 className="text-[22px] font-bold leading-tight tracking-tight">
            Khám Phá Các Tour Du Lịch
          </h2>{" "}
          <p className="text-slate-500 mt-1">
            Lọc kết quả để tìm hành trình hoàn hảo cho bạn.
          </p>{" "}
        </div>{" "}
        <div className="mt-6 flex flex-wrap gap-x-8 gap-y-6 px-4">
          {" "}
          <div>
            {" "}
            <h3 className="font-bold mb-3 text-slate-500 text-sm uppercase tracking-wider">
              Địa Điểm
            </h3>{" "}
            <div className="flex gap-2 flex-wrap">
              {" "}
              <button className="flex h-9 items-center justify-center rounded-full px-4 bg-primary text-white text-sm font-medium">
                Tất cả
              </button>{" "}
              <button className="flex h-9 items-center justify-center rounded-full px-4 bg-white border border-slate-200 hover:bg-slate-50 transition-colors text-sm font-medium">
                Thành phố Hồ Chí Minh
              </button>{" "}
              <button className="flex h-9 items-center justify-center rounded-full px-4 bg-white border border-slate-200 hover:bg-slate-50 transition-colors text-sm font-medium">
                Cần Thơ
              </button>{" "}
              <button className="flex h-9 items-center justify-center rounded-full px-4 bg-white border border-slate-200 hover:bg-slate-50 transition-colors text-sm font-medium">
                Đà Lạt
              </button>{" "}
            </div>{" "}
          </div>{" "}
          <div>
            {" "}
            <h3 className="font-bold mb-3 text-slate-500 text-sm uppercase tracking-wider">
              Loại Tour
            </h3>{" "}
            <div className="flex gap-2 flex-wrap">
              {" "}
              <button className="flex h-9 items-center justify-center rounded-full px-4 bg-white border border-slate-200 hover:bg-slate-50 transition-colors text-sm font-medium">
                3 ngày 2 đêm
              </button>{" "}
              <button className="flex h-9 items-center justify-center rounded-full px-4 bg-white border border-slate-200 hover:bg-slate-50 transition-colors text-sm font-medium">
                2 ngày 1 đêm
              </button>{" "}
              <button className="flex h-9 items-center justify-center rounded-full px-4 bg-white border border-slate-200 hover:bg-slate-50 transition-colors text-sm font-medium">
                Trong ngày
              </button>{" "}
            </div>{" "}
          </div>{" "}
        </div>{" "}
      </section>{" "}
      <section className="mt-8">
        {" "}
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6 p-4">
          {" "}
          {tours.map((tour) => (
            <TourCard key={tour.id} {...tour} />
          ))}{" "}
        </div>{" "}
      </section>{" "}
      <nav className="flex items-center justify-center p-4 mt-8">
        {" "}
        <ul className="flex items-center -space-x-px h-10 text-base">
          {" "}
          <li>
            <button className="flex items-center justify-center px-4 h-10 ms-0 leading-tight text-slate-500 bg-white border border-slate-200 rounded-s-lg hover:bg-slate-50">
              <span className="material-symbols-outlined text-xl">
                chevron_left
              </span>
            </button>
          </li>{" "}
          <li>
            <button className="flex items-center justify-center px-4 h-10 leading-tight text-white bg-primary border border-primary hover:bg-primary/90">
              1
            </button>
          </li>{" "}
          <li>
            <button className="flex items-center justify-center px-4 h-10 leading-tight text-slate-500 bg-white border border-slate-200 hover:bg-slate-50">
              2
            </button>
          </li>{" "}
          <li>
            <button className="flex items-center justify-center px-4 h-10 leading-tight text-slate-500 bg-white border border-slate-200 hover:bg-slate-50">
              3
            </button>
          </li>{" "}
          <li>
            <button className="flex items-center justify-center px-4 h-10 leading-tight text-slate-500 bg-white border border-slate-200 rounded-e-lg hover:bg-slate-50">
              <span className="material-symbols-outlined text-xl">
                chevron_right
              </span>
            </button>
          </li>{" "}
        </ul>{" "}
      </nav>{" "}
    </>
  );
}
