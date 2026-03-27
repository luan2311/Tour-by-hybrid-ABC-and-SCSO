export default function AdminDashboard() {
  return (
    <div className="space-y-12 max-w-[1600px] mx-auto w-full">
      {/* Header Section */}
      <div className="flex justify-between items-end">
        <div>
          <h2 className="text-4xl font-black text-on-surface tracking-tight font-headline">
            Dashboard Overview
          </h2>
          <p className="text-on-surface-variant mt-2 font-medium">
            Real-time performance analytics for Du Lịch Việt operations.
          </p>
        </div>
        <div className="flex gap-3">
          <button className="flex items-center gap-2 px-4 py-2 bg-surface-container-lowest rounded-full text-sm font-bold text-primary shadow-sm border border-outline-variant/20">
            <span
              className="material-symbols-outlined text-lg"
              data-icon="calendar_today"
            >
              calendar_today
            </span>
            <span>Last 30 Days</span>
          </button>
          <button className="flex items-center gap-2 px-6 py-2 bg-primary text-white rounded-full text-sm font-bold shadow-lg shadow-primary/25">
            <span
              className="material-symbols-outlined text-lg"
              data-icon="download"
            >
              download
            </span>
            <span>Export Report</span>
          </button>
        </div>
      </div>

      {/* Hero Metrics Section */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Metric Card 1 */}
        <div className="bg-surface-container-lowest p-6 rounded-3xl border border-outline-variant/10 hover:shadow-[0_8px_30px_rgb(0,64,161,0.08)] transition-all">
          <div className="flex justify-between items-start mb-4">
            <div className="p-3 bg-primary-fixed rounded-xl text-primary">
              <span className="material-symbols-outlined" data-icon="payments">
                payments
              </span>
            </div>
            <span className="text-secondary font-bold text-sm bg-secondary-container/30 px-2 py-1 rounded-full">
              +15%
            </span>
          </div>
          <p className="text-[10px] text-outline font-bold uppercase tracking-widest mb-1">
            Total Revenue
          </p>
          <p className="text-2xl font-black font-headline text-on-surface leading-tight">
            1.25B VNĐ
          </p>
        </div>

        {/* Metric Card 2 */}
        <div className="bg-surface-container-lowest p-6 rounded-3xl border border-outline-variant/10 hover:shadow-[0_8px_30px_rgb(0,64,161,0.08)] transition-all">
          <div className="flex justify-between items-start mb-4">
            <div className="p-3 bg-secondary-container rounded-xl text-on-secondary-container">
              <span
                className="material-symbols-outlined"
                data-icon="confirmation_number"
              >
                confirmation_number
              </span>
            </div>
            <span className="text-secondary font-bold text-sm bg-secondary-container/30 px-2 py-1 rounded-full">
              +8%
            </span>
          </div>
          <p className="text-[10px] text-outline font-bold uppercase tracking-widest mb-1">
            Active Bookings
          </p>
          <p className="text-2xl font-black font-headline text-on-surface leading-tight">
            145
          </p>
        </div>

        {/* Metric Card 3 */}
        <div className="bg-surface-container-lowest p-6 rounded-3xl border border-outline-variant/10 hover:shadow-[0_8px_30px_rgb(0,64,161,0.08)] transition-all">
          <div className="flex justify-between items-start mb-4">
            <div className="p-3 bg-tertiary-fixed rounded-xl text-tertiary">
              <span className="material-symbols-outlined" data-icon="star">
                star
              </span>
            </div>
            <span className="text-tertiary font-bold text-sm bg-tertiary-fixed/30 px-2 py-1 rounded-full">
              Top!
            </span>
          </div>
          <p className="text-[10px] text-outline font-bold uppercase tracking-widest mb-1">
            Best Selling Tour
          </p>
          <p className="text-xl font-black font-headline text-on-surface leading-tight truncate">
            Khám phá Paris hoa lệ
          </p>
        </div>

        {/* Metric Card 4 */}
        <div className="bg-surface-container-lowest p-6 rounded-3xl border border-outline-variant/10 hover:shadow-[0_8px_30px_rgb(0,64,161,0.08)] transition-all">
          <div className="flex justify-between items-start mb-4">
            <div className="p-3 bg-primary-container/10 rounded-xl text-primary">
              <span
                className="material-symbols-outlined"
                data-icon="sentiment_satisfied"
              >
                sentiment_satisfied
              </span>
            </div>
            <div className="flex gap-0.5 text-tertiary">
              <span
                className="material-symbols-outlined text-xs"
                data-icon="star"
                style={{ fontVariationSettings: "'FILL' 1" }}
              >
                star
              </span>
              <span
                className="material-symbols-outlined text-xs"
                data-icon="star"
                style={{ fontVariationSettings: "'FILL' 1" }}
              >
                star
              </span>
              <span
                className="material-symbols-outlined text-xs"
                data-icon="star"
                style={{ fontVariationSettings: "'FILL' 1" }}
              >
                star
              </span>
              <span
                className="material-symbols-outlined text-xs"
                data-icon="star"
                style={{ fontVariationSettings: "'FILL' 1" }}
              >
                star
              </span>
            </div>
          </div>
          <p className="text-[10px] text-outline font-bold uppercase tracking-widest mb-1">
            Customer Satisfaction
          </p>
          <p className="text-2xl font-black font-headline text-on-surface leading-tight">
            4.8 / 5.0
          </p>
        </div>
      </div>

      {/* Main Analytics Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Revenue Chart */}
        <div className="lg:col-span-8 bg-surface-container-low p-8 rounded-xl relative overflow-hidden">
          <div className="flex justify-between items-start mb-12">
            <div>
              <h3 className="text-xl font-bold font-headline mb-1">
                Revenue Performance
              </h3>
              <p className="text-sm text-outline">
                Comparative analysis of Revenue vs. Bookings over 6 months
              </p>
            </div>
            <div className="flex gap-4">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-primary"></span>
                <span className="text-xs font-bold uppercase tracking-wider text-outline">
                  Revenue
                </span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-secondary"></span>
                <span className="text-xs font-bold uppercase tracking-wider text-outline">
                  Bookings
                </span>
              </div>
            </div>
          </div>
          {/* Simplified visual chart */}
          <div className="h-64 flex items-end justify-between gap-4 px-2 relative border-b border-outline-variant/20">
            <div className="flex-1 h-32 bg-primary/20 rounded-t-lg relative group">
              <div className="absolute inset-x-0 top-0 h-1 bg-primary"></div>
              <div className="absolute bottom-[-32px] left-1/2 -translate-x-1/2 text-[10px] font-bold text-outline">
                JAN
              </div>
            </div>
            <div className="flex-1 h-48 bg-primary/20 rounded-t-lg relative">
              <div className="absolute inset-x-0 top-0 h-1 bg-primary"></div>
              <div className="absolute bottom-[-32px] left-1/2 -translate-x-1/2 text-[10px] font-bold text-outline">
                FEB
              </div>
            </div>
            <div className="flex-1 h-40 bg-primary/20 rounded-t-lg relative">
              <div className="absolute inset-x-0 top-0 h-1 bg-primary"></div>
              <div className="absolute bottom-[-32px] left-1/2 -translate-x-1/2 text-[10px] font-bold text-outline">
                MAR
              </div>
            </div>
            <div className="flex-1 h-56 bg-primary/20 rounded-t-lg relative">
              <div className="absolute inset-x-0 top-0 h-1 bg-primary"></div>
              <div className="absolute bottom-[-32px] left-1/2 -translate-x-1/2 text-[10px] font-bold text-outline">
                APR
              </div>
            </div>
            <div className="flex-1 h-64 bg-primary/20 rounded-t-lg relative">
              <div className="absolute inset-x-0 top-0 h-1 bg-primary"></div>
              <div className="absolute bottom-[-32px] left-1/2 -translate-x-1/2 text-[10px] font-bold text-outline">
                MAY
              </div>
            </div>
            <div className="flex-1 h-52 bg-primary/20 rounded-t-lg relative">
              <div className="absolute inset-x-0 top-0 h-1 bg-primary"></div>
              <div className="absolute bottom-[-32px] left-1/2 -translate-x-1/2 text-[10px] font-bold text-outline">
                JUN
              </div>
            </div>
          </div>
        </div>

        {/* Category Popularity */}
        <div className="lg:col-span-4 bg-surface-container-low p-8 rounded-xl flex flex-col items-center">
          <div className="w-full mb-8">
            <h3 className="text-xl font-bold font-headline mb-1">
              Tour Popularity
            </h3>
            <p className="text-sm text-outline">By duration category</p>
          </div>
          <div className="relative w-48 h-48 mb-8">
            <div
              className="absolute inset-0 rounded-full"
              style={{
                background:
                  "conic-gradient(#0040a1 0% 55%, #6cf8bb 55% 85%, #ffb95f 85% 100%)",
              }}
            ></div>
            <div className="absolute inset-4 rounded-full bg-surface-container-low flex items-center justify-center">
              <div className="text-center">
                <span className="block text-2xl font-black text-on-surface">
                  320
                </span>
                <span className="text-[10px] font-bold uppercase text-outline">
                  Tours Total
                </span>
              </div>
            </div>
          </div>
          <div className="w-full space-y-4">
            <div className="flex justify-between items-center p-3 rounded-lg bg-surface-container-lowest/50">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-primary"></span>
                <span className="text-xs font-bold text-on-surface">
                  3 Ngày 2 Đêm (3n2d)
                </span>
              </div>
              <span className="text-xs font-bold text-on-surface">55%</span>
            </div>
            <div className="flex justify-between items-center p-3 rounded-lg bg-surface-container-lowest/50">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-secondary-container"></span>
                <span className="text-xs font-bold text-on-surface">
                  2 Ngày 1 Đêm (2n1d)
                </span>
              </div>
              <span className="text-xs font-bold text-on-surface">30%</span>
            </div>
            <div className="flex justify-between items-center p-3 rounded-lg bg-surface-container-lowest/50">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-tertiary-fixed-dim"></span>
                <span className="text-xs font-bold text-on-surface">
                  Daily Tour
                </span>
              </div>
              <span className="text-xs font-bold text-on-surface">15%</span>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Bookings Table Section */}
      <section className="space-y-6">
        <div className="flex justify-between items-center">
          <h3 className="text-2xl font-black font-headline tracking-tight">
            Recent Bookings
          </h3>
          <button className="text-primary text-sm font-bold flex items-center gap-1 hover:underline">
            View All Bookings{" "}
            <span
              className="material-symbols-outlined text-sm"
              data-icon="chevron_right"
            >
              chevron_right
            </span>
          </button>
        </div>
        <div className="bg-surface-container-lowest rounded-xl overflow-hidden shadow-[0_4px_20px_rgb(0,0,0,0.03)] border border-outline-variant/10">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-surface-container-low">
                  <th className="px-8 py-5 text-[10px] font-bold uppercase tracking-widest text-outline">
                    Order ID
                  </th>
                  <th className="px-6 py-5 text-[10px] font-bold uppercase tracking-widest text-outline">
                    Customer
                  </th>
                  <th className="px-6 py-5 text-[10px] font-bold uppercase tracking-widest text-outline">
                    Tour Package
                  </th>
                  <th className="px-6 py-5 text-[10px] font-bold uppercase tracking-widest text-outline">
                    Travel Date
                  </th>
                  <th className="px-6 py-5 text-[10px] font-bold uppercase tracking-widest text-outline">
                    Amount
                  </th>
                  <th className="px-6 py-5 text-[10px] font-bold uppercase tracking-widest text-outline text-right">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-outline-variant/10">
                <tr className="hover:bg-surface-container-low/50 transition-colors">
                  <td className="px-8 py-5 font-headline font-bold text-primary">
                    #DV-9482
                  </td>
                  <td className="px-6 py-5">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-primary-fixed flex items-center justify-center text-on-primary-fixed text-[10px] font-bold">
                        NH
                      </div>
                      <div>
                        <p className="text-sm font-bold text-on-surface">
                          Nguyễn Văn Hùng
                        </p>
                        <p className="text-[10px] text-outline">
                          hung.nv@email.com
                        </p>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-5">
                    <p className="text-sm font-medium text-on-surface">
                      Khám phá Paris hoa lệ
                    </p>
                    <p className="text-[10px] text-outline">
                      5 Ngày 4 Đêm • Group Tour
                    </p>
                  </td>
                  <td className="px-6 py-5 text-sm text-on-surface">
                    Oct 24, 2023
                  </td>
                  <td className="px-6 py-5 text-sm font-bold text-on-surface">
                    45.000.000 VNĐ
                  </td>
                  <td className="px-6 py-5 text-right">
                    <span className="inline-flex items-center px-3 py-1 rounded-full bg-secondary-container/50 text-on-secondary-container text-[10px] font-bold">
                      PAID
                    </span>
                  </td>
                </tr>
                <tr className="bg-surface-container-low/20 hover:bg-surface-container-low/50 transition-colors">
                  <td className="px-8 py-5 font-headline font-bold text-primary">
                    #DV-9481
                  </td>
                  <td className="px-6 py-5">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-tertiary-fixed flex items-center justify-center text-on-tertiary-fixed text-[10px] font-bold">
                        TL
                      </div>
                      <div>
                        <p className="text-sm font-bold text-on-surface">
                          Trần Thị Lan
                        </p>
                        <p className="text-[10px] text-outline">
                          lan.tt@email.com
                        </p>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-5">
                    <p className="text-sm font-medium text-on-surface">
                      Hành trình Di sản miền Trung
                    </p>
                    <p className="text-[10px] text-outline">
                      3 Ngày 2 Đêm • Family Package
                    </p>
                  </td>
                  <td className="px-6 py-5 text-sm text-on-surface">
                    Oct 22, 2023
                  </td>
                  <td className="px-6 py-5 text-sm font-bold text-on-surface">
                    12.500.000 VNĐ
                  </td>
                  <td className="px-6 py-5 text-right">
                    <span className="inline-flex items-center px-3 py-1 rounded-full bg-tertiary-fixed/30 text-on-tertiary-fixed-variant text-[10px] font-bold uppercase">
                      PENDING
                    </span>
                  </td>
                </tr>
                <tr className="hover:bg-surface-container-low/50 transition-colors">
                  <td className="px-8 py-5 font-headline font-bold text-primary">
                    #DV-9480
                  </td>
                  <td className="px-6 py-5">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-surface-dim flex items-center justify-center text-outline text-[10px] font-bold">
                        QD
                      </div>
                      <div>
                        <p className="text-sm font-bold text-on-surface">
                          Quốc Duy
                        </p>
                        <p className="text-[10px] text-outline">
                          duy.q@email.com
                        </p>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-5">
                    <p className="text-sm font-medium text-on-surface">
                      Sapa - Mùa lúa chín
                    </p>
                    <p className="text-[10px] text-outline">
                      Daily Tour • Couple
                    </p>
                  </td>
                  <td className="px-6 py-5 text-sm text-on-surface">
                    Oct 20, 2023
                  </td>
                  <td className="px-6 py-5 text-sm font-bold text-on-surface">
                    3.200.000 VNĐ
                  </td>
                  <td className="px-6 py-5 text-right">
                    <span className="inline-flex items-center px-3 py-1 rounded-full bg-error-container/30 text-on-error-container text-[10px] font-bold uppercase">
                      CANCELLED
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </div>
  );
}
