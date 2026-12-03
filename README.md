# VANTA Traffic Intelligence — Vehicle Analytics

CPU-compatible demo using MediaMTX RTSP, Ultralytics YOLO, ByteTrack, OpenCV, PostgreSQL, Flask and React.

**Scope note:** This Windows implementation uses YOLO + ByteTrack on CPU. It is not NVIDIA DeepStream. The laptop described has no NVIDIA GPU.

## Architecture
Video/Camera -> FFmpeg -> MediaMTX RTSP -> YOLO -> ByteTrack -> Line Crossing + Colour Estimate -> PostgreSQL -> Flask API -> React dashboard.

## Setup
1. Extract to `D:\Vehicle-Analytics-System` or copy files into your existing project. Back up existing scripts first.
2. Activate existing environment: `\.\venv\Scripts\Activate.ps1`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and set `DB_PASSWORD`.
5. Ensure PostgreSQL database `vehicle_analytics` exists. Existing `vehicle_events` table is retained; pipeline creates it only if missing.

## Run in separate PowerShell terminals
1. Start your existing MediaMTX and FFmpeg publisher. Example:
   `ffmpeg -re -stream_loop -1 -i traffic.mp4 -c copy -f rtsp -rtsp_transport tcp rtsp://localhost:8554/traffic`
2. Detection: `python run_pipeline.py`
3. Backend: `python -m backend.app`
4. Frontend: `cd frontend`, then `npm install`, then `npm run dev`
5. Open `http://localhost:5173`.

## APIs
`/api/health`, `/api/stats`, `/api/events`, `/api/analytics/colors`, `/api/analytics/directions`, `/api/stream/status`, `/api/preview.jpg`.

## Limitations
- A track is counted once per pipeline run when its centre crosses the horizontal line.
- IN means above-to-below; OUT means below-to-above.
- Colour is a broad HSV estimate, not a trained classifier.
- FRAME_SKIP=2 improves CPU responsiveness but may miss fast crossings; set it to 1 if needed.
- Dashboard polls every 5 seconds. Preview is a refreshed annotated JPEG, not a continuous video stream.
- Do not commit `.env` or real credentials.
