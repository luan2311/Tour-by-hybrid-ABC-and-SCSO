const express = require('express');
const router = express.Router();
const {
  getTours,
  getTourById,
  createTour,
  updateTour,
  deleteTour,
} = require('../controllers/tourController');
const { protect, admin } = require('../middlewares/authMiddleware');
const upload = require('../middlewares/uploadMiddleware');

router.route('/')
  .get(getTours)
  .post(protect, admin, upload.array('images', 5), createTour);

router.route('/:id')
  .get(getTourById)
  .put(protect, admin, upload.array('images', 5), updateTour)
  .delete(protect, admin, deleteTour);

module.exports = router;
