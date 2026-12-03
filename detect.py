
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

model.track(
    source="traffic.mp4",
    tracker="bytetrack.yaml",
    conf=0.35,
    classes=[2, 3, 5, 7],
    show=True,
    save=True
)

print("Vehicle detection and tracking completed!")
