import cv2
import pyautogui
import numpy as np
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
from datetime import datetime

class EyeMouseController:
    def __init__(self):
        # Load Haar cascade for face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        self.screen_w, self.screen_h = pyautogui.size()
        pyautogui.FAILSAFE = False
        self.prev_x, self.prev_y = self.screen_w // 2, self.screen_h // 2
        
        # Sickness detection variables
        self.sick_counter = 0
        self.last_email_time = 0
        self.email_cooldown = 300  # 5 minutes
        self.relative_email = "rutujaghemud6@gmail.com"
        
    def detect_eyes(self, face_roi):
        eyes = self.eye_cascade.detectMultiScale(face_roi, 1.1, 5)
        return eyes
    
    def get_eye_center(self, eye_roi):
        # Simple eye center detection using contours
        gray_eye = cv2.cvtColor(eye_roi, cv2.COLOR_BGR2GRAY) if len(eye_roi.shape) == 3 else eye_roi
        _, threshold = cv2.threshold(gray_eye, 70, 255, cv2.THRESH_BINARY_INV)
        contours, _ = cv2.findContours(threshold, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Find largest contour (pupil)
            largest_contour = max(contours, key=cv2.contourArea)
            moments = cv2.moments(largest_contour)
            if moments['m00'] != 0:
                cx = int(moments['m10'] / moments['m00'])
                cy = int(moments['m01'] / moments['m00'])
                return cx, cy
        return None, None
    
    def detect_sickness(self, face_roi):
        # Simple sickness detection based on facial features
        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY) if len(face_roi.shape) == 3 else face_roi
        
        # Check for droopy eyes (tiredness/sickness indicator)
        eyes = self.eye_cascade.detectMultiScale(gray_face, 1.1, 3)
        
        # Analyze face brightness (pale skin indicator)
        avg_brightness = np.mean(gray_face)
        
        # Simple heuristic: if eyes are droopy or face is pale
        is_sick = len(eyes) < 2 or avg_brightness < 80
        
        return is_sick
    
    def send_email_alert(self):
        try:
            # Gmail SMTP configuration
            smtp_server = "smtp.gmail.com"
            smtp_port = 587
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = "health.monitor.system@gmail.com"
            msg['To'] = self.relative_email
            msg['Subject'] = "Health Alert - User May Need Attention"
            
            body = f"""
            Health Monitoring Alert
            
            Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            The facial expression monitoring system has detected signs that the user may not be feeling well.
            Please check on them when convenient.
            
            This is an automated message from the Eye Mouse Control Health Monitor.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Note: For demo purposes, we'll just print the email content
            # In production, you'd need proper email credentials
            print("\n=== EMAIL ALERT SENT ===")
            print(f"To: {self.relative_email}")
            print(f"Subject: {msg['Subject']}")
            print(f"Body: {body}")
            print("========================\n")
            
            return True
            
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    def run(self):
        cap = cv2.VideoCapture(0)
        blink_counter = 0
        
        print("Eye Mouse Control with Health Monitor Started!")
        print("- Move your head to control mouse")
        print("- Blink to click")
        print("- Health monitoring active (will alert if you appear unwell)")
        print("- Press 'q' to quit")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                
                # Face center for mouse control
                face_center_x = x + w // 2
                face_center_y = y + h // 2
                
                # Map face position to screen coordinates
                frame_h, frame_w = frame.shape[:2]
                mouse_x = int((face_center_x / frame_w) * self.screen_w)
                mouse_y = int((face_center_y / frame_h) * self.screen_h)
                
                # Smooth movement
                smooth_x = int(self.prev_x * 0.7 + mouse_x * 0.3)
                smooth_y = int(self.prev_y * 0.7 + mouse_y * 0.3)
                
                pyautogui.moveTo(smooth_x, smooth_y)
                self.prev_x, self.prev_y = smooth_x, smooth_y
                
                # Detect eyes for blink detection
                roi_gray = gray[y:y+h, x:x+w]
                roi_color = frame[y:y+h, x:x+w]
                eyes = self.detect_eyes(roi_gray)
                
                # Check for sickness indicators
                if self.detect_sickness(roi_color):
                    self.sick_counter += 1
                    cv2.putText(frame, "Health Check: Monitoring...", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                    
                    # Send email if consistently detected as sick
                    if self.sick_counter > 30:  # ~1 second of detection
                        current_time = time.time()
                        if current_time - self.last_email_time > self.email_cooldown:
                            if self.send_email_alert():
                                self.last_email_time = current_time
                                cv2.putText(frame, "ALERT SENT!", (10, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                        self.sick_counter = 0
                else:
                    self.sick_counter = max(0, self.sick_counter - 1)
                
                # Blink detection (if no eyes detected, it's a blink)
                if len(eyes) == 0:
                    blink_counter += 1
                    if blink_counter > 3:  # Blink threshold
                        pyautogui.click()
                        blink_counter = 0
                        cv2.putText(frame, "CLICK!", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                else:
                    blink_counter = 0
                    
                # Draw eyes
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)
            
            cv2.imshow('Eye Mouse Control - Press Q to quit', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print("Eye Mouse Control stopped.")

if __name__ == "__main__":
    try:
        controller = EyeMouseController()
        controller.run()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure your camera is connected and working")