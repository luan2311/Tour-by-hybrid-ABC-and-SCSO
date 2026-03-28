const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const dotenv = require('dotenv');
const path = require('path');
const fs = require('fs');

// Load env vars
dotenv.config();

// Ensure data directory exists (for JSON storage)
const dataDir = path.join(__dirname, 'data');
if (!fs.existsSync(dataDir)) {
  fs.mkdirSync(dataDir, { recursive: true });
  console.log('📁 Created data/ directory for JSON storage');
}

console.log('ℹ️  Running with JSON file storage (no MongoDB required)');

const app = express();

// Body parser
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Security headers
app.use(helmet());

// Enable CORS
app.use(cors());

// Route files
const authRoutes = require('./routes/auth');
const tourRoutes = require('./routes/tours');
const bookingRoutes = require('./routes/bookings');
const predictRoutes = require('./routes/predict');
const abcToursRoutes = require('./routes/abcTours');

// Mount routers
app.use('/api/auth', authRoutes);
app.use('/api/tours', tourRoutes);
app.use('/api/bookings', bookingRoutes);
app.use('/api/predict', predictRoutes);
app.use('/api/abc-tours', abcToursRoutes); // Hybrid ABC-SCSO generated tours

// Basic Route
app.get('/', (req, res) => {
  res.json({
    message: 'Tour Web Application Backend API',
    storage: 'JSON file (tours_output.json)',
    endpoints: ['/api/auth', '/api/tours', '/api/abc-tours', '/api/bookings'],
  });
});

// Middleware to handle undefined routes
app.use((req, res, next) => {
  res.status(404).json({ success: false, message: 'API Route Not Found' });
});

// Global Error Handler
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(err.status || 500).json({
    success: false,
    message: err.message || 'Internal Server Error',
  });
});

const PORT = process.env.PORT || 5000;

app.listen(PORT, () => {
  console.log(`✅ Backend server running on http://localhost:${PORT}`);
});
