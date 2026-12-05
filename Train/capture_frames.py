import cv2
import os
import time


def capture_fire_frames(output_folder, class_name, num_frames=50):
    os.makedirs(output_folder, exist_ok=True)
    existing = len([f for f in os.listdir(output_folder) if f.endswith(".jpg")])
    print(f"Existing frames in {class_name}: {existing}")
    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        print("Cannot open webcam")
        return
    print(f"Capturing {num_frames} frames for {class_name}")
    print("Press SPACE to start capturing")
    print("Press Q to quit")
    capturing = False
    saved = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        display = frame.copy()
        if capturing:
            cv2.putText(display, f"Capturing {class_name}: {saved}/{num_frames}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        else:
            cv2.putText(display, f"Press SPACE to capture {class_name}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow(f"Capture - {class_name}", display)
        key = cv2.waitKey(1) & 0xFF
        if key == ord(" ") and not capturing:
            capturing = True
            print("Capturing started...")
        if capturing:
            filename = os.path.join(output_folder, f"webcam_{existing + saved:04d}.jpg")
            cv2.imwrite(filename, frame)
            saved += 1
            time.sleep(0.1)
            if saved >= num_frames:
                print(f"Done. Saved {saved} frames for {class_name}")
                break
        if key == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


# CHANGE ONLY HERE - uncomment ONE block at a time
# DELETE the # at the start of each line to uncomment

# ClassA - wood fire
#capture_fire_frames(output_folder=r"C:\Users\shanm\Desktop\fire_detection\video_frames\ClassA",class_name="ClassA",num_frames=50)

# ClassB - oil fire
#capture_fire_frames(output_folder=r"C:\Users\shanm\Desktop\fire_detection\video_frames\ClassB",class_name="ClassB",num_frames=50)

# ClassC - gas fire
#capture_fire_frames(output_folder=r"C:\Users\shanm\Desktop\fire_detection\video_frames\ClassC",class_name="ClassC",num_frames=75)

# ClassK - kitchen fire
capture_fire_frames(output_folder=r"C:\Users\shanm\Desktop\fire_detection\video_frames\ClassK",class_name="ClassK",num_frames=75)
