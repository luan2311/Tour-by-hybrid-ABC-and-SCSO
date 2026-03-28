const mongoose = require('mongoose');

const connectDB = async () => {
  // If no MONGODB_URI set, skip silently (using JSON file storage instead)
  if (!process.env.MONGODB_URI || process.env.MONGODB_URI === 'skip') {
    console.log('ℹ️  MongoDB disabled — using JSON file storage (tours_output.json)');
    return;
  }
  try {
    const conn = await mongoose.connect(process.env.MONGODB_URI);
    console.log(`✅ MongoDB Connected: ${conn.connection.host}`);
  } catch (error) {
    console.warn(`⚠️  MongoDB không kết nối được: ${error.message}`);
    console.warn('   → Server tiếp tục chạy với JSON file storage.');
    // Do NOT call process.exit(1) — server keeps running
  }
};

module.exports = connectDB;
