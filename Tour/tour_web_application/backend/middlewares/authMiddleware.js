const jwt = require('jsonwebtoken');
const fs = require('fs');
const path = require('path');

const USERS_FILE = path.join(__dirname, '..', 'data', 'users.json');

const readUsers = () => {
  try {
    const raw = fs.readFileSync(USERS_FILE, 'utf8');
    return JSON.parse(raw).users || [];
  } catch {
    return [];
  }
};

// @desc    protect route — verify JWT, attach user to req
const protect = (req, res, next) => {
  let token;

  if (
    req.headers.authorization &&
    req.headers.authorization.startsWith('Bearer')
  ) {
    try {
      token = req.headers.authorization.split(' ')[1];

      const decoded = jwt.verify(token, process.env.JWT_SECRET || 'tour_secret_key');

      const users = readUsers();
      const user = users.find((u) => u.id === decoded.id);

      if (!user) {
        return res.status(401).json({ success: false, message: 'Người dùng không tồn tại' });
      }

      // Attach user (without password) to request
      req.user = {
        id: user.id,
        name: user.name,
        email: user.email,
        role: user.role,
      };

      return next();
    } catch (error) {
      return res
        .status(401)
        .json({ success: false, message: 'Token không hợp lệ hoặc đã hết hạn' });
    }
  }

  if (!token) {
    return res.status(401).json({ success: false, message: 'Chưa đăng nhập' });
  }
};

// @desc    admin-only guard (must be after protect)
const admin = (req, res, next) => {
  if (req.user && req.user.role === 'admin') {
    return next();
  }
  return res.status(403).json({ success: false, message: 'Yêu cầu quyền admin' });
};

module.exports = { protect, admin };
