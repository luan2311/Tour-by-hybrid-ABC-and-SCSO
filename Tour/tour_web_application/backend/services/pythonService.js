const axios = require('axios');

// Default python service URL from environment variables or hardcoded default
const PYTHON_API_URL = process.env.PYTHON_API_URL || 'http://localhost:8000';

const pythonApi = axios.create({
  baseURL: PYTHON_API_URL,
});

/**
 * Call the Python algorithm to generate a tour plan
 * @param {Object} data - { destination, num_days }
 * @returns {Promise<Object>} - The generated tour
 */
const generateTour = async (data) => {
  try {
    const response = await pythonApi.post(`/api/algorithm/generate`, data);
    return response.data;
  } catch (error) {
    console.error('Error generating tour from Python service:', error.message);
    if (error.response) {
      throw new Error(error.response.data.detail || error.response.statusText);
    } else if (error.request) {
      throw new Error('No response from Python Algorithm service. Make sure it is running.');
    } else {
      throw new Error('Failed to set up request to Python Algorithm service.');
    }
  }
};

/**
 * Call the Python algorithm to get the list of provinces
 * @returns {Promise<Object>} - The list of provinces with POI count
 */
const getProvinces = async () => {
    try {
        const response = await pythonApi.get(`/api/algorithm/provinces`);
        return response.data;
    } catch (error) {
        console.error('Error fetching provinces from Python service:', error.message);
        if (error.response) {
            throw new Error(error.response.data.detail || error.response.statusText);
        } else if (error.request) {
            throw new Error('No response from Python Algorithm service. Make sure it is running.');
        } else {
            throw new Error('Failed to set up request to Python Algorithm service.');
        }
    }
}

module.exports = {
  generateTour,
  getProvinces
};
