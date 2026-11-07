const axios = require('axios');
const fs = require('fs');
const path = require('path');

// Path to the tours_output.json file where generated tours are stored
const OUTPUT_FILE = path.join(__dirname, '..', 'data', 'tours_output.json');

// Ensure data directory exists
const dataDir = path.join(__dirname, '..', 'data');
if (!fs.existsSync(dataDir)) {
  fs.mkdirSync(dataDir, { recursive: true });
}

// Initialize file if it doesn't exist
if (!fs.existsSync(OUTPUT_FILE)) {
  fs.writeFileSync(OUTPUT_FILE, JSON.stringify({ generated_at: null, tours: [] }, null, 2), 'utf8');
}

/**
 * GET /api/abc-tours
 * Returns all stored tours from tours_output.json
 */
const getAllTours = async (req, res) => {
  try {
    const raw = fs.readFileSync(OUTPUT_FILE, 'utf8');
    const data = JSON.parse(raw);
    return res.json({
      success: true,
      generated_at: data.generated_at,
      count: (data.tours || []).length,
      data: data.tours || []
    });
  } catch (err) {
    console.error('Error reading tours_output.json:', err);
    return res.status(500).json({ success: false, message: 'Không thể đọc danh sách tour' });
  }
};

/**
 * GET /api/abc-tours/:id
 * Returns a single tour by its ID from tours_output.json
 */
const getTourById = async (req, res) => {
  try {
    const raw = fs.readFileSync(OUTPUT_FILE, 'utf8');
    const data = JSON.parse(raw);
    const tour = (data.tours || []).find(t => t.id === req.params.id);
    if (!tour) {
      return res.status(404).json({ success: false, message: `Không tìm thấy tour với id: ${req.params.id}` });
    }
    return res.json({ success: true, data: tour });
  } catch (err) {
    return res.status(500).json({ success: false, message: 'Không thể đọc tour' });
  }
};

/**
 * POST /api/abc-tours/generate
 * Calls the Python Hybrid ABC-SCSO algorithm and saves result to tours_output.json
 * Body: { destination: string, num_days: number }
 */
const generateTour = async (req, res) => {
  const { destination, num_days, theme } = req.body;

  if (!destination || !num_days) {
    return res.status(400).json({
      success: false,
      message: 'Vui lòng cung cấp destination và num_days'
    });
  }

  const pythonUrl = process.env.PYTHON_API_URL || 'http://localhost:8000';

  try {
    // Call the Python microservice (Hybrid ABC-SCSO in optimizer.py)
    const response = await axios.post(`${pythonUrl}/api/abc-tours/generate`, {
      destination,
      num_days: parseInt(num_days),
      theme: theme || 'all'
    }, { timeout: 120000 }); // 2 min timeout for algorithm

    const algorithmResult = response.data; // { success, data: { destination, num_days, theme, fitness, route_plan, log } }

    if (!algorithmResult || (!algorithmResult.success && algorithmResult.status !== 'success')) {
      return res.status(500).json({ success: false, message: 'Thuật toán trả về lỗi' });
    }

    const routePlan = algorithmResult.data;

    // Build a tour record in a standard format to store
    const nights = Math.max(parseInt(num_days) - 1, 0);
    const tourId = `${destination.toUpperCase().replace(/\s+/g, '_')}_${num_days}D${nights}N_${Date.now()}`;

    const newTour = {
      id: tourId,
      destination: routePlan.destination,
      num_days: routePlan.num_days,
      nights,
      theme: routePlan.theme || theme || 'all',
      title: `Tour ${destination} ${num_days} Ngày ${nights} Đêm`,
      fitness: routePlan.fitness,
      total_cost: routePlan.total_cost || Math.max(100000, Math.round(routePlan.fitness * 1000)),
      cost_breakdown: routePlan.cost_breakdown || {},
      route_plan: routePlan.route_plan,
      generated_at: new Date().toISOString()
    };

    // Append to tours_output.json
    let currentData = { generated_at: null, tours: [] };
    try {
      const raw = fs.readFileSync(OUTPUT_FILE, 'utf8');
      currentData = JSON.parse(raw);
    } catch (e) { /* start fresh */ }

    currentData.tours.unshift(newTour); // Add to beginning
    currentData.generated_at = new Date().toISOString();

    fs.writeFileSync(OUTPUT_FILE, JSON.stringify(currentData, null, 2), 'utf8');

    return res.json({
      success: true,
      message: `Đã tạo tour thành công cho ${destination} (${num_days} ngày)`,
      data: newTour
    });

  } catch (err) {
    console.error('Error calling Python algorithm:', err.message);
    if (err.code === 'ECONNREFUSED') {
      return res.status(503).json({
        success: false,
        message: 'Dịch vụ AI thuật toán chưa khởi động. Vui lòng chạy lại start-all.bat'
      });
    }
    return res.status(500).json({
      success: false,
      message: err.response?.data?.detail || err.message || 'Lỗi khi chạy thuật toán'
    });
  }
};


/**
 * DELETE /api/abc-tours/:id
 * Removes a tour from tours_output.json by its ID
 */
const deleteTour = async (req, res) => {
  try {
    const raw = fs.readFileSync(OUTPUT_FILE, 'utf8');
    const data = JSON.parse(raw);
    const before = (data.tours || []).length;
    data.tours = (data.tours || []).filter((t) => t.id !== req.params.id);

    if (data.tours.length === before) {
      return res.status(404).json({ success: false, message: `Không tìm thấy tour với id: ${req.params.id}` });
    }

    fs.writeFileSync(OUTPUT_FILE, JSON.stringify(data, null, 2), 'utf8');
    return res.json({ success: true, message: 'Đã xóa tour thành công' });
  } catch (err) {
    return res.status(500).json({ success: false, message: 'Lỗi khi xóa tour' });
  }
};

module.exports = { getAllTours, getTourById, generateTour, deleteTour };

