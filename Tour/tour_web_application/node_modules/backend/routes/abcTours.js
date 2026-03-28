const express = require('express');
const router = express.Router();
const { getAllTours, getTourById, generateTour, deleteTour } = require('../controllers/abcToursController');

// GET  /api/abc-tours          — list all stored tours
router.get('/', getAllTours);

// POST /api/abc-tours/generate — run Hybrid ABC-SCSO and save result
router.post('/generate', generateTour);

// GET  /api/abc-tours/:id      — get single tour by id
router.get('/:id', getTourById);

// DELETE /api/abc-tours/:id    — delete a tour
router.delete('/:id', deleteTour);

module.exports = router;
