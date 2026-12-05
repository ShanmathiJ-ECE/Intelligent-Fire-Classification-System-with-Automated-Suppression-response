import cv2
import os

def extract_frames(video_folder, output_folder, every_n_frames=10):
    os.makedirs(output_folder, exist_ok=True)
    saved_total = 0
    
    for video_file in os.listdir(video_folder):
        if not video_file.endswith(('.mp4', '.avi', '.mov', '.mkv')):
            continue
        
        video_path = os.path.join(video_folder, video_file)
        cap = cv2.VideoCapture(video_path)
        count = 0
        saved = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if count % every_n_frames == 0:
                filename = f"{video_file[:-4]}_frame_{saved:04d}.jpg"
                cv2.imwrite(os.path.join(output_folder, filename), frame)
                saved += 1
            count += 1
        
        cap.release()
        print(f"{video_file} — {saved} frames extracted")
        saved_total += saved
    
    print(f"Total frames saved to {output_folder}: {saved_total}")

# Extract frames for all 4 classes
extract_frames(
    r'E:\CLASS_VID\class_A_videos',
    r'C:\Users\shanm\Desktop\fire_detection\video_frames\ClassA'
)

extract_frames(
    r'E:\CLASS_VID\class_B_videos',
    r'C:\Users\shanm\Desktop\fire_detection\video_frames\ClassB'
)

extract_frames(
    r'E:\CLASS_VID\class_C_videos',
    r'C:\Users\shanm\Desktop\fire_detection\video_frames\ClassC'
)

extract_frames(
    r'E:\CLASS_VID\class_K_videos',
    r'C:\Users\shanm\Desktop\fire_detection\video_frames\ClassK'
)

print("All frames extracted successfully")