import cv2
from arduino_controller import ArduinoController
from hand_detection import HandDetector
from gesture_control import get_led_action, get_led_command

def main():
    detector = HandDetector()
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    arduino = ArduinoController(port="COM8", baud_rate=9600)
    arduino.connect()

    if not camera.isOpened():
        print("Erreur : webcam introuvable.")
        camera.release()
        detector.close()
        arduino.close()
        return

    print("Smart Home - controle des LED par le nombre de doigts.")
    print("1 doigt : D8; 2 doigts : D9; 3 doigts : servo 90 (maintien).")
    print("4 doigts : D8+D9; 5 doigts : LEDs OFF; 6 doigts : servo 0.")
    print("Appuie sur Q pour quitter.")

    last_reported_state = None
    try:
        while True:
            success, frame = camera.read()
            if not success:
                print("Erreur : impossible de lire la webcam.")
                break

            frame = cv2.flip(frame, 1)
            frame, detected = detector.detect(frame)

            finger_count = detector.finger_count if detected else 0
            action = get_led_action(finger_count)
            command = get_led_command(finger_count)
            if (finger_count, command) != last_reported_state:
                print(f"Doigts : {finger_count} | Commande : {command!r}")
                last_reported_state = (finger_count, command)
            arduino.send(command)
            serial_ok = arduino.is_command_confirmed(command)

            color = (0, 255, 0) if detected else (0, 0, 255)
            cv2.putText(frame, "Doigts detectes : {}".format(finger_count), (20, 45),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            cv2.putText(frame, action, (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            serial_status = (
                "Arduino: commande confirmee"
                if serial_ok
                else (
                    "Arduino: en attente"
                    if arduino.is_connected
                    else "Arduino: deconnecte"
                )
            )
            cv2.putText(frame, serial_status, (20, 130),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                        (0, 255, 0) if serial_ok else (0, 165, 255), 2)
            cv2.imshow("SMART HOME - CONTROLE DES LED", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        detector.close()
        arduino.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
