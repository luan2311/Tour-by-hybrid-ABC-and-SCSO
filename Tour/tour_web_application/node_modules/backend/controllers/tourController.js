/**
 * tourController.js
 * Tất cả dữ liệu tour được lưu trong file JSON (tours_output.json).
 * Không còn dùng MongoDB / Mongoose.
 */

const fs = require('fs');
const path = require('path');
const axios = require('axios');

const OUTPUT_FILE = path.join(__dirname, '..', 'data', 'tours_output.json');

// ── helpers ────────────────────────────────────────────────────────

const readData = () => {
  try {
    const raw = fs.readFileSync(OUTPUT_FILE, 'utf8');
    return JSON.parse(raw);
  } catch {
    return { generated_at: null, tours: [] };
  }
};

const writeData = (data) => {
  fs.writeFileSync(OUTPUT_FILE, JSON.stringify(data, null, 2), 'utf8');
};

// Ensure data directory & file exist
const dataDir = path.join(__dirname, '..', 'data');
if (!fs.existsSync(dataDir)) fs.mkdirSync(dataDir, { recursive: true });
if (!fs.existsSync(OUTPUT_FILE)) {
  writeData({ generated_at: null, tours: [] });
}

// ── CRUD ───────────────────────────────────────────────────────────

// GET /api/tours
const getTours = (req, res) => {
  const data = readData();
  const tours = data.tours || [];
  res.json({ success: true, count: tours.length, data: tours });
};

// GET /api/tours/:id
const getTourById = (req, res) => {
  const data = readData();
  const tour = (data.tours || []).find((t) => t.id === req.params.id);
  if (!tour) {
    return res.status(404).json({ success: false, message: 'Tour không tìm thấy' });
  }
  res.json({ success: true, data: tour });
};

// POST /api/tours  (tạo tour thủ công)
const createTour = (req, res) => {
  try {
    const {
      title, description, price, location, duration,
      maxGroupSize, isFeatured, itinerary, startDates,
    } = req.body;

    const data = readData();

    const newTour = {
      id: `TOUR_${Date.now()}`,
      title,
      description,
      price: Number(price) || 0,
      location,
      destination: location,
      duration: Number(duration) || 1,
      num_days: Number(duration) || 1,
      nights: Math.max(Number(duration) - 1, 0),
      maxGroupSize: Number(maxGroupSize) || 15,
      isFeatured: isFeatured === true || isFeatured === 'true',
      itinerary: typeof itinerary === 'string' ? JSON.parse(itinerary) : (itinerary || []),
      startDates: typeof startDates === 'string' ? JSON.parse(startDates) : (startDates || []),
      images: [],
      generated_at: new Date().toISOString(),
      source: 'manual',
    };

    data.tours.unshift(newTour);
    data.generated_at = new Date().toISOString();
    writeData(data);

    res.status(201).json({ success: true, data: newTour });
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

// PUT /api/tours/:id
const updateTour = (req, res) => {
  try {
    const data = readData();
    const idx = (data.tours || []).findIndex((t) => t.id === req.params.id);

    if (idx === -1) {
      return res.status(404).json({ success: false, message: 'Tour không tìm thấy' });
    }

    const existing = data.tours[idx];
    const {
      title, description, price, location, duration,
      maxGroupSize, isFeatured, itinerary, startDates,
    } = req.body;

    data.tours[idx] = {
      ...existing,
      title: title || existing.title,
      description: description || existing.description,
      price: price !== undefined ? Number(price) : existing.price,
      location: location || existing.location,
      destination: location || existing.destination,
      duration: duration !== undefined ? Number(duration) : existing.duration,
      num_days: duration !== undefined ? Number(duration) : existing.num_days,
      maxGroupSize: maxGroupSize !== undefined ? Number(maxGroupSize) : existing.maxGroupSize,
      isFeatured: isFeatured !== undefined ? (isFeatured === true || isFeatured === 'true') : existing.isFeatured,
      itinerary: itinerary
        ? (typeof itinerary === 'string' ? JSON.parse(itinerary) : itinerary)
        : existing.itinerary,
      startDates: startDates
        ? (typeof startDates === 'string' ? JSON.parse(startDates) : startDates)
        : existing.startDates,
      updatedAt: new Date().toISOString(),
    };

    writeData(data);
    res.json({ success: true, data: data.tours[idx] });
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

// DELETE /api/tours/:id
const deleteTour = (req, res) => {
  try {
    const data = readData();
    const before = (data.tours || []).length;
    data.tours = (data.tours || []).filter((t) => t.id !== req.params.id);

    if (data.tours.length === before) {
      return res.status(404).json({ success: false, message: 'Tour không tìm thấy' });
    }

    writeData(data);
    res.json({ success: true, message: 'Đã xóa tour' });
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

// GET /api/tours/provinces  → lấy từ Python service
const getProvinces = async (req, res) => {
  try {
    const pythonUrl = process.env.PYTHON_API_URL || 'http://localhost:8000';
    const response = await axios.get(`${pythonUrl}/api/tours/provinces`, { timeout: 5000 });
    res.json(response.data);
  } catch (error) {
    // Return fallback list if Python service not running
    res.json({
      success: true,
      data: [
        'An Giang', 'Bà Rịa - Vũng Tàu', 'Bình Dương', 'Bình Phước', 'Bình Thuận',
        'Bình Định', 'Bạc Liêu', 'Bắc Giang', 'Bắc Kạn', 'Bắc Ninh',
        'Bến Tre', 'Cao Bằng', 'Cà Mau', 'Cần Thơ', 'Đà Lạt', 'Đà Nẵng',
        'Đắk Lắk', 'Đắk Nông', 'Điện Biên', 'Đồng Nai', 'Đồng Tháp',
        'Gia Lai', 'Hà Giang', 'Hà Nam', 'Hà Nội', 'Hà Tĩnh',
        'Hải Dương', 'Hải Phòng', 'Hậu Giang', 'Hòa Bình', 'Hội An',
        'Huế', 'Hưng Yên', 'Khánh Hòa', 'Kiên Giang', 'Kon Tum',
        'Lai Châu', 'Lâm Đồng', 'Lạng Sơn', 'Lào Cai', 'Long An',
        'Nam Định', 'Nghệ An', 'Ninh Bình', 'Ninh Thuận', 'Phú Thọ',
        'Phú Yên', 'Quảng Bình', 'Quảng Nam', 'Quảng Ngãi', 'Quảng Ninh',
        'Quảng Trị', 'Sóc Trăng', 'Sơn La', 'Tây Ninh', 'Thái Bình',
        'Thái Nguyên', 'Thanh Hóa', 'Thừa Thiên Huế', 'Tiền Giang', 'TP. Hồ Chí Minh',
        'Trà Vinh', 'Tuyên Quang', 'Vĩnh Long', 'Vĩnh Phúc', 'Yên Bái'
      ],
    });
  }
};

// POST /api/tours/generate  → gọi Python AI rồi lưu JSON
const generateTourWithAI = async (req, res) => {
  try {
    const { destination, num_days } = req.body;
    if (!destination || !num_days) {
      return res.status(400).json({ success: false, message: 'Thiếu destination hoặc num_days' });
    }

    const pythonUrl = process.env.PYTHON_API_URL || 'http://localhost:8000';
    const response = await axios.post(
      `${pythonUrl}/api/abc-tours/generate`,
      { destination, num_days: parseInt(num_days) },
      { timeout: 120000 }
    );

    const algorithmResult = response.data;
    if (!algorithmResult || (!algorithmResult.success && algorithmResult.status !== 'success')) {
      throw new Error('Thuật toán AI trả về lỗi');
    }

    const routePlan = algorithmResult.data;
    const nights = Math.max(parseInt(num_days) - 1, 0);
    const tourId = `${destination.toUpperCase().replace(/\s+/g, '_')}_${num_days}D${nights}N_${Date.now()}`;

    const newTour = {
      id: tourId,
      destination: routePlan.destination || destination,
      num_days: routePlan.num_days || parseInt(num_days),
      nights,
      title: `Tour ${destination} ${num_days} Ngày ${nights} Đêm`,
      fitness: routePlan.fitness,
      route_plan: routePlan.route_plan,
      generated_at: new Date().toISOString(),
      source: 'ai',
    };

    const data = readData();
    data.tours.unshift(newTour);
    data.generated_at = new Date().toISOString();
    writeData(data);

    res.status(201).json({ success: true, data: newTour });
  } catch (error) {
    console.error('generateTourWithAI error:', error.message);
    if (error.code === 'ECONNREFUSED') {
      return res.status(503).json({
        success: false,
        message: 'Dịch vụ AI chưa khởi động. Vui lòng chạy lại start-all.bat',
      });
    }
    res.status(500).json({
      success: false,
      message: error.response?.data?.detail || error.message,
    });
  }
};

module.exports = {
  getTours,
  getTourById,
  createTour,
  updateTour,
  deleteTour,
  getProvinces,
  generateTourWithAI,
};
