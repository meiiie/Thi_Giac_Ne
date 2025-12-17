/**
 * useImages Hook
 * Manages captured vehicle images
 */
import { useState, useEffect, useCallback } from 'react';
import { imagesApi } from '../services/api';

export function useImages(options = {}) {
    const {
        autoRefresh = false,
        refreshInterval = 2000,
        limit = 100
    } = options;

    const [images, setImages] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const fetchImages = useCallback(async () => {
        try {
            setLoading(true);
            const data = await imagesApi.getImages(limit);
            setImages(data.reverse()); // Newest first
            setError(null);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }, [limit]);

    // Auto-refresh when enabled
    useEffect(() => {
        if (autoRefresh) {
            fetchImages();
            const interval = setInterval(fetchImages, refreshInterval);
            return () => clearInterval(interval);
        }
    }, [autoRefresh, refreshInterval, fetchImages]);

    const getRecentImages = useCallback((count = 10) => {
        return images.slice(0, count);
    }, [images]);

    return {
        images,
        loading,
        error,
        refetch: fetchImages,
        getRecentImages,
        getImageUrl: imagesApi.getImageUrl
    };
}
