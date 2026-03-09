import cv2
import numpy as np
import requests
import time
import tensorflow as tf
import threading

# Configuration
PI_IP = "192.168.1.3"
STREAM_URL = f"http://{PI_IP}:5000/video_feed"
SORT_URL = f"http://{PI_IP}:5000/sort/"
MODEL_FOLDER = "model/model.savedmodel"
LABELS_PATH = "model/labels.txt"

# Load Labels
with open(LABELS_PATH, "r") as f:
    labels = [line.strip().split(" ", 1)[-1].lower().replace(" ", "") for line in f.readlines()]

# Load Model
sm_layer = tf.keras.layers.TFSMLayer(MODEL_FOLDER, call_endpoint='serving_default')
model = tf.keras.Sequential([sm_layer])

# Global variable to hold the latest frame
latest_frame = None

def frame_reader():
    """Thread to constantly grab frames and throw away old ones to reduce lag"""
    global latest_frame
    cap = cv2.VideoCapture(STREAM_URL)
    while True:
        ret, frame = cap.read()
        if ret:
            latest_frame = frame

# Start the frame reader thread
threading.Thread(target=frame_reader, daemon=True).start()

print("Brain Active. Starting Real-Time Inference...")
last_action_time = 0

try:
    while True:
        if latest_frame is None:
            continue
            
        frame = latest_frame.copy()
        
        # 1. AI Pre-processing
        img = cv2.resize(frame, (224, 224))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB) # Correct colors for AI
        img = (img.astype(np.float32) / 127.5) - 1
        img = np.expand_dims(img, axis=0)

        # 2. Fast Prediction
        prediction_dict = model.predict(img, verbose=0)
        prediction = list(prediction_dict.values())[0]
        idx = np.argmax(prediction[0])
        conf = prediction[0][idx]
        label = labels[idx]

        # 3. Logic
        if conf > 0.90 and label != "none":
            if (time.time() - last_action_time) > 3.0:
                print(f"Match: {label} ({conf:.2f})")
                try:
                    # Fire and forget request (faster)
                    requests.get(SORT_URL + label, timeout=0.1)
                except: pass
                last_action_time = time.time()

        # Display (Color swap back for human viewing)
        cv2.imshow("Real-Time Brain", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
finally:
    cv2.destroyAllWindows()