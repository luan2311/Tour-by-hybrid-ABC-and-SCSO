const pythonService = require('../services/pythonService');

const predict = async (req, res) => {
  try {
    const data = req.body;
    
    // Validate that we have data
    if (!data || Object.keys(data).length === 0) {
      return res.status(400).json({
        success: false,
        message: 'No data provided for prediction'
      });
    }

    // Call the python service layer
    const predictionResult = await pythonService.getPrediction(data);
    
    return res.status(200).json({
      success: true,
      message: 'Prediction successful',
      data: predictionResult
    });
  } catch (error) {
    console.error('Prediction controller error:', error);
    return res.status(500).json({
      success: false,
      message: error.message || 'Error processing prediction request'
    });
  }
};

module.exports = {
  predict
};
