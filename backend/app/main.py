import os
# Fix for OpenMP runtime crash on Windows (common with Ultralytics/PyTorch)
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"  # Reduce thread contention

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.api.v1.router import api_router

app = FastAPI(title=settings.PROJECT_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

# Legacy Redirect for Frontend simplicity (dashboard expects /video_feed, /api/start at root/api)
# Mapping /api/start to /api/v1/start via prefix is handled, but frontend hardcoded paths.
# Let's adjust main.py to serve frontend expectations OR update frontend.
# Refactoring implies we should use versioned API.
# But to keep frontend simple for now, we can mount or alias.
# Frontend uses: /api/stats, /api/start, /video_feed, /api/images
# New structure: /api/v1/stats, /api/v1/start, /api/v1/feed, /api/v1/images

# We will update frontend/src/App.jsx in next step to point to /api/v1 and /api/v1/feed
# AND update electron/main.js to spawn correct module.

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
