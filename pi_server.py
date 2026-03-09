import io
import time
from flask import Flask, Response
from picamera2 import Picamera2
from gpiozero import AngularServo
from gpiozero.pins.pigpio import PiGPIOFactory

# Hardware
factory = PiGPIOFactory()
pusher = AngularServo(12, initial_angle=90, min_angle=0, max_angle=180, pin_factory=factory)
classifier = AngularServo(13, initial_angle=90, min_angle=0, max_angle=180, pin_factory=factory)

app = Flask(__name__)

# --- FIXED CAMERA SETUP ---
picam2 = Picamera2()
# Use RGB888 - this prevents the 'YUYV' KeyError
config = picam2.create_video_configuration(main={"format": "RGB888", "size": (400, 300)})
picam2.configure(config)
picam2.start()

def generate_frames():
    while True:
        try:
            buf = io.BytesIO()
            # We capture the current frame from the 'main' stream
            picam2.capture_file(buf, format='jpeg')
            frame_bytes = buf.getvalue()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        except Exception as e:
            print(f"Stream error: {e}")
            continue

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/sort/<label>')
def sort_waste(label):
    angles = {'nonbiodegradable': 140, 'biodegradable': 100, 'ewaste': 60}
    if label in angles:
        print(f"Sorting: {label}")
        classifier.angle = angles[label]
        time.sleep(0.4)
        pusher.angle = 55
        time.sleep(0.8)
        pusher.angle = 90
        time.sleep(0.2)
        classifier.angle = 90
        return "Sorted", 200
    return "Invalid", 400

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, threaded=True)