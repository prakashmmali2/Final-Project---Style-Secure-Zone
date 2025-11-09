import os
import cv2
import cvzone
import numpy as np

# --- CAMERA SETUP ---

# Use this for normal webcam
# cap = cv2.VideoCapture(0)

# Use this for mobile IP camera stream (e.g., DroidCam or IP Webcam)
# Replace below URL with the stream address from your phone app
ip_camera_url = "http://192.168.0.101:8080/video"  # Update with your IP
cap = cv2.VideoCapture(ip_camera_url)

if not cap.isOpened():
    print("Cannot open camera")
    exit()

# --- LOAD SHIRT IMAGES ---
shirt_folder = r"C:\Acadmic Achievement's as an Engineer\Final Year Project\Project_Code\image"
shirts = [f for f in os.listdir(shirt_folder) if f.endswith(".png")]

preloaded_shirts = []
for shirt_file in shirts:
    img = cv2.imread(os.path.join(shirt_folder, shirt_file), cv2.IMREAD_UNCHANGED)
    if img is not None and img.shape[2] == 4:
        preloaded_shirts.append(img)

if not preloaded_shirts:
    print("No shirts with transparency (RGBA) found!")
    exit()

shirt_index = 0
shirt_ratio = preloaded_shirts[0].shape[0] / preloaded_shirts[0].shape[1]

# --- FACE DETECTOR ---
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# --- MAIN LOOP ---
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame.")
        break

    frame = cv2.resize(frame, (640, 480))
    h, w, _ = frame.shape
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    if len(faces) > 0:
        (x, y, fw, fh) = faces[0]  # First detected face
        neck_y = y + fh

        # Estimate shoulder width (approx 2.5x face width)
        shoulder_width = int(fw * 2.2)

        # Shirt sizing
        shirt_width = shoulder_width
        shirt_height = int(shirt_width * shirt_ratio)

        shirt_x = x + fw // 2 - shirt_width // 2
        shirt_y = neck_y - int(shirt_height * 0.2)

        # Clamp to frame
        shirt_x = max(0, min(shirt_x, w - shirt_width))
        shirt_y = max(0, min(shirt_y, h - shirt_height))

        # Overlay shirt
        shirt_img = preloaded_shirts[shirt_index]
        resized_shirt = cv2.resize(shirt_img, (shirt_width, shirt_height))
        frame = cvzone.overlayPNG(frame, resized_shirt, (shirt_x, shirt_y))

    # Display instructions and frame
    cv2.putText(frame, "Press 'n' for Next Shirt | 'p' for Prev | 'q' to Quit", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow("Virtual Try-On", frame)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break
    elif key == ord('n'):
        shirt_index = (shirt_index + 1) % len(preloaded_shirts)
    elif key == ord('p'):
        shirt_index = (shirt_index - 1) % len(preloaded_shirts)

cap.release()
cv2.destroyAllWindows()
