#include <DHT.h>

// pines de Sensores
#define DHTPIN 7       
#define DHTTYPE DHT11  
const int LDR_PIN = A0; 

// pines de Actuadores
const int ACTUADOR_TEMP = 2;
const int ACTUADOR_HUM = 3;
const int ACTUADOR_LUZ = 4;

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  dht.begin();
  
  pinMode(ACTUADOR_TEMP, OUTPUT);
  pinMode(ACTUADOR_HUM, OUTPUT);
  pinMode(ACTUADOR_LUZ, OUTPUT);
}

void loop() {

  float h = dht.readHumidity();
  float t = dht.readTemperature();
  
  int luz_raw = analogRead(LDR_PIN);
  float l = map(luz_raw, 0, 1023, 0, 100); 

  if (isnan(h) || isnan(t)) {
  
    Serial.println("Error,Error,Error");
  } else {
 
    Serial.print("T:"); Serial.print(t);
    Serial.print(",");
    Serial.print("H:"); Serial.print(h);
    Serial.print(",");
    Serial.print("L:"); Serial.println(l); 
  }


  if (Serial.available() > 0) {

    String data = Serial.readStringUntil('\n');
    

    int firstComma = data.indexOf(',');
    int secondComma = data.lastIndexOf(',');
    
    if(firstComma > 0 && secondComma > firstComma){
      int val_temp = data.substring(0, firstComma).toInt();
      int val_hum = data.substring(firstComma + 1, secondComma).toInt();
      int val_luz = data.substring(secondComma + 1).toInt();
      

      digitalWrite(ACTUADOR_TEMP, val_temp);
      digitalWrite(ACTUADOR_HUM, val_hum);
      
      digitalWrite(ACTUADOR_LUZ, val_luz);
    }
  }


  delay(1000); 
}