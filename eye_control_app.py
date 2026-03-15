from flask import Flask, render_template, send_from_directory
from flask_socketio import SocketIO, emit
import cv2
import numpy as np
import os

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.static_folder, filename)

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

cap = cv2.VideoCapture(0)
prev_eyes_detected = True
blink_counter = 0

@app.route('/funny.jpeg')
def funny_img():
    return send_from_directory(os.path.dirname(__file__), 'funny.jpeg')

@app.route('/funny1.jpeg')
def funny1_img():
    return send_from_directory(os.path.dirname(__file__), 'funny1.jpeg')

@app.route('/flower.webp')
def flower_img():
    return send_from_directory(os.path.dirname(__file__), 'flower.webp')

@app.route('/animal.avif')
def animal_img():
    return send_from_directory(os.path.dirname(__file__), 'animal.avif')

@app.route('/dog.jpg')
def dog_img():
    return send_from_directory(os.path.dirname(__file__), 'dog.jpg')

@app.route('/cat.jpg')
def cat_img():
    return send_from_directory(os.path.dirname(__file__), 'cat.jpg')

@app.route('/elephant.jpg')
def elephant_img():
    return send_from_directory(os.path.dirname(__file__), 'elephant.jpg')

@app.route('/lion.jpg')
def lion_img():
    return send_from_directory(os.path.dirname(__file__), 'lion.jpg')

@app.route('/pandas.jpg')
def pandas_img():
    return send_from_directory(os.path.dirname(__file__), 'pandas.jpg')

@app.route('/plant.png')
def plant_img():
    return send_from_directory(os.path.dirname(__file__), 'plant.png')

@app.route('/rose.jpg')
def rose_img():
    return send_from_directory(os.path.dirname(__file__), 'red-rose-flower-658687.jpg')

@app.route('/sunflower.jpg')
def sunflower_img():
    return send_from_directory(os.path.dirname(__file__), 'sun-flower.jpg')

@app.route('/tulip.jpg')
def tulip_img():
    return send_from_directory(os.path.dirname(__file__), 'tulip.jpg')

@app.route('/lotus.jpg')
def lotus_img():
    return send_from_directory(os.path.dirname(__file__), 'lotus.jpg')

@app.route('/birds.avif')
def birds_img():
    return send_from_directory(os.path.dirname(__file__), 'birds.avif')

@app.route('/parrot.jpg')
def parrot_img():
    return send_from_directory(os.path.dirname(__file__), 'parrot.jpg')

@app.route('/peock.jpg')
def peock_img():
    return send_from_directory(os.path.dirname(__file__), 'peock.jpg')

@app.route('/Eagle.jpg')
def eagle_img():
    return send_from_directory(os.path.dirname(__file__), 'Eagle.jpg')

@app.route('/cute-hummingbird.avif')
def hummingbird_img():
    return send_from_directory(os.path.dirname(__file__), 'cute-hummingbird.avif')

@app.route('/pink-flamingo.jpeg')
def flamingo_img():
    return send_from_directory(os.path.dirname(__file__), 'pink-flamingo.jpeg')

@app.route('/')
def index():
    return render_template('eye_control.html')

def track_eyes():
    global prev_eyes_detected, blink_counter
    
    # Simulate eye movement with random values for demo
    import random
    import time
    
    print("⚠️ WARNING: Real eye pupil tracking requires specialized hardware!")
    print("This demo simulates cursor movement for demonstration purposes.")
    
    gaze_x, gaze_y = 0.5, 0.5
    
    while True:
        ret, frame = cap.read()
        if not ret:
            socketio.sleep(0.1)
            continue
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) > 0:
            x, y, w, h = faces[0]
            
            # Use face position for cursor control (INVERTED for natural movement)
            face_center_x = 1 - ((x + w/2) / frame.shape[1])  # Flip horizontally
            face_center_y = (y + h/2) / frame.shape[0]
            
            # Smooth movement
            gaze_x = gaze_x * 0.7 + face_center_x * 0.3
            gaze_y = gaze_y * 0.7 + face_center_y * 0.3
            
            roi_gray = gray[y:y+h, x:x+w]
            eyes = eye_cascade.detectMultiScale(roi_gray, 1.1, 5)
            eyes_detected = len(eyes) > 0
            
            # Blink detection
            if prev_eyes_detected and not eyes_detected:
                blink_counter += 1
                socketio.emit('blink', {'count': blink_counter})
            
            prev_eyes_detected = eyes_detected
            socketio.emit('gaze', {'x': gaze_x, 'y': gaze_y})
        
        socketio.sleep(0.03)

@socketio.on('connect')
def handle_connect():
    print('Client connected')

if __name__ == '__main__':
    socketio.start_background_task(track_eyes)
    socketio.run(app, host="0.0.0.0", port=5001, debug=False, allow_unsafe_werkzeug=True)
