import os
import shutil
from pathlib import Path

# Define your dataset paths here
datasets = [
    r'C:\Users\shanm\Desktop\fire_detection\dataset',  # original 8900 images
    r'C:\Users\shanm\Downloads\Smoke.v1i.yolov8',  # add your new dataset paths here
    r'C:\Users\shanm\Downloads\fire.v1i.yolov8',  # add more as needed
    r'C:\Users\shanm\Downloads\MINE-NON-FIRE.v1i.yolov8',  # add more as needed
    r'C:\Users\shanm\Downloads\fire-smoke.v1i.yolov8',
]


# Output merged dataset path
output = r'C:\Users\shanm\Desktop\fire_detection\merged_dataset'

# Create output folders
for split in ['train', 'valid', 'test']:
    os.makedirs(f'{output}/{split}/images', exist_ok=True)
    os.makedirs(f'{output}/{split}/labels', exist_ok=True)

# Merge all datasets
for idx, dataset_path in enumerate(datasets):
    for split in ['train', 'valid', 'test']:
        # Copy images
        img_src = Path(dataset_path) / split / 'images'
        img_dst = Path(output) / split / 'images'
        
        if img_src.exists():
            for img_file in img_src.iterdir():
                # Add dataset index to filename to avoid conflicts
                new_name = f"ds{idx}_{img_file.name}"
                shutil.copy2(img_file, img_dst / new_name)
        
        # Copy labels
        lbl_src = Path(dataset_path) / split / 'labels'
        lbl_dst = Path(output) / split / 'labels'
        
        if lbl_src.exists():
            for lbl_file in lbl_src.iterdir():
                new_name = f"ds{idx}_{lbl_file.name}"
                shutil.copy2(lbl_file, lbl_dst / new_name)

print("Datasets merged successfully")

# Count merged images
for split in ['train', 'valid', 'test']:
    count = len(list((Path(output) / split / 'images').iterdir()))
    print(f"{split}: {count} images")