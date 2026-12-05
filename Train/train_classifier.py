from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO(r"D:\Fire_detection_Project\fire_models\classification_best.pt")

    model.train(
        data     = r"C:\Users\shanm\Desktop\fire_detection\video_frames",
        epochs   = 75,
        imgsz    = 224,
        batch    = 16,
        lr0      = 0.001,
        patience = 10,
        workers  = 0,
        name     = "fire_classifier_v2",
        hsv_h    = 0.02,
        hsv_s    = 0.5,
        hsv_v    = 0.4,
        fliplr   = 0.5,
    )