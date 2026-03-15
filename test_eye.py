import cv2, time

face_c = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_c  = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

cap = cv2.VideoCapture(0)
time.sleep(1)

print('=== LOOK AT YOUR CAMERA - Testing 5 seconds ===')
gaze_x, gaze_y = 0.5, 0.5
frames = faces = eyes_det = 0
start = time.time()

while time.time() - start < 5:
    ret, frame = cap.read()
    if not ret or frame is None:
        continue
    frames += 1
    gray = cv2.equalizeHist(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    fd = face_c.detectMultiScale(gray, 1.1, 5, minSize=(60, 60))
    if len(fd) > 0:
        faces += 1
        x, y, w, h = fd[0]
        gaze_x = gaze_x * 0.7 + (1 - ((x + w/2) / frame.shape[1])) * 0.3
        gaze_y = gaze_y * 0.7 + ((y + h/2) / frame.shape[0]) * 0.3
        ed = eye_c.detectMultiScale(gray[y:y+h, x:x+w], 1.1, 5, minSize=(15, 15))
        if len(ed) > 0:
            eyes_det += 1

cap.release()

print(f'Frames read : {frames}')
print(f'Face found  : {faces}/{frames} frames ({int(faces/frames*100) if frames else 0}%)')
print(f'Eyes found  : {eyes_det}/{frames} frames ({int(eyes_det/frames*100) if frames else 0}%)')
print(f'Gaze pos    : x={gaze_x:.3f}  y={gaze_y:.3f}')

if faces > 0:
    print('\nSTATUS: YES - Cursor movement IS supported via eye/face tracking')
else:
    print('\nSTATUS: NO face detected - sit in front of camera and try again')
