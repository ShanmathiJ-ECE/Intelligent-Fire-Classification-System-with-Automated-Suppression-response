# NeuroFlare

### Intelligent Fire Classification System with Automated Suppression Response

An Edge AI-based fire detection and classification prototype integrating computer vision, embedded systems, environmental sensing and real-time monitoring.

## Project Overview

NeuroFlare is designed to detect fire, identify its category and support class-specific fire suppression responses using a Raspberry Pi and ESP32.

The system employs a two-stage YOLOv8 architecture for fire detection and classification, with NCNN-optimized models for edge inference.

## Problem Statement

Conventional fire detection systems primarily rely on smoke and temperature thresholds. These systems may struggle to distinguish different fire categories, making it difficult to select an appropriate suppression response.

NeuroFlare addresses this challenge through vision-based fire classification and environmental monitoring.

## Key Features

- Real-time fire detection using YOLOv8.
- Fire classification into Class A, B, C and K.
- NCNN-optimized edge inference.
- Environmental monitoring using ESP32.
- UART-based serial communication.
- Flask-based live video monitoring.
- Class-specific suppression control architecture.

## System Architecture

```text
USB Camera
    |
Raspberry Pi
    |
YOLOv8 Fire Detection
    |
YOLOv8 Fire Classification
    |
Fire Class Prediction
    |
Serial Communication
    |
ESP32
    |
Relay-Based Suppression Interface
```

Environmental sensor readings are transmitted from the ESP32 to the Raspberry Pi for monitoring.

## Hardware Components

| Component | Function |
|---|---|
| Raspberry Pi | Edge AI processing |
| ESP32 | Sensor acquisition and actuator interface |
| USB Camera | Real-time image acquisition |
| BME688 | Environmental monitoring |
| PMS5003 | Particulate matter measurement |
| Relay Module | Suppression actuator interface |
| Buzzer | Audible alert |

## Technology Stack

| Category | Technology |
|---|---|
| Programming | Python, Embedded C/C++ |
| Deep Learning | YOLOv8, Ultralytics |
| Edge Inference | NCNN |
| Computer Vision | OpenCV |
| Microcontroller | ESP32 |
| Communication | UART, I2C |
| Web Interface | Flask |
| Development | Arduino IDE |

## Working Principle

1. The USB camera captures real-time video frames.
2. The detection model identifies potential fire regions.
3. Detected regions are cropped and passed to the classification model.
4. The classifier predicts the fire category.
5. The ESP32 acquires environmental sensor measurements.
6. Sensor readings are transmitted to the Raspberry Pi through serial communication.
7. Fire predictions and environmental measurements are displayed through the monitoring interface.
8. The suppression interface is designed to support class-specific actuator control.

## Model Performance

### Fire Detection Model

![Detection Results](Docs/detect/detect/fire_detection_v2_resume/results.png)

[View Detection Training Metrics](Docs/detect/detect/fire_detection_v2_resume/results.csv)

### Fire Classification Model

![Classification Results](Docs/classify/fire_classifier_v2-3/results.png)

[View Classification Training Metrics](Docs/classify/fire_classifier_v2-3/results.csv)

## Repository Structure

```text
NeuroFlare/
├── pi/                 # Raspberry Pi application
├── esp32/              # ESP32 firmware
├── train/              # Model training scripts
├── Models/             # Trained models
├── Docs/               # Documentation and results
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

## Installation

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

Connect the camera and ESP32 to the Raspberry Pi.

Configure the model paths and serial communication settings before running the application.

```bash
python Pi/neuroflare.py
```

## Current Limitations

- Performance depends on training dataset quality and environmental conditions.
- Complete bidirectional communication and automated suppression require further validation.
- Real-world fire classification requires additional testing.
- The system is a prototype and is not certified for safety-critical deployment.

## Future Enhancements

- Complete bidirectional serial communication.
- Improve fire classification dataset diversity.
- Further optimize edge inference latency.
- Implement wireless monitoring.
- Validate closed-loop suppression control.

## Skills Demonstrated

- Embedded Systems Development
- Edge AI Deployment
- Sensor Interfacing
- Serial Communication
- Computer Vision
- Deep Learning Model Training
- Hardware-Software Integration
- Real-Time Monitoring

## Disclaimer

NeuroFlare is an engineering prototype developed for educational and experimental purposes. It is not a replacement for certified fire detection and suppression systems.