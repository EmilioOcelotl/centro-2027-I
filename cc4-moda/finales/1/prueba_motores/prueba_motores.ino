// Equipo 1 · prueba de motores
//
// Mueve los dos servos, sin sensor, uno a la vez y en un rango corto.
// Si aquí no se mueven, el problema está en los cables o en los servos.
// Monitor serial a 115200.
//
//   motor 1, ojo     → D9
//   motor 2, párpado → D10
//
// El LED de la placa prende mientras un motor debe moverse.
// Si "arranque" aparece más de una vez, la placa se reinicia: falta corriente.
// Al abrir el monitor serial la placa se reinicia una vez; ese no cuenta.

#include <Servo.h>

const int PIN_OJO = 9;
const int PIN_PARPADO = 10;

const int MIN = 70, MAX = 110;       // rango corto, para no chocar

Servo ojo, parpado;

void setup() {
  Serial.begin(115200);
  Serial.println("arranque");
  pinMode(LED_BUILTIN, OUTPUT);

  ojo.write(90);
  parpado.write(90);
  ojo.attach(PIN_OJO);
  delay(500);                        // uno después del otro: menos corriente
  parpado.attach(PIN_PARPADO);
  delay(1500);
}

void loop() {
  mover(ojo, "motor 1, ojo (D9)");
  mover(parpado, "motor 2, parpado (D10)");
}

void mover(Servo &motor, const char *nombre) {
  Serial.println(nombre);
  digitalWrite(LED_BUILTIN, HIGH);
  for (int a = 90; a <= MAX; a++)  { motor.write(a); delay(20); }
  for (int a = MAX; a >= MIN; a--) { motor.write(a); delay(20); }
  for (int a = MIN; a <= 90; a++)  { motor.write(a); delay(20); }
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
