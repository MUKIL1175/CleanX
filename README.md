# CleanX

CleanX is an AI-powered Smart Bin that uses a hybrid workflow to automatically sort waste into different categories (Biodegradable, Non-biodegradable, and E-waste). The system uses a laptop for running the AI inference (TensorFlow Lite) and a Raspberry Pi Zero to control the hardware components (servos) for physical sorting.

## Hardware Used

*   **1 x Raspberry Pi Zero (rpi0)**
*   **2 x Servo Motors**
    *   Servo 1 (Pusher): Connected to GPIO 12
    *   Servo 2 (Classifier): Connected to GPIO 13
*   **1 x Laptop/PC** (for AI inference)
*   **1 x Webcam** (connected to the Raspberry Pi or Laptop, configured via IP stream)

## System Architecture

1.  **Detection (Laptop Brain):** The laptop captures video stream from the Raspberry Pi, processes the frames, and runs inference using a TensorFlow Lite model (`model.savedmodel`) to classify the waste.
2.  **Communication:** Once waste is detected with high confidence (>0.90), the laptop sends an HTTP request to the Raspberry Pi Server.
3.  **Physical Action (Pi Server):** The Raspberry Pi receives the request and controls the servos to sort the waste into the appropriate bin:
    *   **Non-biodegradable:** 140 degrees
    *   **Biodegradable:** 100 degrees
    *   **E-waste:** 60 degrees

## Prerequisites

1.  **Network:** The Laptop and Raspberry Pi Zero must be connected to the same Wi-Fi network.
2.  **Servo Control:** Ensure `pigpiod` is running on the Raspberry Pi. You can start it with:
    ```bash
    sudo pigpiod
    ```
3.  **Model:** Place the `model.tflite` (or `model.savedmodel` folder) and `labels.txt` inside the `model/` folder in the project directory on your laptop.

## Step-by-Step Execution

### Step 1: Start the Pi "Body" (Servo Server)

1.  On the Raspberry Pi Zero, navigate to the project folder.
2.  Run the Python server script:
    ```bash
    python pi_server.py
    ```
3.  Keep this terminal open; it will show when sort commands are received.
4.  Find the Raspberry Pi's IP address by running `hostname -I` in another terminal.

### Step 2: Configure the Laptop "Brain"

1.  Open `laptop_brain.py` on your laptop.
2.  Find the `PI_IP` variable block and update it with the IP address of your Raspberry Pi Zero obtained in the previous step:
    ```python
    PI_IP = "YOUR_PI_IP_ADDRESS"
    ```

### Step 3: Start the Laptop "Brain" (AI Inference)

1.  On your Laptop, open a terminal in the project folder.
2.  Run the Python AI script:
    ```bash
    python laptop_brain.py
    ```
3.  A window will open showing the real-time webcam feed and the AI will begin sorting automatically with a 3-second cooldown to avoid double-sorting.

## Troubleshooting

*   **Servos not moving:** Check if `pigpiod` is active and ensure the servos are connected to GPIO pins 12 and 13.
*   **Connection Refused:** Verify the IP address in `laptop_brain.py` and ensure the laptop can ping the Raspberry Pi.
*   **False Detections:** You can increase or decrease the `CONFIDENCE_THRESHOLD` (currently > 0.90) inside `laptop_brain.py`.

## Contact

*   **Author:** Monamukil SS

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
