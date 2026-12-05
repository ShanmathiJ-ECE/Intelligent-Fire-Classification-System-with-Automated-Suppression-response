import os
import glob
import cv2
import time
import json
import serial
import threading
from ultralytics import YOLO
from flask import Flask, Response

# ── SETTINGS ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DET_MODEL = os.path.join(BASE_DIR, "det_ncnn_model")
CLS_MODEL = os.path.join(BASE_DIR, "cls_ncnn_model")
DET_CONF = 0.45
CAM_INDEX = 0
BAUD = 115200

det_model = YOLO(DET_MODEL, task="detect")
cls_model = YOLO(CLS_MODEL, task="classify")

cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_V4L2)
time.sleep(2)

# ── ESP32 SERIAL (USB) ───────────────────────────────────
esp_serial = None
uart_connected = False
ports = sorted(glob.glob('/dev/ttyUSB*') + glob.glob('/dev/ttyACM*'))
if ports:
    try:
        esp_serial = serial.Serial(ports[0], BAUD, timeout=1)
        uart_connected = True
        print("ESP32 connected on", ports[0])
    except Exception:
        print("ESP32 serial not connected")
else:
    print("ESP32 serial not connected")

sensor_data = {'voc': 0, 'pm25': 0, 'temp': 0.0, 'hum': 0.0}


def read_esp32():
    while uart_connected:
        try:
            line = esp_serial.readline().decode('utf-8', errors='ignore').strip()
            if '{' in line:
                data = json.loads(line[line.index('{'):])
                sensor_data.update(data)
        except Exception:
            pass


if uart_connected:
    threading.Thread(target=read_esp32, daemon=True).start()


def send_to_esp32(msg):
    if uart_connected:
        try:
            esp_serial.write((msg + '\n').encode())
        except Exception:
            pass


# ── WEB APP ──────────────────────────────────────────────
app = Flask(__name__)

CLASS_COLORS = {
    'Class_A': (0, 165, 255),
    'Class_B': (0, 0, 255),
    'Class_C': (255, 0, 0),
    'Class_K': (0, 255, 255),
    'Non_fire': (0, 255, 0)
}


def generate_frames():
    while True:
        ret, frame_bgr = cap.read()
        if not ret:
            continue

        det_results = det_model.predict(frame_bgr, conf=DET_CONF, verbose=False)
        fire_detected = False
        best_box = None
        best_conf = 0.0
        situation = "NON FIRE"
        fire_class = "Non_fire"

        for result in det_results:
            for box in result.boxes:
                conf = float(box.conf[0])
                cls = det_model.names[int(box.cls[0])]
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(frame_bgr, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(frame_bgr, f"{cls} {conf:.2f}",
                            (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                if conf > best_conf:
                    best_conf = conf
                    best_box = (x1, y1, x2, y2)
                    fire_detected = True

        if fire_detected and best_box:
            x1, y1, x2, y2 = best_box
            roi = frame_bgr[max(y1, 0):y2, max(x1, 0):x2]
            if roi.size > 0:
                cls_results = cls_model.predict(roi, verbose=False)
                for r in cls_results:
                    fire_class = cls_model.names[r.probs.top1]
                    cls_conf = r.probs.top1conf.item()
                    if fire_class != "Non_fire":
                        situation = fire_class
                    color = CLASS_COLORS.get(fire_class, (255, 255, 255))
                    cv2.putText(frame_bgr, f"Class: {fire_class} {cls_conf:.2f}",
                                (x1, y2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        # ESP32 firmware expects CLASS_A / CLASS_B / CLASS_C / CLASS_K / NO_FIRE
        if situation != "NON FIRE":
            send_to_esp32(situation.upper())
        else:
            send_to_esp32("NO_FIRE")

        color = (0, 0, 255) if situation != "NON FIRE" else (0, 255, 0)
        cv2.putText(frame_bgr, situation, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        sensor_text = (f"T:{sensor_data['temp']:.1f}C H:{sensor_data['hum']:.1f}% "
                       f"VOC:{sensor_data['voc']} PM25:{sensor_data['pm25']}")
        cv2.putText(frame_bgr, sensor_text, (10, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 2)

        ret, buffer = cv2.imencode('.jpg', frame_bgr)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


@app.route('/')
def index():
    return '''
    <html>
    <head>
        <title>Fire Detection</title>
        <style>
            body { background:#111; color:white; text-align:center; font-family:Arial; }
            img { width:640px; border:2px solid #333; }
        </style>
    </head>
    <body>
        <h2>NeuroFlare Fire Detection</h2>
        <img src="/video">
    </body>
    </html>
    '''


@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == '__main__':
    print("Starting NeuroFlare Fire Detection System")
    print("Open browser: http://[Pi-IP]:5000")
    app.run(host='0.0.0.0', port=5000)
