const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const { spawn, exec } = require('child_process');
const http = require('http');

let pythonProcess = null;
const BACKEND_URL = 'http://127.0.0.1:8000';

// Health check to verify backend is ready
const waitForBackend = (maxRetries = 30) => {
    return new Promise((resolve) => {
        let retries = 0;
        const check = () => {
            const req = http.get(`${BACKEND_URL}/api/v1/stats`, (res) => {
                if (res.statusCode === 200) {
                    console.log('Backend is ready!');
                    resolve(true);
                } else {
                    retry();
                }
            });
            req.on('error', () => retry());
            req.setTimeout(1000, () => {
                req.destroy();
                retry();
            });
        };

        const retry = () => {
            retries++;
            if (retries < maxRetries) {
                setTimeout(check, 500);
            } else {
                console.error('Backend failed to start after max retries');
                resolve(false);
            }
        };

        // Initial delay to let backend start
        setTimeout(check, 2000);
    });
};

const createWindow = () => {
    const mainWindow = new BrowserWindow({
        width: 1280,
        height: 800,
        titleBarStyle: 'hidden',
        titleBarOverlay: {
            color: '#020617',
            symbolColor: '#ffffff',
            height: 30
        },
        webPreferences: {
            preload: path.join(__dirname, 'preload.js'),
            nodeIntegration: false,
            contextIsolation: true,
        },
    });

    const isDev = process.env.NODE_ENV === 'development';

    if (isDev) {
        mainWindow.loadURL('http://localhost:5173');
        mainWindow.webContents.openDevTools();
    } else {
        mainWindow.loadFile(path.join(__dirname, '../dist/index.html'));
    }
};

// Start Python Backend using batch script (fully isolated)
const startBackend = () => {
    const isDev = process.env.NODE_ENV === 'development';

    if (isDev) {
        const rootDir = path.join(__dirname, '../../');
        const batchScript = path.join(rootDir, 'start_backend.bat');

        console.log(`Starting backend via: ${batchScript}`);

        // Use cmd.exe to run batch script - ensures complete isolation
        pythonProcess = spawn('cmd.exe', ['/c', batchScript], {
            cwd: rootDir,
            detached: true,
            stdio: 'ignore',
            windowsHide: false  // Show console for debugging
        });

        pythonProcess.unref();

        pythonProcess.on('error', (err) => {
            console.error('Failed to start backend:', err);
        });
    }
};

// Stop backend process
const stopBackend = () => {
    // Kill all python processes running our backend
    exec('taskkill /F /IM python.exe /T', (err) => {
        if (err) console.log('Backend cleanup completed');
    });
};

// IPC Handlers
ipcMain.handle('dialog:openFile', async () => {
    const { canceled, filePaths } = await dialog.showOpenDialog({
        properties: ['openFile'],
        filters: [{ name: 'Videos', extensions: ['mp4', 'avi', 'mkv', 'mov'] }]
    });
    if (canceled) {
        return null;
    } else {
        return filePaths[0];
    }
});

// Window control handlers for custom title bar
ipcMain.handle('window:minimize', () => {
    const win = BrowserWindow.getFocusedWindow();
    if (win) win.minimize();
});

ipcMain.handle('window:maximize', () => {
    const win = BrowserWindow.getFocusedWindow();
    if (win) {
        if (win.isMaximized()) {
            win.unmaximize();
        } else {
            win.maximize();
        }
    }
});

ipcMain.handle('window:close', () => {
    const win = BrowserWindow.getFocusedWindow();
    if (win) win.close();
});

ipcMain.handle('window:isMaximized', () => {
    const win = BrowserWindow.getFocusedWindow();
    return win ? win.isMaximized() : false;
});

app.on('ready', async () => {
    startBackend();

    const backendReady = await waitForBackend();
    if (!backendReady) {
        console.warn('Backend may not be fully ready');
    }

    createWindow();
});

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        stopBackend();
        app.quit();
    }
});

app.on('before-quit', () => {
    stopBackend();
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createWindow();
    }
});
