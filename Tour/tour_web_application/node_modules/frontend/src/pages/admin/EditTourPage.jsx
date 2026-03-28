import { useParams, useNavigate } from "react-router-dom";

export default function EditTourPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  return (
    <div className="max-w-[1600px] mx-auto w-full">
      {/* Page Header */}
      <div className="px-12 pt-12 pb-6 flex justify-between items-end">
        <div>
          <nav className="flex items-center gap-2 text-outline mb-2 uppercase tracking-widest font-label text-[10px]">
            <span>Tour Manager</span>
            <span className="material-symbols-outlined text-[12px]">
              chevron_right
            </span>
            <span className="text-primary font-bold">Edit Tour</span>
          </nav>
          <h2 className="text-4xl font-extrabold text-on-surface font-headline tracking-tight">
            Edit Tour {id ? `#${id}` : ""}
          </h2>
        </div>
        <div className="flex gap-4">
          <button
            onClick={() => navigate(-1)}
            className="px-8 py-3 rounded-xl font-bold text-on-surface hover:bg-surface-container transition-colors"
          >
            Cancel
          </button>
          <button className="px-10 py-3 rounded-xl bg-primary text-white font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-opacity">
            Save Changes
          </button>
        </div>
      </div>

      {/* Form Canvas */}
      <div className="px-12 pb-24 grid grid-cols-12 gap-8 items-start">
        {/* Left Column: Basic Info & Timeline */}
        <div className="col-span-12 lg:col-span-8 space-y-12">
          {/* Basic Info Section */}
          <section className="bg-surface-container-lowest p-8 rounded-xl shadow-sm">
            <h3 className="text-xl font-bold font-headline mb-8 flex items-center gap-3">
              <span
                className="material-symbols-outlined text-primary"
                style={{ fontVariationSettings: "'FILL' 1" }}
              >
                info
              </span>
              Basic Information
            </h3>
            <div className="grid grid-cols-2 gap-8">
              <div className="col-span-2">
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2 font-label">
                  Tour Title
                </label>
                <input
                  className="w-full bg-surface-container-low border-none rounded-xl px-4 py-4 focus:ring-2 focus:ring-primary/20 focus:bg-white border-b-2 border-transparent focus:border-primary transition-all font-medium"
                  type="text"
                  defaultValue="Nghỉ Dưỡng Đà Lạt 3N2D"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2 font-label">
                  Base Price (VNĐ)
                </label>
                <input
                  className="w-full bg-surface-container-low border-none rounded-xl px-4 py-4 focus:ring-2 focus:ring-primary/20 focus:bg-white border-b-2 border-transparent focus:border-primary transition-all font-medium"
                  type="text"
                  defaultValue="3.250.000 VNĐ"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2 font-label">
                  Status
                </label>
                <select
                  defaultValue="Active"
                  className="w-full bg-surface-container-low border-none rounded-xl px-4 py-4 focus:ring-2 focus:ring-primary/20 focus:bg-white transition-all font-medium appearance-none"
                >
                  <option value="Active">Active</option>
                  <option value="Draft">Draft</option>
                  <option value="Archived">Archived</option>
                </select>
              </div>
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2 font-label">
                  Duration (Days)
                </label>
                <div className="flex items-center bg-surface-container-low rounded-xl px-4 py-4">
                  <input
                    className="w-full bg-transparent border-none p-0 focus:ring-0 font-medium"
                    type="number"
                    defaultValue="3"
                  />
                  <span className="text-slate-400 text-sm">Days</span>
                </div>
              </div>
              <div>
                <label className="block text-[11px] font-bold text-outline uppercase tracking-wider mb-2 font-label">
                  Duration (Nights)
                </label>
                <div className="flex items-center bg-surface-container-low rounded-xl px-4 py-4">
                  <input
                    className="w-full bg-transparent border-none p-0 focus:ring-0 font-medium"
                    type="number"
                    defaultValue="2"
                  />
                  <span className="text-slate-400 text-sm">Nights</span>
                </div>
              </div>
            </div>
          </section>

          {/* Timeline Editor */}
          <section className="space-y-6">
            <div className="flex justify-between items-center">
              <h3 className="text-xl font-bold font-headline flex items-center gap-3">
                <span
                  className="material-symbols-outlined text-primary"
                  style={{ fontVariationSettings: "'FILL' 1" }}
                >
                  route
                </span>
                Timeline Editor
              </h3>
              <div className="flex gap-4">
                <button className="flex items-center gap-2 text-sm font-bold text-primary hover:bg-surface-container px-4 py-2 rounded-lg transition-colors border border-primary/20">
                  <span className="material-symbols-outlined text-[18px]">
                    edit
                  </span>
                  Edit Mode
                </button>
                <button className="flex items-center gap-2 text-sm font-bold text-white bg-primary hover:opacity-90 px-4 py-2 rounded-lg transition-colors">
                  <span className="material-symbols-outlined text-[18px]">
                    add_circle
                  </span>
                  Add Day
                </button>
              </div>
            </div>
            <div className="bg-surface-container-lowest p-8 rounded-xl shadow-sm">
              {/* Day 1 */}
              <div className="flex gap-6 mb-8">
                <div className="relative flex flex-col items-center">
                  <div className="relative z-10 flex size-10 flex-shrink-0 items-center justify-center rounded-full bg-primary font-bold text-white">
                    1
                  </div>
                  <div className="h-full w-0.5 bg-slate-200 mt-2"></div>
                </div>
                <div className="flex-grow pb-4">
                  <h3 className="mb-2 text-xl font-bold font-headline text-on-surface">
                    Ngày 1: Arrival &amp; Valley Exploration
                  </h3>
                  <p className="mb-6 text-slate-500 text-sm">
                    Welcome to the city of thousands of flowers. Our guide will
                    meet you and start the journey.
                  </p>
                  <div className="space-y-8">
                    <div className="relative flex gap-6">
                      <div className="absolute -left-[39px] top-1 z-10 flex h-full items-center">
                        <div className="size-3 rounded-full border-2 border-primary bg-white"></div>
                      </div>
                      <div className="flex-grow">
                        <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
                          <p className="font-bold text-primary font-manrope">
                            09:00 AM
                          </p>
                          <h4 className="font-bold text-on-surface">
                            Lien Khuong Airport (DLI)
                          </h4>
                        </div>
                        <p className="mt-2 text-sm text-slate-600 leading-relaxed">
                          Our professional guide will pick you up at the arrival
                          hall with a personalized welcome board. Private
                          transfer to city center.
                        </p>
                      </div>
                    </div>
                    <div className="relative flex gap-6">
                      <div className="absolute -left-[39px] top-1 z-10 flex h-full items-center">
                        <div className="size-3 rounded-full border-2 border-primary bg-white"></div>
                      </div>
                      <div className="flex-grow">
                        <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
                          <p className="font-bold text-primary font-manrope">
                            12:30 PM
                          </p>
                          <h4 className="font-bold text-on-surface">
                            Lunch at Local Restaurant
                          </h4>
                        </div>
                        <p className="mt-2 text-sm text-slate-600 leading-relaxed">
                          Enjoy traditional Dalat specialties at a highly-rated
                          local eatery. Vegetarian options available upon
                          request.
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Day 2 */}
              <div className="flex gap-6">
                <div className="relative flex flex-col items-center">
                  <div className="relative z-10 flex size-10 flex-shrink-0 items-center justify-center rounded-full bg-primary font-bold text-white">
                    2
                  </div>
                  <div className="h-full w-0.5 bg-slate-200 mt-2"></div>
                </div>
                <div className="flex-grow pb-8">
                  <h3 className="mb-2 text-xl font-bold font-headline text-on-surface">
                    Ngày 2: Cultural Heritage &amp; Coffee
                  </h3>
                  <p className="mb-6 text-slate-500 text-sm">
                    Deep dive into the architectural and agricultural heritage
                    of the highlands.
                  </p>
                  <div className="space-y-8">
                    <div className="relative flex gap-6">
                      <div className="absolute -left-[39px] top-1 z-10 flex h-full items-center">
                        <div className="size-3 rounded-full border-2 border-primary bg-white"></div>
                      </div>
                      <div className="flex-grow">
                        <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
                          <p className="font-bold text-primary font-manrope">
                            08:30 AM
                          </p>
                          <h4 className="font-bold text-on-surface">
                            Bao Dai Summer Palace
                          </h4>
                        </div>
                        <p className="mt-2 text-sm text-slate-600 leading-relaxed">
                          Visit the historic summer residence of the last
                          Emperor of Vietnam, showcasing Art Deco architecture.
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>

        {/* Right Column: Images */}
        <div className="col-span-12 lg:col-span-4 space-y-8 lg:sticky lg:top-24">
          {/* Gallery Manager */}
          <section className="bg-surface-container-lowest p-8 rounded-xl shadow-sm">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold font-headline">Gallery</h3>
              <span className="text-xs font-bold text-primary bg-primary/10 px-2 py-1 rounded">
                6/10
              </span>
            </div>
            <div className="grid grid-cols-2 gap-3 mb-6">
              <div className="relative group aspect-square rounded-xl overflow-hidden shadow-sm">
                <img
                  alt="Dalat Landscape"
                  className="w-full h-full object-cover"
                  src="https://lh3.googleusercontent.com/aida-public/AB6AXuCxeczDc5w15hjNKu4RsYxrNTLrV-55w0wkzlKACjmGNoghlMoNBcVuqtbB20h1w1lWU5EZMP4TQBuoCs71jomB0YD3WRZETyNnhTVomoSL1v4K5iQn6oNIocpfKJDpet2gNeyvpHNG_AWRvDSTm4hkYzhqMAfTwLw2Ss93-HeBTkaYZHiaU9hbjKeTTZGMqyZhITSsdL62QQ1GrOHqQv0LgU0zgjaqFeyoCxKc5vH5CqX-s3oTIT76zrkKF7LeHbAPV63yHfqmudV-"
                />
                <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 flex items-center justify-center gap-2 transition-opacity">
                  <button className="p-2 bg-white rounded-lg hover:bg-slate-100 hover:scale-105 transition-all">
                    <span className="material-symbols-outlined text-on-surface text-sm">
                      visibility
                    </span>
                  </button>
                  <button className="p-2 bg-white rounded-lg text-error hover:bg-red-50 hover:scale-105 transition-all">
                    <span className="material-symbols-outlined text-sm">
                      delete
                    </span>
                  </button>
                </div>
              </div>
              <div className="relative group aspect-square rounded-xl overflow-hidden shadow-sm">
                <img
                  alt="Dalat Flowers"
                  className="w-full h-full object-cover"
                  src="https://lh3.googleusercontent.com/aida-public/AB6AXuBwtSkV2cVnHVtmQB9uz1vt4LOCLWCLx7gxKUSidKv982n8mLthD8sTddJh1TL_dERAZ2XX6QmjEj8eOxt2r8yXLh5vfx7KmAF-gTDHBJX2Kmq29c3TwsJuXihZ69lYlbNncid1oLLy3xz5uMYuln_M-O3RIbTT3vgmwblCw2koQhYZWAUUr2ZbvcGnX0Y35L5isBXNtwSD2UxiGi5TtVjfSH9QnrpDC2BelvOljm3-xzlD2uBzT--OtZzEe1tr5RrPgSqPMCenwYOC"
                />
                <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 flex items-center justify-center gap-2 transition-opacity">
                  <button className="p-2 bg-white rounded-lg hover:bg-slate-100 hover:scale-105 transition-all">
                    <span className="material-symbols-outlined text-on-surface text-sm">
                      visibility
                    </span>
                  </button>
                  <button className="p-2 bg-white rounded-lg text-error hover:bg-red-50 hover:scale-105 transition-all">
                    <span className="material-symbols-outlined text-sm">
                      delete
                    </span>
                  </button>
                </div>
              </div>
              <div className="relative group aspect-square rounded-xl overflow-hidden shadow-sm">
                <img
                  alt="Dalat Architecture"
                  className="w-full h-full object-cover"
                  src="https://lh3.googleusercontent.com/aida-public/AB6AXuDyHeOVvIXg9w-a1-VXDGFG3PBxAbAV7xxoKdpBHRkoQbhh5w893gpJ2WBYFPuPdAK-X5_EnS2R3xso225XSfH3gSU9mrJBoCUbOQyOlZHe6dbX6pG8-qZKog3EI69jbiekyW5VmKYOi8vYB4WxvNwPSIx5Dg8GJtxuYb5G7UiyMVwwrcl0Rv5CX9kNpYT4CuWy2p7OpSK2EvwAJcyNkDoMg_w2_4UWPjPzoMqozILp4d8TkEIHAhbRZYNKLFaAlP76T-QIg_ONvUkC"
                />
                <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 flex items-center justify-center gap-2 transition-opacity">
                  <button className="p-2 bg-white rounded-lg hover:bg-slate-100 hover:scale-105 transition-all">
                    <span className="material-symbols-outlined text-on-surface text-sm">
                      visibility
                    </span>
                  </button>
                  <button className="p-2 bg-white rounded-lg text-error hover:bg-red-50 hover:scale-105 transition-all">
                    <span className="material-symbols-outlined text-sm">
                      delete
                    </span>
                  </button>
                </div>
              </div>
              <button className="aspect-square rounded-xl border-2 border-dashed border-outline-variant flex flex-col items-center justify-center gap-2 hover:bg-surface-container transition-colors">
                <span className="material-symbols-outlined text-primary">
                  add_a_photo
                </span>
                <span className="text-[10px] font-bold uppercase tracking-wider">
                  Upload
                </span>
              </button>
            </div>
            <div className="bg-surface-container-low p-4 rounded-xl border border-outline-variant/10">
              <p className="text-[11px] text-outline font-medium mb-3">
                IMAGE REQUIREMENTS
              </p>
              <ul className="text-[11px] space-y-2 text-on-surface-variant">
                <li className="flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-primary"></span>
                  Ratio: 4:3 or 16:9
                </li>
                <li className="flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-primary"></span>
                  Min Resolution: 1200 x 900px
                </li>
                <li className="flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-primary"></span>
                  Format: JPG, WEBP (Max 2MB)
                </li>
              </ul>
            </div>
          </section>

          {/* Helpful info banner */}
          <div className="p-6 bg-primary/5 border border-primary/10 rounded-xl">
            <p className="text-xs font-bold text-primary uppercase tracking-widest mb-2">
              Draft Mode
            </p>
            <p className="text-xs text-slate-500 leading-relaxed">
              Changes saved here will reflect in the customer mobile app and web
              portal instantly upon publishing.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
