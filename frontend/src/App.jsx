/**
 * App.jsx - Main Application Component
 */
import React, { useState, useEffect } from 'react';

// Custom Hooks
import { useVideoProcessing, useStats, useImages } from './hooks';

// Context
import { ThemeProvider } from './contexts/ThemeContext';

// Components
import { TitleBar } from './components/layout/TitleBar';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { MediaPlayer } from './components/features/MediaPlayer';
import { EventFeed } from './components/features/EventFeed';
import { Gallery } from './components/features/Gallery';
import { SettingsPanel } from './components/features/SettingsPanel';

// API
import { imagesApi } from './services/api';

function AppContent() {
    // State
    const [activeTab, setActiveTab] = useState('dashboard');
    const [showSettings, setShowSettings] = useState(false);

    // Custom Hooks for state management
    const { status, counts, fps, frameIdx, totalCount } = useStats(1000);

    const {
        videoPath,
        videoUrl,
        previewUrl,
        isProcessing,
        actions: videoActions
    } = useVideoProcessing();

    const {
        images: recentImages,
    } = useImages({
        autoRefresh: isProcessing || status === 'running',
        refreshInterval: 2000,
        limit: 20
    });

    const {
        images: allImages,
        loading: galleryLoading,
        refetch: refetchAllImages
    } = useImages({ limit: 100 });

    useEffect(() => {
        if (activeTab === 'gallery') {
            refetchAllImages();
        }
    }, [activeTab, refetchAllImages]);

    const handleStreamError = () => {
        setTimeout(() => {
            if (isProcessing) {
                videoActions.refreshFeed();
            }
        }, 1000);
    };

    const handleClearAll = async () => {
        try {
            await imagesApi.clearAll();
            refetchAllImages();
        } catch (e) {
            console.error('Failed to clear images:', e);
        }
    };

    return (
        <div className="flex flex-col h-screen bg-theme-primary text-theme-primary overflow-hidden">
            {/* Custom Title Bar */}
            <TitleBar />

            <div className="flex flex-1 overflow-hidden">
                {/* Left Sidebar */}
                <Sidebar
                    activeTab={activeTab}
                    onTabChange={setActiveTab}
                    status={status}
                    totalCount={totalCount}
                    fps={fps}
                    onOpenSettings={() => setShowSettings(true)}
                />

                {/* Main Content */}
                <main className="flex-1 flex flex-col">
                    {/* Header */}
                    <Header
                        counts={counts}
                        status={status}
                    />

                    {/* Content Area */}
                    <div className="flex-1 flex overflow-hidden">
                        {activeTab === 'dashboard' && (
                            <>
                                {/* Media Player - Video/Image tabs */}
                                <div className="flex-1 p-4">
                                    <MediaPlayer
                                        videoUrl={videoUrl}
                                        previewUrl={previewUrl}
                                        videoPath={videoPath}
                                        status={status}
                                        frameIdx={frameIdx}
                                        isProcessing={isProcessing}
                                        onStreamError={handleStreamError}
                                        onImportVideo={videoActions.importVideo}
                                        onStart={videoActions.start}
                                        onStop={videoActions.stop}
                                        onPause={videoActions.pause}
                                        onResume={videoActions.resume}
                                    />
                                </div>

                                {/* Event Feed */}
                                <EventFeed images={recentImages.slice(0, 10)} />
                            </>
                        )}

                        {activeTab === 'gallery' && (
                            <Gallery
                                images={allImages}
                                loading={galleryLoading}
                                onRefresh={refetchAllImages}
                                onClearAll={handleClearAll}
                            />
                        )}
                    </div>
                </main>
            </div>

            {/* Settings Modal */}
            {showSettings && (
                <SettingsPanel onClose={() => setShowSettings(false)} />
            )}
        </div>
    );
}

function App() {
    return (
        <ThemeProvider>
            <AppContent />
        </ThemeProvider>
    );
}

export default App;

