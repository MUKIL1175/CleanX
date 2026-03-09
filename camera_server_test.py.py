import io
import time
from gpiozero import AngularServo
from gpiozero.pins.pigpio import PiGPIOFactory

# 1. Setup - Using pigpio factory for smoother movement on Pi Zero
# Note: Ensure you ran 'sudo systemctl start pigpiod'
try:
    factory = PiGPIOFactory()
except:
    factory = None
    print("! Warning: pigpiod not found. Using standard PWM (may jitter).")

# SG-90 default pulse width range: 0.5ms to 2.5ms
s1 = AngularServo(12, min_angle=0, max_angle=180, 
                  min_pulse_width=0.0005, max_pulse_width=0.0025, pin_factory=factory)
s2 = AngularServo(13, min_angle=0, max_angle=180, 
                  min_pulse_width=0.0005, max_pulse_width=0.0025, pin_factory=factory)

def main():
    print("========================================")
    print("   SG-90 SIMPLE CALIBRATION TOOL")
    print("========================================")
    print(" Commands:")
    print("  1 <deg>  -> Move Servo 1 (Classification)")
    print("  2 <deg>  -> Move Servo 2 (Pusher)")
    print("  neutral  -> Both servos to 90")
    print("  exit     -> Quit")
    print("----------------------------------------")

    while True:
        try:
            user_input = input("Enter command: ").strip().lower()
            
            if user_input == 'exit':
                break
            
            if user_input == 'neutral':
                s1.angle = 90
                s2.angle = 90
                print("Both servos at 90°")
                continue

            # Split input (e.g., "1 45")
            parts = user_input.split()
            if len(parts) != 2:
                print("Invalid format. Use: <1 or 2> <angle>")
                continue

            servo_num = int(parts[0])
            angle = float(parts[1])

            if 0 <= angle <= 180:
                if servo_num == 1:
                    s1.angle = angle
                    print(f"Servo 1 -> {angle}°")
                elif servo_num == 2:
                    s2.angle = angle
                    print(f"Servo 2 -> {angle}°")
                else:
                    print("Choose servo 1 or 2.")
            else:
                print("Angle must be between 0 and 180.")

        except ValueError:
            print("Error: Please enter numbers only.")
        except KeyboardInterrupt:
            break

    print("\nCalibration finished.")

if __name__ == "__main__":
    main()