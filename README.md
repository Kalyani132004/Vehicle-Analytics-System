:::writing{variant="document" id="63821"}
# VANTA – Vehicle Analytics System

**Real-Time Traffic Monitoring and Vehicle Analytics Dashboard**

VANTA is a real-time vehicle analytics system designed to monitor traffic videos, detect and track vehicles, count vehicle movements, and display traffic statistics through a web-based dashboard.

The system processes an RTSP video stream, detects vehicles using YOLO, tracks them using ByteTrack, and stores vehicle events in PostgreSQL. A React dashboard displays live monitoring information, vehicle counts, system health, and event logs.

## Key Features

- Real-time vehicle detection using YOLO
- Multi-object tracking using ByteTrack
- Vehicle IN and OUT counting using a virtual counting line
- RTSP video streaming using MediaMTX and FFmpeg
- PostgreSQL database integration for storing vehicle events
- Flask REST API for dashboard communication
- React-based traffic monitoring dashboard
- Live system health and stream status monitoring
- Vehicle event logs and analytics
- Support for changing the input traffic video

## Technology Stack

| Component | Technology |
|---|---|
| Object Detection | Ultralytics YOLO |
| Object Tracking | ByteTrack |
| Video Processing | OpenCV |
| Video Streaming | FFmpeg, MediaMTX, RTSP |
| Backend | Python, Flask |
| Database | PostgreSQL |
| Frontend | React.js, Vite |
| Charts | Recharts |
| Icons | Lucide React |

## System Architecture

```text
Traffic Video
     |
     v
   FFmpeg
     |
     v
  MediaMTX
  RTSP Server
     |
     v
 YOLO Detection
     |
     v
 ByteTrack Tracking
     |
     v
 Vehicle Counting
     |
     v
 PostgreSQL Database
     |
     v
 Flask REST API
     |
     v
 React Dashboard
```

## Prerequisites

Install the following software before running the project.

### 1. Python

- Install Python 3.10 or a compatible version supported by the project's dependencies.
- Verify installation:

```powershell
python --version
pip --version
```

### 2. PostgreSQL

1. Download PostgreSQL from https://www.postgresql.org/download/
2. Install PostgreSQL and pgAdmin 4.
3. Remember the PostgreSQL username and password configured during installation.
4. Open pgAdmin and create a database named:

```sql
CREATE DATABASE vehicle_analytics;
```

5. Configure database connection details in the `.env` file.

### 3. Node.js and npm

1. Download the LTS version from https://nodejs.org/
2. Install Node.js.
3. Verify installation:

```powershell
node --version
npm --version
```

### 4. FFmpeg

1. Download an FFmpeg Windows build from https://ffmpeg.org/download.html
2. Extract the downloaded archive.
3. Locate `ffmpeg.exe` inside the `bin` directory.
4. Configure its path in the FFmpeg execution command.

### 5. MediaMTX

1. Download MediaMTX from https://github.com/bluenviron/mediamtx/releases
2. Extract the archive.
3. Locate `mediamtx.exe`.
4. MediaMTX will receive the RTSP stream from FFmpeg.

### 6. NVIDIA DeepStream (Optional)

DeepStream is NVIDIA's SDK for GPU-accelerated video analytics.

For a DeepStream-based NVIDIA deployment:

- Use a supported Linux environment, such as a compatible Ubuntu release.
- Install compatible NVIDIA GPU drivers.
- Install the CUDA and TensorRT versions supported by the selected DeepStream release.
- Install the matching NVIDIA DeepStream SDK.
- Follow the official installation guide: https://docs.nvidia.com/metropolis/deepstream/dev-guide/

**Important:** The currently tested project pipeline uses Ultralytics YOLO, ByteTrack, OpenCV, FFmpeg, and MediaMTX. DeepStream is not part of the current execution path. It is an optional deployment direction for compatible NVIDIA GPU systems.

## Project Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/YOUR_USERNAME/Vehicle-Analytics-System.git
cd Vehicle-Analytics-System
```

### 2. Create a Python Virtual Environment

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\activate
```

### 3. Install Python Dependencies

```powershell
pip install -r requirements.txt
```

If the repository does not contain a `requirements.txt`, create one from the working environment before sharing the project:

```powershell
pip freeze > requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Example configuration:

```env
MODEL_PATH=yolo11n.pt
VIDEO_SOURCE=rtsp://127.0.0.1:8554/traffic

DB_HOST=localhost
DB_PORT=5432
DB_NAME=vehicle_analytics
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

Replace the database username and password with your local PostgreSQL credentials.

**Security:** Never commit `.env`, database passwords, API keys, or other secrets to GitHub.

### 5. Install Frontend Dependencies

```powershell
cd frontend
npm install
```

## Running the Project

Run each component in a separate PowerShell terminal. Keep all required terminals running while using the dashboard.

### Terminal 1 – Start MediaMTX

```powershell
cd D:\Vehicle-Analytics-System\mediamtx
.\mediamtx.exe
```

MediaMTX starts the RTSP server.

### Terminal 2 – Start FFmpeg Video Streaming

For the default `traffic.mp4` video:

```powershell
& "D:\Vehicle-Analytics-System\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe" -re -stream_loop -1 -i "D:\Vehicle-Analytics-System\traffic.mp4" -vf "scale=1280:720,fps=15" -an -c:v libx264 -preset ultrafast -tune zerolatency -pix_fmt yuv420p -f rtsp -rtsp_transport tcp rtsp://127.0.0.1:8554/traffic
```

This command:
- Reads the traffic video.
- Loops the video continuously.
- Resizes the video to 1280 × 720.
- Streams it to the RTSP endpoint.

### Terminal 3 – Start the Vehicle Detection Pipeline

```powershell
cd D:\Vehicle-Analytics-System
.\venv\Scripts\activate
python run_pipeline.py
```

The pipeline reads the RTSP stream, performs vehicle detection and tracking, and processes vehicle movement events.

### Terminal 4 – Start the Flask Backend

```powershell
cd D:\Vehicle-Analytics-System
.\venv\Scripts\activate
python -m backend.app
```

The Flask backend provides REST API endpoints for dashboard data.

### Terminal 5 – Start the React Dashboard

```powershell
cd D:\Vehicle-Analytics-System\frontend
npm run dev
```

Open the dashboard in your browser:

http://localhost:5173

## Pipeline Configuration

The pipeline can be configured through the `.env` file and the relevant project configuration.

| Setting | Description |
|---|---|
| `MODEL_PATH` | YOLO model weights path |
| `VIDEO_SOURCE` | RTSP video input URL |
| `DB_HOST` | PostgreSQL server host |
| `DB_PORT` | PostgreSQL port |
| `DB_NAME` | Database name |
| `DB_USER` | Database username |
| `DB_PASSWORD` | Database password |

### Changing the Input Video

1. Copy the new video into the project root directory.
2. Stop the existing FFmpeg process using `Ctrl + C`.
3. Replace `traffic.mp4` in the FFmpeg command with the new video filename.
4. Start FFmpeg again.
5. Restart the Python pipeline to reset tracking state for the new video.

The Flask backend and frontend can remain running if their connections are healthy.

Previously stored database events are not automatically deleted when changing videos.

## Backend API Endpoints

| Endpoint | Description |
|---|---|
| `/api/health` | Backend and database health |
| `/api/stats` | Vehicle statistics |
| `/api/events` | Recent vehicle events |
| `/api/analytics/colors` | Vehicle color analytics |
| `/api/analytics/directions` | IN/OUT direction analytics |
| `/api/stream/status` | Pipeline and stream status |
| `/api/preview.jpg` | Latest processed frame |

## Database

The project uses PostgreSQL to persist vehicle analytics and event information.

You can inspect the database using pgAdmin 4:

1. Open pgAdmin 4.
2. Connect to your PostgreSQL server.
3. Open `Databases → vehicle_analytics`.
4. Expand `Schemas → public → Tables`.
5. Right-click a table and select `View/Edit Data → All Rows`.


## Troubleshooting

**Dashboard shows Failed to fetch**
- Confirm that the Flask backend is running.
- Check that the frontend API URL points to the correct backend.
- Verify that CORS allows the frontend origin.

**RTSP stream is unavailable**
- Confirm that MediaMTX is running.
- Confirm that FFmpeg is publishing to `rtsp://127.0.0.1:8554/traffic`.
- Verify that `VIDEO_SOURCE` matches the RTSP endpoint.

**PostgreSQL connection error**
- Confirm that PostgreSQL is running.
- Check database name, port, username, and password in `.env`.
- Confirm that the database exists and the configured user has the required permissions.

**Vehicle detection is slow**
- CPU-based inference may be slower than GPU inference.
- Use a smaller YOLO model and an appropriate video resolution.
- A compatible NVIDIA GPU can be considered for accelerated deployment.


:::
