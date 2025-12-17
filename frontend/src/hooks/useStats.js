/**
 * useStats Hook
 * Manages real-time stats polling
 */
import { useState, useEffect, useCallback } from 'react';
import { statsApi } from '../services/api';

export function useStats(pollingInterval = 1000) {
    const [stats, setStats] = useState(null);
    const [status, setStatus] = useState('idle');
    const [error, setError] = useState(null);

    const fetchStats = useCallback(async () => {
        try {
            const data = await statsApi.getStats();
            setStats(data);
            setStatus(data.status);
            setError(null);
        } catch (err) {
            setError(err.message);
        }
    }, []);

    useEffect(() => {
        fetchStats(); // Initial fetch
        const interval = setInterval(fetchStats, pollingInterval);
        return () => clearInterval(interval);
    }, [fetchStats, pollingInterval]);

    const totalCount = stats?.counts
        ? Object.values(stats.counts).reduce((a, b) => a + b, 0)
        : 0;

    return {
        stats,
        status,
        error,
        totalCount,
        fps: stats?.fps || 0,
        frameIdx: stats?.frame_idx || 0,
        counts: stats?.counts || {},
        refetch: fetchStats
    };
}
