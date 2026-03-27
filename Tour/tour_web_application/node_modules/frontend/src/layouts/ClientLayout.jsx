import { Outlet } from "react-router-dom";
import Header from "../components/common/Header";
import Footer from "../components/common/Footer";
export default function ClientLayout() {
  return (
    <div className="relative flex min-h-screen w-full flex-col">
      {" "}
      <div className="layout-container flex h-full grow flex-col">
        {" "}
        <div className="px-4 md:px-10 lg:px-20 xl:px-40 flex flex-1 justify-center py-5">
          {" "}
          <div className="layout-content-container flex flex-col w-full max-w-[1280px] flex-1">
            {" "}
            <Header />{" "}
            <main className="mt-8 flex-1">
              {" "}
              <Outlet />{" "}
            </main>{" "}
            <Footer />{" "}
          </div>{" "}
        </div>{" "}
      </div>{" "}
    </div>
  );
}
