import os
from pathlib import Path
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
def val(k, d, typ=str):
    try: return typ(os.getenv(k, d))
    except (TypeError, ValueError): return typ(d)
VIDEO_SOURCE = val("VIDEO_SOURCE", "rtsp://localhost:8554/traffic")
MODEL_PATH = val("MODEL_PATH", "yolov8n.pt")
CONFIDENCE = val("CONFIDENCE", .35, float)
IMAGE_SIZE = val("IMAGE_SIZE", 640, int)
FRAME_SKIP = max(1, val("FRAME_SKIP", 2, int))
COUNT_LINE_POSITION = min(.95, max(.05, val("COUNT_LINE_POSITION", .75, float)))
PREVIEW_PATH = ROOT / "outputs" / "latest_frame.jpg"
HEARTBEAT_PATH = ROOT / "outputs" / "pipeline_status.json"
DB_CONFIG = dict(host=val("DB_HOST","localhost"), port=val("DB_PORT",5432,int),
 dbname=val("DB_NAME","vehicle_analytics"), user=val("DB_USER","ds_writer"),
 password=val("DB_PASSWORD",""), connect_timeout=4)
(ROOT/"outputs").mkdir(exist_ok=True)
(ROOT/"logs").mkdir(exist_ok=True)
