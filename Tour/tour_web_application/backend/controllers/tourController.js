const Tour = require('../models/Tour');

// @desc    Get all tours
// @route   GET /api/tours
// @access  Public
const getTours = async (req, res) => {
  try {
    const tours = await Tour.find({});
    res.json({ success: true, count: tours.length, data: tours });
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

// @desc    Get single tour
// @route   GET /api/tours/:id
// @access  Public
const getTourById = async (req, res) => {
  try {
    const tour = await Tour.findById(req.params.id);

    if (tour) {
      res.json({ success: true, data: tour });
    } else {
      res.status(404).json({ success: false, message: 'Tour not found' });
    }
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

// @desc    Create a tour
// @route   POST /api/tours
// @access  Private/Admin
const createTour = async (req, res) => {
  try {
    const { 
      title, description, price, location, 
      duration, maxGroupSize, isFeatured, itinerary, startDates 
    } = req.body;

    let images = [];
    if (req.files && req.files.length > 0) {
      images = req.files.map((file) => file.path); // Cloudinary URL
    }

    const parsedItinerary = itinerary ? JSON.parse(itinerary) : [];
    const parsedStartDates = startDates ? JSON.parse(startDates) : [];

    const tour = new Tour({
      title,
      description,
      price,
      location,
      duration,
      maxGroupSize,
      isFeatured: isFeatured === 'true',
      itinerary: parsedItinerary,
      startDates: parsedStartDates,
      images,
    });

    const createdTour = await tour.save();
    res.status(201).json({ success: true, data: createdTour });
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

// @desc    Update a tour
// @route   PUT /api/tours/:id
// @access  Private/Admin
const updateTour = async (req, res) => {
  try {
    const { 
      title, description, price, location, 
      duration, maxGroupSize, isFeatured, itinerary, startDates 
    } = req.body;

    let tour = await Tour.findById(req.params.id);

    if (!tour) {
      return res.status(404).json({ success: false, message: 'Tour not found' });
    }

    let images = tour.images;
    if (req.files && req.files.length > 0) {
      images = req.files.map((file) => file.path); // overwrite or append based on logic. Let's overwrite for simplicity
    }

    tour.title = title || tour.title;
    tour.description = description || tour.description;
    tour.price = price || tour.price;
    tour.location = location || tour.location;
    tour.duration = duration || tour.duration;
    tour.maxGroupSize = maxGroupSize || tour.maxGroupSize;
    tour.isFeatured = isFeatured !== undefined ? isFeatured === 'true' : tour.isFeatured;
    tour.images = images;
    
    if (itinerary) tour.itinerary = JSON.parse(itinerary);
    if (startDates) tour.startDates = JSON.parse(startDates);

    const updatedTour = await tour.save();
    res.json({ success: true, data: updatedTour });
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

// @desc    Delete a tour
// @route   DELETE /api/tours/:id
// @access  Private/Admin
const deleteTour = async (req, res) => {
  try {
    const tour = await Tour.findById(req.params.id);

    if (tour) {
      await tour.deleteOne();
      res.json({ success: true, message: 'Tour removed' });
    } else {
      res.status(404).json({ success: false, message: 'Tour not found' });
    }
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
};

module.exports = {
  getTours,
  getTourById,
  createTour,
  updateTour,
  deleteTour,
};
