/**
 * API Service for QuickNotes Frontend
 * Handles all HTTP communication with the backend.
 * Uses environment variable for API URL or defaults to relative path (proxied by Nginx/Vite).
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

/**
 * Custom error class for API errors
 */
export class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
  }
}

/**
 * Generic fetch wrapper with error handling
 */
async function fetchApi(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;

  const defaultHeaders = {
    'Content-Type': 'application/json',
  };

  const config = {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  };

  try {
    const response = await fetch(url, config);

    // Parse JSON response if available
    let data;
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      data = await response.json();
    } else {
      data = await response.text();
    }

    if (!response.ok) {
      const errorMessage = data?.error || data?.errors?.join(', ') || `HTTP Error ${response.status}`;
      throw new ApiError(errorMessage, response.status, data);
    }

    return data;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    // Network errors or JSON parsing errors
    console.error('API Fetch Error:', error);
    throw new ApiError(
      error.message || 'Failed to connect to the server. Please check your network.',
      0,
      null
    );
  }
}

/**
 * Notes API Endpoints
 */
export const notesApi = {
  /**
   * Fetch all notes with optional search query
   */
  async getAll(searchQuery = '') {
    const queryParam = searchQuery ? `?search=${encodeURIComponent(searchQuery)}` : '';
    return fetchApi(`/notes${queryParam}`);
  },

  /**
   * Fetch a single note by ID
   */
  async getById(id) {
    return fetchApi(`/notes/${id}`);
  },

  /**
   * Create a new note
   */
  async create(noteData) {
    return fetchApi('/notes', {
      method: 'POST',
      body: JSON.stringify(noteData),
    });
  },

  /**
   * Update an existing note
   */
  async update(id, noteData) {
    return fetchApi(`/notes/${id}`, {
      method: 'PUT',
      body: JSON.stringify(noteData),
    });
  },

  /**
   * Delete a note by ID
   */
  async delete(id) {
    return fetchApi(`/notes/${id}`, {
      method: 'DELETE',
    });
  },

  /**
   * Check backend health
   */
  async checkHealth() {
    return fetchApi('/health');
  }
};