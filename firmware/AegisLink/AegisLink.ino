#include <WiFi.h>
#include <WiFiUdp.h>
#include <pico/rand.h>
#include "secrets.h"
#include "Protocol.h"

WiFiUDP udp;
linkv2::Device node(LINK_KEY,"");
bool bound=false;
unsigned long retryAt=0, reportAt=0;

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);
  char id[33];
  snprintf(id,sizeof id,"%08lx%08lx%08lx%08lx",(unsigned long)get_rand_32(),
           (unsigned long)get_rand_32(),(unsigned long)get_rand_32(),(unsigned long)get_rand_32());
  node.boot=id;
}
void loop() {
  if(WiFi.status()!=WL_CONNECTED) {
    if(bound) { udp.stop(); bound=false; }
    if((long)(millis()-retryAt)>=0) {
      Serial.println("Joining Wi-Fi...");
      WiFi.begin(WIFI_NAME,WIFI_PASSWORD);
      retryAt=millis()+12000;
    }
    delay(25);
    return;
  }
  if(!bound) {
    bound=udp.begin(4210);
    if(!bound) { delay(500); return; }
    reportAt=millis();
  }
  if((long)(millis()-reportAt)>=0) {
    Serial.print("AegisLink IP = "); Serial.println(WiFi.localIP());
    reportAt=millis()+5000;
  }
  int count=udp.parsePacket();
  if(count>0) {
    char buf[201];
    auto ip=udp.remoteIP();
    auto port=udp.remotePort();
    int n=udp.read((unsigned char*)buf,sizeof buf);
    if(n==count && n<=200) {
      auto reply=node.receive(std::string(buf,n));
      if(!reply.empty()) {
        digitalWrite(LED_BUILTIN,node.led?HIGH:LOW);
        udp.beginPacket(ip,port);
        udp.write((const uint8_t*)reply.data(),reply.size());
        udp.endPacket();
      }
    }
  }
  delay(2);
}
