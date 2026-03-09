import io
import time
from flask import Flask, Response, render_template_string
from picamera2 import Picamera2
from gpiozero import AngularServo
from gpiozero.pins.pigpio import PiGPIOFactory
from time import sleep

# --- Hardware Setup ---
try:
    # pigpiod prevents jitter and allows for a smooth startup
    factory = PiGPIOFactory()
except:
    factory = None
    print("Warning: pigpiod not running. Run 'sudo pigpiod' for best results.")

# Initialize with initial_angle=None to eliminate the startup 'jerk'
# GPIO 12: Pusher | GPIO 13: Classifier
pusher = AngularServo(12, initial_angle=None, min_angle=0, max_angle=180, 
                      min_pulse_width=0.0005, max_pulse_width=0.0025, pin_factory=factory)
classifier = AngularServo(13, initial_angle=None, min_angle=0, max_angle=180, 
                          min_pulse_width=0.0005, max_pulse_width=0.0025, pin_factory=factory)

def set_neutral():
    """Gently moves servos back to 90 degrees"""
    classifier.angle = 90
    pusher.angle = 90
    sleep(0.3)

# --- Web Interface ---
HTML_PAGE = """
<html>
  <head>
    <title>AI Waste Classifier</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { background-color: #121212; color: #e0e0e0; text-align: center; font-family: sans-serif; margin: 0; padding: 20px; }
        .stream-container { display: inline-block; border: 3px solid #00ffcc; border-radius: 15px; overflow: hidden; background: #000; box-shadow: 0 0 20px rgba(0,255,204,0.2); }
        img { display: block; width: 280px; height: 280px; }
        .controls { margin-top: 25px; display: grid; grid-template-columns: 1fr; gap: 12px; max-width: 300px; margin-left: auto; margin-right: auto; }
        .btn { padding: 18px; border: none; border-radius: 10px; color: white; font-weight: bold; cursor: pointer; font-size: 16px; transition: 0.1s; }
        .non-bio { background-color: #d35400; }
        .bio { background-color: #27ae60; }
        .ewaste { background-color: #2980b9; }
        .neutral { background-color: #444; margin-top: 10px; }
        .btn:active { transform: scale(0.9); opacity: 0.8; }
        h2 { font-size: 1.2em; color: #00ffcc; margin-bottom: 20px; }
    </style>
    <script>
        function sendAction(type) {
            fetch('/action/' + type);
        }
    </script>
  </head>
  <body>
    <h2>LITE WASTE CLASSIFIER</h2>
    <div class="stream-container">
        <img src="/video_feed">
    </div>
    <div class="controls">
        <button class="btn non-bio" onclick="sendAction('non-bio')">NON-BIODEGRADABLE</button>
        <button class="btn bio" onclick="sendAction('bio')">BIODEGRADABLE</button>
        <button class="btn ewaste" onclick="sendAction('ewaste')">E-WASTE</button>
        <button class="btn neutral" onclick="sendAction('neutral')">RESET SERVOS</button>
    </div>
  </body>
</html>
"""

app = Flask(__name__)

# --- Camera Setup: Tuned for Pi Zero Latency ---
picam2 = Picamera2()

# buffer_count=3 reduces lag significantly by not queuing old frames
# format="YUV420" is faster for the GPU to process than RGB
config = picam2.create_video_configuration(
    main={"size": (280, 280), "format": "YUV420"}, 
    buffer_count=3
)
picam2.configure(config)
picam2.set_controls({"FrameRate": 30}) # Target high FPS for responsiveness
picam2.start()

def generate_frames():
    # Pre-allocate buffer to reduce Garbage Collection pauses
    buf = io.BytesIO()
    while True:
        buf.seek(0)
        buf.truncate()
        
        # Fast capture
        picam2.capture_file(buf, format="jpeg")
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buf.getvalue() + b'\r\n')
        
        # Tiny sleep to yield CPU time for the web server and servos
        time.sleep(0.01)

# --- Servo Logic Execution ---
@app.route('/action/<type>')
def action(type):
    # Mapping to your specific calibrated values
    if type == 'non-bio':
        classifier.angle = 140
        sleep(0.5)
        pusher.angle = 55
        sleep(1.2)
        set_neutral()
        
    elif type == 'bio':
        classifier.angle = 100
        sleep(0.5)
        pusher.angle = 55
        sleep(1.2)
        set_neutral()

    elif type == 'ewaste':
        classifier.angle = 60
        sleep(0.5)
        pusher.angle = 55
        sleep(1.2)
        set_neutral()

    elif type == 'neutral':
        set_neutral()

    return "OK", 200

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/video_feed')
def video_feed():
    # threaded=True in app.run allows this to stream without blocking button clicks
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # Initial "Quiet" Start
    sleep(0.5)
    set_neutral()
    
    # Run the server
    app.run(host='0.0.0.0', port=5000, threaded=True)