from ultralytics import YOLO

def main():
    model = YOLO(r'D:\Fire_detection_Project\fire_models\best_ncnn_model', task='classify')
    classes = {0: 'Class_A', 1: 'Class_B', 2: 'Class_C', 3: 'Class_K', 4: 'Non_fire'}

    results = model.predict(
        source=r'C:\Users\shanm\Desktop\fire_detection\test_images',
        imgsz=224,
        verbose=True
    )

    for result in results:
        probs = result.probs
        top1 = probs.top1
        top1conf = probs.top1conf.item()
        class_name = classes[top1]
        print(f"Predicted: {class_name} — Confidence: {top1conf:.2f}")

if __name__ == '__main__':
    main()