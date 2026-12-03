import cv2
import time
from ultralytics import YOLO


# RTSP stream
RTSP_URL = "rtsp://localhost:8554/traffic"

# Vehicle classes from COCO dataset
VEHICLE_CLASSES = [2, 3, 5, 7]

# Configure OpenCV for limited CPU usage
cv2.setNumThreads(2)


def vehicle_detection():

    # Load YOLO model
    print("Loading YOLO model...")

    model = YOLO("yolo11n.pt")

    print("YOLO model loaded successfully")

    # Connect to RTSP stream
    cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

    if not cap.isOpened():
        print("Error: Unable to connect to RTSP stream")
        return

    print("Connected to RTSP stream")

    frame_count = 0
    start_time = time.time()

    while True:

        # Read frame
        ret, frame = cap.read()

        if not ret:
            print("Unable to read frame")
            break

        # Resize frame
        frame = cv2.resize(frame, (640, 480))

        # Run YOLO inference
        inference_start = time.perf_counter()

        results = model.predict(
            frame,
            imgsz=416,
            conf=0.35,
            classes=VEHICLE_CLASSES,
            device="cpu",
            verbose=False
        )

        inference_time = time.perf_counter() - inference_start

        # Process detection results
        for result in results:

            for box in result.boxes:

                # Bounding box coordinates
                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                # Class ID
                class_id = int(box.cls[0])

                # Confidence score
                confidence = float(box.conf[0])

                # Vehicle name
                vehicle_name = model.names[class_id]

                # Draw bounding box
                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                # Display vehicle information
                label = f"{vehicle_name} {confidence:.2f}"

                cv2.putText(
                    frame,
                    label,
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

        # Calculate application FPS
        frame_count += 1

        elapsed_time = time.time() - start_time

        if elapsed_time >= 1:

            fps = frame_count / elapsed_time

            print(
                f"FPS: {fps:.2f} | "
                f"Inference: {inference_time * 1000:.2f} ms"
            )

            frame_count = 0
            start_time = time.time()

        # Display video
        cv2.imshow(
            "Real-Time Vehicle Detection",
            frame
        )

        # Press Q to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release resources
    cap.release()

    cv2.destroyAllWindows()

    print("Vehicle detection stopped")


if __name__ == "__main__":
    vehicle_detection()