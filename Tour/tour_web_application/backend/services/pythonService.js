const axios = require('axios');

// Default python service URL from environment variables or hardcoded default
const PYTHON_API_URL = process.env.PYTHON_API_URL || 'http://localhost:8000';

/**
 * Call the Python service to get predictions
 * @param {Object} data - The data to send to the python service
 * @returns {Promise<Object>} - The prediction result
 */
const getPrediction = async (data) => {
  try {
    // Assuming the Python service has a /predict endpoint
    const response = await axios.post(`${PYTHON_API_URL}/predict`, data);
    return response.data;
  } catch (error) {
    console.error('Error calling Python service:', error.message);
    if (error.response) {
      // The request was made and the server responded with a status code
      // that falls out of the range of 2xx
      throw new Error(`Python service error: ${error.response.data.detail || error.response.statusText}`);
    } else if (error.request) {
      // The request was made but no response was received
      throw new Error('No response from Python service. Make sure it is running.');
    } else {
      // Something happened in setting up the request that triggered an Error
      throw new Error('Failed to set up request to Python service.');
    }
  }
};

module.exports = {
  getPrediction
};
