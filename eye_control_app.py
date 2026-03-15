from flask import Flask, render_template, send_from_directory
from flask_socketio import SocketIO, emit
import cv2
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, 'static'))
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.static_folder, filename)

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

class EyeState:
    prev_eyes_detected = True
    blink_counter = 0

def open_camera():
    for index in range(3):  # try camera index 0, 1, 2
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)  # CAP_DSHOW = faster on Windows
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS, 30)
            print(f'✅ Camera opened on index {index}')
            return cap
    print('❌ No camera found')
    return None

@app.route('/funny.jpeg')
def funny_img():
    return send_from_directory(BASE_DIR, 'funny.jpeg')

@app.route('/funny1.jpeg')
def funny1_img():
    return send_from_directory(BASE_DIR, 'funny1.jpeg')

@app.route('/flower.webp')
def flower_img():
    return send_from_directory(BASE_DIR, 'flower.webp')

@app.route('/animal.avif')
def animal_img():
    return send_from_directory(BASE_DIR, 'animal.avif')

@app.route('/dog.jpg')
def dog_img():
    return send_from_directory(BASE_DIR, 'dog.jpg')

@app.route('/cat.jpg')
def cat_img():
    return send_from_directory(BASE_DIR, 'cat.jpg')

@app.route('/elephant.jpg')
def elephant_img():
    return send_from_directory(BASE_DIR, 'elephant.jpg')

@app.route('/lion.jpg')
def lion_img():
    return send_from_directory(BASE_DIR, 'lion.jpg')

@app.route('/pandas.jpg')
def pandas_img():
    return send_from_directory(BASE_DIR, 'pandas.jpg')

@app.route('/plant.png')
def plant_img():
    return send_from_directory(BASE_DIR, 'plant.png')

@app.route('/mogra.jpg')
def mogra_img():
    return send_from_directory(BASE_DIR, 'mogra.jpg')

@app.route('/rose.jpg')
def rose_img():
    return send_from_directory(BASE_DIR, 'rose.jpg')

@app.route('/sunflower.jpg')
def sunflower_img():
    return send_from_directory(BASE_DIR, 'sunflower.jpg')

@app.route('/tulip.jpg')
def tulip_img():
    return send_from_directory(BASE_DIR, 'tulip.jpg')

@app.route('/lotus.jpg')
def lotus_img():
    return send_from_directory(BASE_DIR, 'lotus.jpg')

@app.route('/birds.avif')
def birds_img():
    return send_from_directory(BASE_DIR, 'birds.avif')

@app.route('/parrot.jpg')
def parrot_img():
    return send_from_directory(BASE_DIR, 'parrot.jpg')

@app.route('/peock.jpg')
def peock_img():
    return send_from_directory(BASE_DIR, 'peock.jpg')

@app.route('/Eagle.jpg')
def eagle_img():
    return send_from_directory(BASE_DIR, 'Eagle.jpg')

@app.route('/cute-hummingbird.avif')
def hummingbird_img():
    return send_from_directory(BASE_DIR, 'cute-hummingbird.avif')

@app.route('/pink-flamingo.jpeg')
def flamingo_img():
    return send_from_directory(BASE_DIR, 'pink-flamingo.jpeg')

@app.route('/')
def index():
    return render_template('eye_control.html')

def track_eyes():
    print('👁️ Starting eye tracking...')
    gaze_x, gaze_y = 0.5, 0.5
    cap = open_camera()

    while True:
        # Reconnect if camera lost
        if cap is None or not cap.isOpened():
            print('🔄 Reconnecting camera...')
            if cap is not None:
                cap.release()
            socketio.sleep(2)
            cap = open_camera()
            continue

        ret, frame = cap.read()
        if not ret or frame is None:
            print('⚠️ Failed to read frame, retrying...')
            socketio.sleep(0.1)
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)  # improve detection in low light
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))

        if len(faces) > 0:
            x, y, w, h = faces[0]

            face_center_x = 1 - ((x + w / 2) / frame.shape[1])
            face_center_y = (y + h / 2) / frame.shape[0]

            gaze_x = gaze_x * 0.7 + face_center_x * 0.3
            gaze_y = gaze_y * 0.7 + face_center_y * 0.3

            roi_gray = gray[y:y+h, x:x+w]
            eyes = eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=5, minSize=(20, 20))
            eyes_detected = len(eyes) > 0

            if EyeState.prev_eyes_detected and not eyes_detected:
                EyeState.blink_counter += 1
                socketio.emit('blink', {'count': EyeState.blink_counter})

            EyeState.prev_eyes_detected = eyes_detected
            socketio.emit('gaze', {'x': float(gaze_x), 'y': float(gaze_y)})

        socketio.sleep(0.03)

    if cap is not None:
        cap.release()

@socketio.on('connect')
def handle_connect():
    print('Client connected')

if __name__ == '__main__':
    socketio.start_background_task(track_eyes)
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    socketio.run(app, host="0.0.0.0", port=5001, debug=debug_mode, allow_unsafe_werkzeug=True)
