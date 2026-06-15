// Talus-Droid Wokwi draft.
// This sketch is only a placeholder so the Wokwi project has Arduino code.
// The real firmware lives in firmware/arduino-nano/arduino-nano.ino.

const int HALL_L = 2;
const int HALL_R = 3;
const int STBY = 4;
const int PWMA = 5;
const int PWMB = 6;
const int AIN1 = 7;
const int AIN2 = 8;
const int BIN1 = 9;
const int BIN2 = 10;
const int BUZZER = 11;
const int VACUUM = 12;
const int BRUSH_L = 13;
const int BRUSH_R = A3;

void setup() {
  pinMode(HALL_L, INPUT);
  pinMode(HALL_R, INPUT);
  pinMode(STBY, OUTPUT);
  pinMode(PWMA, OUTPUT);
  pinMode(PWMB, OUTPUT);
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  pinMode(BIN1, OUTPUT);
  pinMode(BIN2, OUTPUT);
  pinMode(BUZZER, OUTPUT);
  pinMode(VACUUM, OUTPUT);
  pinMode(BRUSH_L, OUTPUT);
  pinMode(BRUSH_R, OUTPUT);

  digitalWrite(STBY, LOW);
  digitalWrite(PWMA, LOW);
  digitalWrite(PWMB, LOW);
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, LOW);
  digitalWrite(BIN1, LOW);
  digitalWrite(BIN2, LOW);
  digitalWrite(VACUUM, LOW);
  digitalWrite(BRUSH_L, LOW);
  digitalWrite(BRUSH_R, LOW);
}

void loop() {
  // Visual wiring draft only; no motor actuation here.
}
