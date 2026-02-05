import cv2
import time
import requests
import numpy as np

# -----------------------------
# HUMAN DETECTOR
# -----------------------------
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# -----------------------------
# CAMERA START
# -----------------------------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Camera not detected")
    exit()

fall_detected = False
fall_time = None
last_position = None

ALERT_TIME = 20              # demo time (use 600 for real)
HEIGHT_THRESHOLD = 180
MOVEMENT_THRESHOLD = 25

print("Advanced Fall Detection Started")

# -----------------------------
# NIGHT VISION FUNCTION
# -----------------------------
def night_vision(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    enhanced = cv2.equalizeHist(gray)
    return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)

# -----------------------------
# MAIN LOOP
# -----------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.resize(frame, (640, 480))

    # Apply night vision
    frame = night_vision(frame)

    boxes, weights = hog.detectMultiScale(frame, winStride=(8,8))

    for (x, y, w, h) in boxes:
        cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 2)

        center = (x + w//2, y + h//2)

        # -----------------------------
        # FALL DETECTION
        # -----------------------------
        if h < HEIGHT_THRESHOLD:
            if not fall_detected:
                fall_detected = True
                fall_time = time.time()
                last_position = center
                print("Fall detected")
                requests.get("http://localhost:5000/update/true")
                requests.get("http://localhost:5000/update/true")



        # -----------------------------
        # MOVEMENT CHECK
        # -----------------------------
        if fall_detected and last_position is not None:
            movement = np.linalg.norm(
                np.array(center) - np.array(last_position)
            )

            if movement > MOVEMENT_THRESHOLD:
                fall_detected = False
                fall_time = None
                last_position = None
                print("Movement detected - Person safe")

            last_position = center

    # -----------------------------
    # ALERT TIMER
    # -----------------------------
    if fall_detected and fall_time:
        elapsed = time.time() - fall_time

        cv2.putText(frame, "Fall Detected", (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

        if elapsed > ALERT_TIME:
            print("ALERT! Person motionless")

            # Save screenshot
            cv2.imwrite("fall_alert.jpg", frame)

            fall_detected = False
            fall_time = None

    else:
        cv2.putText(frame, "Person Safe", (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.imshow("Advanced Fall Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# -----------------------------
# CLEANUP
# -----------------------------
cap.release()
cv2.destroyAllWindows()
print("System Stopped")
