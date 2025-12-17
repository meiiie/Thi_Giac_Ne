/**
 * API Service Layer
 * Centralized backend communication following Single Responsibility Principle
 */

const API_BASE_URL = 'http://localhost:8000/api/v1';

// Helper for fetch with error handling
const fetchJSON = async (url, options = {}) => {
    const response = await fetch(url, {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...options.headers
        }
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
        throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
};

// Stats API
export const statsApi = {
    getStats: () => fetchJSON(`${API_BASE_URL}/stats`),
};

// Video Control API
export const videoApi = {
    getPreview: async (videoPath) => {
        const response = await fetch(`${API_BASE_URL}/preview`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ video_path: videoPath })
        });
        if (!response.ok) throw new Error('Failed to get preview');
        return response.blob();
    },

    start: (videoPath) => fetchJSON(`${API_BASE_URL}/start`, {
        method: 'POST',
        body: JSON.stringify({ video_path: videoPath })
    }),

    stop: () => fetchJSON(`${API_BASE_URL}/stop`, { method: 'POST' }),

    pause: () => fetchJSON(`${API_BASE_URL}/pause`, { method: 'POST' }),

    resume: () => fetchJSON(`${API_BASE_URL}/resume`, { method: 'POST' }),

    getFeedUrl: () => `${API_BASE_URL}/feed?t=${Date.now()}`,
};

// Images API
export const imagesApi = {
    getImages: (limit = 100) => fetchJSON(`${API_BASE_URL}/images?limit=${limit}`),

    getImageUrl: (imageId) => `${API_BASE_URL}/image/${imageId}`,

    clearAll: () => fetch(`${API_BASE_URL}/images`, { method: 'DELETE' }).then(r => r.json()),
};

// Settings API
export const settingsApi = {
    getSettings: () => fetchJSON(`${API_BASE_URL}/settings`),

    updateDetection: (settings) => fetchJSON(`${API_BASE_URL}/settings/detection`, {
        method: 'PUT',
        body: JSON.stringify(settings)
    }),

    updateTracking: (settings) => fetchJSON(`${API_BASE_URL}/settings/tracking`, {
        method: 'PUT',
        body: JSON.stringify(settings)
    }),

    reset: () => fetchJSON(`${API_BASE_URL}/settings/reset`, { method: 'POST' }),
};

// Static Image Detection API
export const staticImageApi = {
    detectImage: async (file) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/detect-image`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Upload failed' }));
            throw new Error(error.detail);
        }

        return response.json();
    },

    getResults: () => fetchJSON(`${API_BASE_URL}/static-images`),

    getImageUrl: (imageId, type = 'annotated') =>
        `${API_BASE_URL}/static-image/${imageId}?type=${type}`,

    getCropUrl: (imageId, cropIdx) =>
        `${API_BASE_URL}/static-image/${imageId}/crop/${cropIdx}`,
};

// Counting Line API
export const countingLineApi = {
    getLine: () => fetchJSON(`${API_BASE_URL}/counting-line`),

    setLine: (points) => fetchJSON(`${API_BASE_URL}/counting-line`, {
        method: 'PUT',
        body: JSON.stringify({ points })
    }),

    clearLine: () => fetch(`${API_BASE_URL}/counting-line`, { method: 'DELETE' }).then(r => r.json()),
};

export { API_BASE_URL };
