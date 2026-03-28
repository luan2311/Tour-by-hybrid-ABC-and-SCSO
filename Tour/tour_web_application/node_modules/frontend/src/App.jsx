import { BrowserRouter, Routes, Route } from "react-router-dom";
import ClientLayout from "./layouts/ClientLayout";
import AdminLayout from "./layouts/AdminLayout";
import HomePage from "./pages/HomePage";
import TourDetailPage from "./pages/TourDetailPage";
import BookTourPage from "./pages/BookTourPage";
import AiTourPage from "./pages/AiTourPage";
import AdminLoginPage from "./pages/admin/AdminLoginPage";
import AdminDashboard from "./pages/admin/AdminDashboard";
import ManageTours from "./pages/admin/ManageTours";
import EditTourPage from "./pages/admin/EditTourPage";
function App() {
  return (
    <BrowserRouter>
      {" "}
      <Routes>
        {" "}
        <Route path="/" element={<ClientLayout />}>
          {" "}
          <Route index element={<HomePage />} />{" "}
          <Route path="tour/:id" element={<TourDetailPage />} />{" "}
          <Route path="book/:id" element={<BookTourPage />} />{" "}
          <Route path="ai-tour" element={<AiTourPage />} />{" "}
        </Route>{" "}
        <Route path="/admin/login" element={<AdminLoginPage />} />{" "}
        <Route path="/admin" element={<AdminLayout />}>
          {" "}
          <Route path="dashboard" element={<AdminDashboard />} />{" "}
          <Route path="tours" element={<ManageTours />} />{" "}
          <Route path="tour/:id/edit" element={<EditTourPage />} />{" "}
          <Route path="tour/new" element={<EditTourPage />} />{" "}
        </Route>{" "}
      </Routes>{" "}
    </BrowserRouter>
  );
}
export default App;
