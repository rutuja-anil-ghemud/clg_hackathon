import cv2

def test_camera():
    print("Testing camera access...")
    
    # Try different camera indices
    for i in range(3):
        print(f"Trying camera index {i}...")
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"SUCCESS: Camera {i} is working!")
                print(f"Frame size: {frame.shape}")
                cap.release()
                return i
            else:
                print(f"FAILED: Camera {i} opened but can't read frames")
        else:
            print(f"FAILED: Camera {i} failed to open")
        
        cap.release()
    
    print("No working camera found!")
    return None

if __name__ == "__main__":
    camera_index = test_camera()
    
    if camera_index is not None:
        print(f"\nStarting live camera test with camera {camera_index}...")
        print("Press 'q' to quit")
        
        cap = cv2.VideoCapture(camera_index)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to read frame")
                break
                
            cv2.imshow('Camera Test - Press Q to quit', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print("Camera test completed!")
    else:
        print("\nCamera troubleshooting tips:")
        print("1. Make sure your camera is connected")
        print("2. Close other applications using the camera")
        print("3. Check camera permissions in Windows settings")
        print("4. Try restarting your computer")