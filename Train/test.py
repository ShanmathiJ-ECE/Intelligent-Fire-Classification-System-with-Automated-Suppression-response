from ultralytics import YOLO
import cv2

def main():
    # Load trained model
    model = YOLO(r'C:\Users\shanm\Desktop\fire_detection\runs\detect\fire_detection_v1-3\weights\best.pt')

    # Test on an image
    results = model.predict(
        source=r'C:\Users\shanm\Desktop\fire_detection\test_images',
        conf=0.45,
        save=True,
        show=False,
        line_width=2
    )

    for result in results:
        boxes = result.boxes
        for box in boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            name = result.names[cls]
            print(f"Detected: {name} — Confidence: {conf:.2f}")

if __name__ == '__main__':
    main()