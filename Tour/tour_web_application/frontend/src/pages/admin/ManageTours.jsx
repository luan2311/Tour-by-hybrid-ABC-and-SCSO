import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

export default function ManageTours() {
  const [showModal, setShowModal] = useState(false);
  const navigate = useNavigate();

  return (
    <div className="flex-1 max-w-[1600px] mx-auto w-full">
      {/* Header Section */}
      <div className="flex justify-between items-end mb-10">
        <div>
          <nav className="flex text-[10px] font-bold tracking-widest uppercase text-slate-400 mb-2 gap-2">
            <span>Dashboard</span>
            <span>/</span>
            <span className="text-primary">Tours</span>
          </nav>
          <h2 className="text-4xl font-extrabold text-on-surface tracking-tight font-headline">
            Quản lý Tour
          </h2>
        </div>
        <div className="flex gap-3">
          <div className="relative group">
            <button className="flex items-center gap-2 bg-surface-container-lowest px-4 py-2.5 rounded-xl text-sm font-medium text-on-surface shadow-sm border border-outline-variant/10 hover:bg-surface-container-low transition-all">
              <span className="material-symbols-outlined text-lg">
                location_on
              </span>
              Location
              <span className="material-symbols-outlined text-sm">
                expand_more
              </span>
            </button>
          </div>
          <div className="relative group">
            <button className="flex items-center gap-2 bg-surface-container-lowest px-4 py-2.5 rounded-xl text-sm font-medium text-on-surface shadow-sm border border-outline-variant/10 hover:bg-surface-container-low transition-all">
              <span className="material-symbols-outlined text-lg">
                category
              </span>
              Tour Type
              <span className="material-symbols-outlined text-sm">
                expand_more
              </span>
            </button>
          </div>
          <button className="bg-on-surface text-white px-5 py-2.5 rounded-xl flex items-center gap-2 text-sm font-bold hover:bg-primary transition-all">
            <span className="material-symbols-outlined text-lg">
              filter_list
            </span>
            Advanced Filters
          </button>
          <button
            onClick={() => setShowModal(true)}
            className="bg-primary text-white px-5 py-2.5 rounded-xl flex items-center gap-2 text-sm font-bold hover:bg-primary-container transition-all ml-4"
          >
            <span className="material-symbols-outlined text-lg">add</span>
            New Tour
          </button>
        </div>
      </div>

      {/* Bento-style Tour Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {/* Card 1 */}
        <div className="bg-surface-container-lowest rounded-xl overflow-hidden group hover:shadow-xl hover:shadow-primary/5 transition-all duration-300">
          <div className="h-48 relative overflow-hidden">
            <img
              alt="Da Lat"
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
              src="https://lh3.googleusercontent.com/aida-public/AB6AXuAGgtMVxGe9Ot6Aj8_Oi8D2KsZiYfpO2URaefA8VWiiL52kJMxpv4NFi515zbl1-tlWSSyv5U-Jj0tk2jnOO80u5QlHMCur9v_pIpvYLT-ieqnPAvbjf7b7ihlkMy2n-vO-ncpSnNfFDpcjfWghtrpGYrDQ4QInbJOWZJvLfNoT9CYAMmwVfMMvqkK_O6qaFRmP7uCUXxBKLJV8Kn9DxLsuVNS9DbHZzsT5L0FkWZ0KMCmkUIhlu2QeIfIDwxpRtL8FKhS8tds_U7xs"
            />
            <div className="absolute top-4 left-4">
              <span className="bg-secondary-container text-on-secondary-container text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                Active
              </span>
            </div>
          </div>
          <div className="p-5 flex flex-col h-[calc(100%-12rem)]">
            <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-1">
              Dalat • 3 Days 2 Nights
            </p>
            <h3 className="text-lg font-bold text-on-surface leading-tight mb-4 line-clamp-2">
              Nghỉ Dưỡng Đà Lạt 3N2Đ: Thành Phố Ngàn Hoa
            </h3>
            <div className="flex items-center justify-between mt-auto">
              <div>
                <p className="text-[10px] text-slate-500 uppercase">
                  Starting from
                </p>
                <p className="text-lg font-extrabold text-primary">
                  3.250.000 VNĐ
                </p>
              </div>
              <Link
                to="/admin/tour/1/edit"
                className="p-2 bg-surface-container-low text-primary rounded-lg hover:bg-primary hover:text-white transition-all flex items-center justify-center"
              >
                <span className="material-symbols-outlined">edit</span>
              </Link>
            </div>
          </div>
        </div>

        {/* Card 2 */}
        <div className="bg-surface-container-lowest rounded-xl overflow-hidden group hover:shadow-xl hover:shadow-primary/5 transition-all duration-300">
          <div className="h-48 relative overflow-hidden">
            <img
              alt="Ha Long Bay"
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
              src="https://lh3.googleusercontent.com/aida-public/AB6AXuAMrdD3cLRcGjuErYP9KR7MRimHXcMKBUu8WThbwm9tt4nnfxRJU52WyPx2hjlsFQgPuL9cetJmErWaIgdWJygV-QIaWwWDIcjDbH6-sGlF0gs96SflZxWVXEHOrURCJ1Qv1m7b7bvDNhJIFYpDIx_84kH0uCb5iuXghk0l-NWI1VFhEyrbnIaSnMMIfuN6ukqRkxzFmeIenYkvKWFx2CC1H14imwnpc_14wheGPKpsA-n3jM_eY-pdTvl-VcpnrLcVGMxI0ReFjKjj"
            />
            <div className="absolute top-4 left-4">
              <span className="bg-secondary-container text-on-secondary-container text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                Active
              </span>
            </div>
          </div>
          <div className="p-5 flex flex-col h-[calc(100%-12rem)]">
            <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-1">
              Ha Long • 2 Days 1 Night
            </p>
            <h3 className="text-lg font-bold text-on-surface leading-tight mb-4 line-clamp-2">
              Du Thuyền Hạ Long 5 Sao: Kỳ Quan Thiên Nhiên
            </h3>
            <div className="flex items-center justify-between mt-auto">
              <div>
                <p className="text-[10px] text-slate-500 uppercase">
                  Starting from
                </p>
                <p className="text-lg font-extrabold text-primary">
                  4.990.000 VNĐ
                </p>
              </div>
              <Link
                to="/admin/tour/2/edit"
                className="p-2 bg-surface-container-low text-primary rounded-lg hover:bg-primary hover:text-white transition-all flex items-center justify-center"
              >
                <span className="material-symbols-outlined">edit</span>
              </Link>
            </div>
          </div>
        </div>

        {/* Card 3 */}
        <div className="bg-surface-container-lowest rounded-xl overflow-hidden group hover:shadow-xl hover:shadow-primary/5 transition-all duration-300">
          <div className="h-48 relative overflow-hidden">
            <img
              alt="Phu Quoc"
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
              src="https://lh3.googleusercontent.com/aida-public/AB6AXuBh8cfGQHN38QyPJksQNBmwcuDdVwwrGlpxP1BrLW0Ie1C6nOt0Oirt2-e_jWncPE1azhsI4fMCYRxEHw2ZW2y2AcLR_sgp7N7MZ7cJ3rbKTwBvlCH9qC70doHJonw-7Ajo26BTIjd6_HNVv10Xdd3LyZ7ovcumzXgLPGKOTC6wQXacIoEWRZUre1x7PTPuhpbPpgUAVRvSnRiMztzHmZYpqPFuFRUs6OFAsR3QQRikiEPQ5JKGGmar6R3r4nly9G29T3X5uMSdEz1r"
            />
            <div className="absolute top-4 left-4">
              <span className="bg-surface-container text-on-surface-variant text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                Draft
              </span>
            </div>
          </div>
          <div className="p-5 flex flex-col h-[calc(100%-12rem)]">
            <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-1">
              Phu Quoc • 4 Days 3 Nights
            </p>
            <h3 className="text-lg font-bold text-on-surface leading-tight mb-4 line-clamp-2">
              Phú Quốc - Thiên Đường Đảo Ngọc: Tour Cao Cấp
            </h3>
            <div className="flex items-center justify-between mt-auto">
              <div>
                <p className="text-[10px] text-slate-500 uppercase">
                  Starting from
                </p>
                <p className="text-lg font-extrabold text-primary">
                  6.800.000 VNĐ
                </p>
              </div>
              <Link
                to="/admin/tour/3/edit"
                className="p-2 bg-surface-container-low text-primary rounded-lg hover:bg-primary hover:text-white transition-all flex items-center justify-center"
              >
                <span className="material-symbols-outlined">edit</span>
              </Link>
            </div>
          </div>
        </div>

        {/* Card 4 */}
        <div className="bg-surface-container-lowest rounded-xl overflow-hidden group hover:shadow-xl hover:shadow-primary/5 transition-all duration-300">
          <div className="h-48 relative overflow-hidden">
            <img
              alt="Hoi An"
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
              src="https://lh3.googleusercontent.com/aida-public/AB6AXuAKnQCrNXJsGlYmbDTrNt1uwnl3UBSJPKDwEfPBJFa6-BlAr9u2tP-lFTNvw7uLLWAOEELfN3DtcMMdynMnXKywCFgAAtJcpFlrjjSKaSrYnxgEqgkGFUEPM6uP8sIoYI646SCfj2Z_Y_OzoRdS8FrObuMEKue2hIlqpoIk0ntN7EHYqfbvlG5mtuPScvLGmg-UFyoTodcmERyrCiSMpQILZG5VmRN8iur2X22_c2qCvquuSVZo7gadq65EJrXuJaK35HQGUP4Rp2FU"
            />
            <div className="absolute top-4 left-4">
              <span className="bg-secondary-container text-on-secondary-container text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                Active
              </span>
            </div>
          </div>
          <div className="p-5 flex flex-col h-[calc(100%-12rem)]">
            <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-1">
              Hoi An • 3 Days 2 Nights
            </p>
            <h3 className="text-lg font-bold text-on-surface leading-tight mb-4 line-clamp-2">
              Khám Phá Phố Cổ Hội An & Cố Đô Huế
            </h3>
            <div className="flex items-center justify-between mt-auto">
              <div>
                <p className="text-[10px] text-slate-500 uppercase">
                  Starting from
                </p>
                <p className="text-lg font-extrabold text-primary">
                  2.850.000 VNĐ
                </p>
              </div>
              <Link
                to="/admin/tour/4/edit"
                className="p-2 bg-surface-container-low text-primary rounded-lg hover:bg-primary hover:text-white transition-all flex items-center justify-center"
              >
                <span className="material-symbols-outlined">edit</span>
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Pagination */}
      <div className="mt-12 flex items-center justify-between border-t border-slate-200 pt-8">
        <p className="text-sm text-slate-500">
          Showing <span className="font-bold text-on-surface">4</span> of{" "}
          <span className="font-bold text-on-surface">124</span> tours
        </p>
        <div className="flex items-center gap-2">
          <button className="w-10 h-10 flex items-center justify-center rounded-xl bg-surface-container-low text-on-surface-variant hover:bg-primary hover:text-white transition-all">
            <span className="material-symbols-outlined">chevron_left</span>
          </button>
          <button className="w-10 h-10 flex items-center justify-center rounded-xl bg-primary text-white font-bold">
            1
          </button>
          <button className="w-10 h-10 flex items-center justify-center rounded-xl bg-surface-container-low text-on-surface-variant hover:bg-surface-container-high transition-all">
            2
          </button>
          <button className="w-10 h-10 flex items-center justify-center rounded-xl bg-surface-container-low text-on-surface-variant hover:bg-surface-container-high transition-all">
            3
          </button>
          <span className="px-2 text-slate-400">...</span>
          <button className="w-10 h-10 flex items-center justify-center rounded-xl bg-surface-container-low text-on-surface-variant hover:bg-surface-container-high transition-all">
            16
          </button>
          <button className="w-10 h-10 flex items-center justify-center rounded-xl bg-surface-container-low text-on-surface-variant hover:bg-primary hover:text-white transition-all">
            <span className="material-symbols-outlined">chevron_right</span>
          </button>
        </div>
      </div>

      {showModal && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center p-6">
          <div
            className="absolute inset-0 bg-on-surface/40 backdrop-blur-sm"
            onClick={() => setShowModal(false)}
          ></div>
          <div className="relative w-full max-w-2xl bg-surface-container-lowest rounded-[1.5rem] shadow-2xl overflow-hidden border border-white/20 glass-effect">
            <div className="p-8 border-b border-outline-variant/15 flex justify-between items-center">
              <div>
                <h2 className="text-2xl font-extrabold text-on-surface font-headline tracking-tight">
                  Create New Tour
                </h2>
                <p className="text-on-surface-variant text-sm mt-1">
                  Configure a new expedition or start from a curated template.
                </p>
              </div>
              <button
                onClick={() => setShowModal(false)}
                className="w-10 h-10 flex items-center justify-center rounded-full hover:bg-surface-container transition-colors"
              >
                <span
                  className="material-symbols-outlined text-outline"
                  data-icon="close"
                >
                  close
                </span>
              </button>
            </div>
            <div className="p-10 space-y-10">
              <div className="space-y-3">
                <label className="text-[0.6875rem] font-bold text-outline uppercase tracking-[0.1em] font-label px-1">
                  Quick Start Research
                </label>
                <div className="relative group">
                  <span
                    className="absolute left-4 top-1/2 -translate-y-1/2 material-symbols-outlined text-outline group-focus-within:text-primary transition-colors"
                    data-icon="search"
                  >
                    search
                  </span>
                  <input
                    className="w-full h-14 pl-12 pr-4 bg-surface-container-high border-none rounded-xl text-on-surface placeholder:text-outline/60 focus:ring-0 focus:bg-surface-container transition-all"
                    placeholder="Search templates or destinations..."
                    type="text"
                  />
                  <div className="absolute bottom-0 left-4 right-4 h-[2px] bg-primary scale-x-0 group-focus-within:scale-x-100 transition-transform duration-300"></div>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 rounded-xl border border-outline-variant/20 cursor-pointer transition-all flex items-center gap-4 hover:border-primary/40 hover:bg-primary-fixed/30">
                  <div className="w-12 h-12 rounded-lg bg-surface-container flex items-center justify-center">
                    <span
                      className="material-symbols-outlined text-primary"
                      data-icon="auto_awesome"
                    >
                      auto_awesome
                    </span>
                  </div>
                  <div>
                    <div className="font-bold text-sm">Draft with AI</div>
                    <div className="text-[10px] text-outline uppercase tracking-widest">
                      Instant Itinerary
                    </div>
                  </div>
                </div>
                <div className="p-4 rounded-xl border border-outline-variant/20 hover:border-primary/40 hover:bg-primary-fixed/30 cursor-pointer transition-all flex items-center gap-4">
                  <div className="w-12 h-12 rounded-lg bg-surface-container flex items-center justify-center">
                    <span
                      className="material-symbols-outlined text-primary"
                      data-icon="content_copy"
                    >
                      content_copy
                    </span>
                  </div>
                  <div>
                    <div className="font-bold text-sm">Clone Previous</div>
                    <div className="text-[10px] text-outline uppercase tracking-widest">
                      HL-2930 Baseline
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div className="p-8 bg-surface-container-low flex justify-end items-center gap-6">
              <button
                onClick={() => setShowModal(false)}
                className="text-on-surface font-bold text-sm hover:text-primary transition-colors"
              >
                Huỷ bỏ
              </button>
              <button
                onClick={() => navigate("/admin/tour/new")}
                className="bg-primary hover:bg-primary-container text-white px-8 py-4 rounded-full font-bold text-sm shadow-lg shadow-primary/20 flex items-center gap-3 transition-all active:scale-95"
              >
                <span>Tạo tour ngay</span>
                <span className="material-symbols-outlined text-lg">
                  arrow_forward
                </span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
