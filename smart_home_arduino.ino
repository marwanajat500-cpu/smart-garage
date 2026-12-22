#include <Servo.h>

const int LED1_PIN = 8;
const int LED2_PIN = 9;
const int SERVO_PIN = 10;
const int SERVO_HOME_ANGLE = 0;
const int SERVO_MOVE_ANGLE = 90;

Servo servoMotor;

void setLeds(bool led1On, bool led2On) {
  digitalWrite(LED1_PIN, led1On ? HIGH : LOW);
  digitalWrite(LED2_PIN, led2On ? HIGH : LOW);
}

void setup() {
  pinMode(LED1_PIN, OUTPUT);
  pinMode(LED2_PIN, OUTPUT);
  digitalWrite(LED1_PIN, LOW);
  digitalWrite(LED2_PIN, LOW);
  servoMotor.attach(SERVO_PIN);
  servoMotor.write(SERVO_HOME_ANGLE);
  Serial.begin(9600);
}

void loop() {
  if (!Serial.available()) {
    return;
  }

  String command = Serial.readStringUntil('\n');
  command.trim();

  if (command == "0") {
    setLeds(false, false);
    Serial.println("OK:0");
  } else if (command == "1") {
    setLeds(true, false);
    Serial.println("OK:1");
  } else if (command == "2") {
    setLeds(false, true);
    Serial.println("OK:2");
  } else if (command == "3") {
    servoMotor.write(SERVO_MOVE_ANGLE);
    Serial.println("OK:3");
  } else if (command == "4") {
    setLeds(true, true);
    Serial.println("OK:4");
  } else if (command == "5") {
    setLeds(false, false);
    Serial.println("OK:5");
  } else if (command == "6") {
    servoMotor.write(SERVO_HOME_ANGLE);
    Serial.println("OK:6");
  } else {
    Serial.println("ERR:UNKNOWN_COMMAND");
  }
}
