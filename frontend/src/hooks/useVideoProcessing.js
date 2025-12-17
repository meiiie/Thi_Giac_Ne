/**
 * useVideoProcessing Hook
 * Manages video processing state and actions
 */
import { useState, useCallback } from 'react';
import { videoApi } from '../services/api';

export function useVideoProcessing() {
    const [videoPath, setVideoPath] = useState(null);
    const [videoUrl, setVideoUrl] = useState('');
    const [previewUrl, setPreviewUrl] = useState('');
    const [isProcessing, setIsProcessing] = useState(false);
    const [error, setError] = useState(null);

    const importVideo = useCallback(async () => {
        try {
            setError(null);
            const path = await window.electron.selectVideo();

            if (path) {
                setVideoPath(path);
                setVideoUrl('');
                setIsProcessing(false);

                // Get preview
                const blob = await videoApi.getPreview(path);
                setPreviewUrl(URL.createObjectURL(blob));
            }

            return path;
        } catch (err) {
            setError(err.message);
            return null;
        }
    }, []);

    const start = useCallback(async () => {
        if (!videoPath) {
            setError('Please import a video first');
            return false;
        }

        try {
            setError(null);
            await videoApi.start(videoPath);
            setIsProcessing(true);
            setPreviewUrl('');
            setVideoUrl(videoApi.getFeedUrl());
            return true;
        } catch (err) {
            setError(err.message);
            return false;
        }
    }, [videoPath]);

    const stop = useCallback(async () => {
        try {
            await videoApi.stop();
            setVideoUrl('');
            setIsProcessing(false);
        } catch (err) {
            setError(err.message);
        }
    }, []);

    const pause = useCallback(async () => {
        try {
            await videoApi.pause();
        } catch (err) {
            setError(err.message);
        }
    }, []);

    const resume = useCallback(async () => {
        try {
            await videoApi.resume();
        } catch (err) {
            setError(err.message);
        }
    }, []);

    const refreshFeed = useCallback(() => {
        if (isProcessing) {
            setVideoUrl(videoApi.getFeedUrl());
        }
    }, [isProcessing]);

    return {
        videoPath,
        videoUrl,
        previewUrl,
        isProcessing,
        error,
        actions: {
            importVideo,
            start,
            stop,
            pause,
            resume,
            refreshFeed
        }
    };
}
