
import json
import os

from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, send_file
from flask_cors import CORS

# Project Configuration


ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

from src.database import rows, row, connect

app = Flask(__name__)


CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173"
            ]
        }
    }
)

STATUS = ROOT / "outputs" / "pipeline_status.json"
PREVIEW = ROOT / "outputs" / "latest_frame.jpg"


# --------------------------------------------------
# Pipeline Status
# --------------------------------------------------

def get_status():
    try:
        data = json.loads(
            STATUS.read_text(encoding="utf-8")
        )

        updated_time = datetime.fromisoformat(
            data["updated_at"]
        )

        age = (
            datetime.now(timezone.utc) - updated_time
        ).total_seconds()

        data["running"] = (
            bool(data.get("running")) and age < 15
        )

        data["age_seconds"] = round(age, 1)

        return data

    except Exception:
        return {
            "running": False,
            "message": "Pipeline heartbeat not found"
        }


# --------------------------------------------------
# API Health Check
# --------------------------------------------------

@app.get("/api/health")
def health():
    try:
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

        return jsonify({
            "api": True,
            "database": True
        })

    except Exception as error:
        return jsonify({
            "api": True,
            "database": False,
            "error": str(error)
        }), 503


# --------------------------------------------------
# Dashboard Statistics
# --------------------------------------------------

@app.get("/api/stats")
def stats():
    try:
        total = row(
            """
            SELECT COUNT(*) AS total
            FROM vehicle_events
            """
        )["total"]

        directions_data = rows(
            """
            SELECT direction, COUNT(*) AS count
            FROM vehicle_events
            GROUP BY direction
            """
        )

        types = rows(
            """
            SELECT vehicle_type AS name,
                   COUNT(*) AS value
            FROM vehicle_events
            GROUP BY vehicle_type
            ORDER BY value DESC
            """
        )

        colors = rows(
            """
            SELECT vehicle_color AS name,
                   COUNT(*) AS value
            FROM vehicle_events
            GROUP BY vehicle_color
            ORDER BY value DESC
            """
        )

        direction_counts = {
            item["direction"]: item["count"]
            for item in directions_data
        }

        return jsonify({
            "total": total,
            "in_count": direction_counts.get("IN", 0),
            "out_count": direction_counts.get("OUT", 0),
            "types": types,
            "colors": colors
        })

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 503


# --------------------------------------------------
# Vehicle Events
# --------------------------------------------------

@app.get("/api/events")
def events():
    try:
        data = rows(
            """
            SELECT
                id,
                vehicle_id,
                vehicle_type,
                vehicle_color,
                direction,
                event_timestamp
            FROM vehicle_events
            ORDER BY event_timestamp DESC
            LIMIT 100
            """
        )

        for item in data:
            if item["event_timestamp"]:
                item["event_timestamp"] = (
                    item["event_timestamp"].isoformat()
                )

        return jsonify(data)

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 503


# --------------------------------------------------
# Colour Analytics
# --------------------------------------------------

@app.get("/api/analytics/colors")
def colors():
    return jsonify(
        rows(
            """
            SELECT
                vehicle_color AS name,
                COUNT(*) AS value
            FROM vehicle_events
            GROUP BY vehicle_color
            """
        )
    )


# --------------------------------------------------
# Direction Analytics
# --------------------------------------------------

@app.get("/api/analytics/directions")
def directions():
    return jsonify(
        rows(
            """
            SELECT
                direction AS name,
                COUNT(*) AS value
            FROM vehicle_events
            GROUP BY direction
            """
        )
    )


# --------------------------------------------------
# Pipeline Status API
# --------------------------------------------------

@app.get("/api/stream/status")
def stream_status():
    return jsonify(get_status())


# --------------------------------------------------
# Camera Preview API
# --------------------------------------------------

@app.get("/api/preview.jpg")
def preview():
    if not PREVIEW.exists():
        return jsonify({
            "error": "No preview yet"
        }), 404

    return send_file(
        PREVIEW,
        mimetype="image/jpeg",
        max_age=0
    )


# --------------------------------------------------
# Home API
# --------------------------------------------------

@app.get("/")
def home():
    return jsonify({
        "name": "Vehicle Analytics API",
        "endpoints": [
            "/api/health",
            "/api/stats",
            "/api/events"
        ]
    })


# --------------------------------------------------
# Run Flask Application
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        host=os.getenv("API_HOST", "127.0.0.1"),
        port=int(os.getenv("API_PORT", "5000")),
        debug=False
    )
