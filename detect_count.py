
from ultralytics import YOLO
import cv2

model = YOLO("yolo11n.pt")

cap = cv2.VideoCapture("traffic.mp4")

height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
line_y = int(height * 0.75)

previous_positions = {}
counted_ids = set()
in_count = 0
out_count = 0

for result in model.track(
    source="traffic.mp4",
    tracker="bytetrack.yaml",
    conf=0.35,
    classes=[2, 3, 5, 7],
    stream=True,
    persist=True,
    imgsz=640,
    vid_stride=2,
):
    frame = result.orig_img
    cv2.line(frame, (0, line_y), (width, line_y), (0, 255, 255), 3)

    if result.boxes.id is not None:
        boxes = result.boxes.xyxy.cpu().numpy()
        ids = result.boxes.id.int().cpu().tolist()

        for box, track_id in zip(boxes, ids):
            x1, y1, x2, y2 = map(int, box)
            center_y = (y1 + y2) // 2

            if track_id in previous_positions:
                old_y = previous_positions[track_id]

                if track_id not in counted_ids:
                    if old_y < line_y and center_y >= line_y:
                        in_count += 1
                        counted_ids.add(track_id)
                    elif old_y > line_y and center_y <= line_y:
                        out_count += 1
                        counted_ids.add(track_id)

            previous_positions[track_id] = center_y

    cv2.putText(frame, f"IN: {in_count}  OUT: {out_count}",
                (30, 60), cv2.FONT_HERSHEY_SIMPLEX,
                1.5, (0, 255, 0), 3)

    display_frame = cv2.resize(frame, (1280, 720))
    cv2.imshow("Vehicle Analytics", display_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("IN:", in_count, "OUT:", out_count)
