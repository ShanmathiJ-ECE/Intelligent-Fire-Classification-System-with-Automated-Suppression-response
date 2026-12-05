from ultralytics import YOLO

def main():
    # Resume from last checkpoint
    model = YOLO(r'C:\Users\shanm\Desktop\fire_detection\runs\detect\fire_detection_v2\weights\last.pt')

    # Continue training on merged dataset
    results = model.train(
        data=r'C:\Users\shanm\Desktop\fire_detection\merged_dataset\data.yaml',
        epochs=50,
        imgsz=640,
        batch=16,
        name='fire_detection_v2_resume',
        device=0,
        workers=0,
        patience=15,
        save=True,
        plots=True
    )

    print("Phase 2 resume training complete")

if __name__ == '__main__':
    main()