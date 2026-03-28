const mongoose = require('mongoose');

const tourSchema = new mongoose.Schema(
  {
    title: {
      type: String,
      required: true,
      unique: true,
    },
    description: {
      type: String,
      required: true,
    },
    price: {
      type: Number,
      required: true,
    },
    location: {
      type: String,
      required: true,
    },
    duration: {
      type: Number,
      required: true,
      comment: 'Duration in days',
    },
    maxGroupSize: {
      type: Number,
      required: true,
    },
    images: [
      {
        type: String,
        required: true,
      },
    ],
    startDates: [
      {
        type: Date,
      },
    ],
    isFeatured: {
      type: Boolean,
      default: false,
    },
    itinerary: [
      {
        day: Number,
        title: String,
        details: String,
      },
    ],
  },
  { timestamps: true }
);

module.exports = mongoose.model('Tour', tourSchema);
