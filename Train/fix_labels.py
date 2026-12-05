from pathlib import Path

smoke_dataset = r'C:\Users\shanm\Downloads\Smoke.v1i.yolov8'

for split in ['train', 'valid', 'test']:
    labels_path = Path(smoke_dataset) / split / 'labels'
    
    if not labels_path.exists():
        print(f"Skipping {split} - no labels folder")
        continue
    
    for label_file in labels_path.iterdir():
        if label_file.suffix == '.txt':
            lines = label_file.read_text().splitlines()
            new_lines = []
            for line in lines:
                if line.strip():
                    parts = line.split()
                    parts[0] = '2'
                    new_lines.append(' '.join(parts))
            label_file.write_text('\n'.join(new_lines))

print("Labels fixed successfully")