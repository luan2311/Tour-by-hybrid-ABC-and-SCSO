const express = require('express');
const router = express.Router();
const {
  getTours,
  getTourById,
  createTour,
  updateTour,
  deleteTour,
  getProvinces,
  generateTourWithAI
} = require('../controllers/tourController');
const { protect, admin } = require('../middlewares/authMiddleware');
const upload = require('../middlewares/uploadMiddleware');

router.route('/')
  .get(getTours)
  .post(protect, admin, upload.array('images', 5), createTour);

router.get('/provinces', getProvinces);
router.post('/generate', protect, admin, generateTourWithAI);

router.route('/:id')
  .get(getTourById)
  .put(protect, admin, upload.array('images', 5), updateTour)
  .delete(protect, admin, deleteTour);

module.exports = router;
