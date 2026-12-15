// Tek karo sensör deneyi — ESP32-S2 / ESP32-S3, Arduino IDE
// Bağlamadan önce kullandığınız kartın GPIO ve ADC pinini kontrol edin.
constexpr int SENSOR_PIN = 1;          // ADC özellikli GPIO; kart üzerinde doğrulayın
constexpr bool ANALOG_MODE = true;     // AO: true, yalnızca DO: false
constexpr bool ACTIVE_LOW = true;      // Basınca değer düşüyorsa true
constexpr unsigned long SAMPLE_MS = 20;
constexpr unsigned long REPORT_MS = 250;
constexpr unsigned long DEBOUNCE_MS = 80;
int threshold = 2000;                 // Başlangıç değeri; ölçerek ayarlayın (0–4095)
int hysteresis = 100;                 // Eşik etrafında titremeyi azaltır

bool pressed = false;
bool candidate = false;
unsigned long candidateSince = 0, lastSample = 0, lastReport = 0;
String command;

void help() {
  Serial.println("Komutlar: esik 1800 | histerezis 100 | yon dusuk | yon yuksek | durum");
}
void processCommand(String s) {
  s.trim(); s.toLowerCase();
  if (s.startsWith("esik ")) {
    long x = s.substring(5).toInt();
    if (x >= 0 && x <= 4095) threshold = x;
  } else if (s.startsWith("histerezis ")) {
    long x = s.substring(11).toInt();
    if (x >= 0 && x <= 4095) hysteresis = x;
  } else if (s == "yon dusuk") {
    // Yön değişikliği bu örnekte derleme zamanı seçilir.
    Serial.println("Yön için ACTIVE_LOW değerini true yapıp tekrar yükleyin.");
  } else if (s == "yon yuksek") {
    Serial.println("Yön için ACTIVE_LOW değerini false yapıp tekrar yükleyin.");
  } else if (s != "durum") help();
  Serial.printf("esik=%d histerezis=%d yon=%s\n", threshold, hysteresis, ACTIVE_LOW ? "dusuk" : "yuksek");
}
void setup() {
  Serial.begin(115200);
  pinMode(SENSOR_PIN, INPUT);
  analogReadResolution(12);
  help();
}
void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (command.length()) { processCommand(command); command = ""; }
    } else if (command.length() < 80) command += c;
  }
  unsigned long now = millis();
  if (now - lastSample < SAMPLE_MS) return;
  lastSample = now;
  int value = ANALOG_MODE ? analogRead(SENSOR_PIN) : digitalRead(SENSOR_PIN);
  bool desired;
  if (ANALOG_MODE) {
    if (ACTIVE_LOW) desired = pressed ? value < min(4095, threshold + hysteresis) : value <= threshold;
    else desired = pressed ? value > max(0, threshold - hysteresis) : value >= threshold;
  } else desired = ACTIVE_LOW ? value == LOW : value == HIGH;
  if (desired != candidate) { candidate = desired; candidateSince = now; }
  if (candidate != pressed && now - candidateSince >= DEBOUNCE_MS) {
    pressed = candidate;
    Serial.printf("OLAY: %s\n", pressed ? "BASILDI" : "BIRAKILDI");
  }
  if (now - lastReport >= REPORT_MS) {
    lastReport = now;
    Serial.printf("deger=%d durum=%s esik=%d\n", value, pressed ? "BASILDI" : "BOS", threshold);
  }
}
