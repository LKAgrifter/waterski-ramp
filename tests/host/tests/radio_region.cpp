// Radio region + channel (Radio_Region.ino): set only by the web flasher's block ("WSRBIND2"). No block, an older
// "WSRBIND1" block or bad values -> US/CA 915.0 MHz SF10/500 kHz 22 dBm. Loaded before the radio starts.
// No menu can change it. Built for the ramp and (with -DREMOTE) the remote.
#include "Arduino.h"
#include "LoRaWan_APP.h"
static int pinv[64]; static int outv[64]; static int adc=3200;
RadioT Radio;
void pinMode(uint8_t,uint8_t){} void digitalWrite(uint8_t p,uint8_t v){outv[p]=v;}
int digitalRead(uint8_t p){
#ifndef REMOTE
  if(p==34||p==33||p==47||p==48) return !pinv[p];
#endif
  return pinv[p]; }
int analogRead(uint8_t){return adc;}
#include SRC
static int fails=0;
#define CHECK(c,msg) do{ if(!(c)){printf("FAIL: %s\n",msg);fails++;} else printf("ok:   %s\n",msg);}while(0)
void run(int ms){ for(int i=0;i<ms;i++){ g_millis++; loop(); } }
void hold(int pin,int ms){ pinv[pin]=0; run(ms); pinv[pin]=1; run(60); }
bool tunedTo(long hz,int bw,int sf,int dbm){ return Radio.channel==hz && Radio.bandwidth==bw && Radio.sf==sf && Radio.power==dbm; }

// Independent CRC-32 (same as zlib / the flasher), not the firmware's
static uint32_t crc(const uint8_t *b,size_t n){ uint32_t c=0xFFFFFFFF; for(size_t i=0;i<n;i++){ c^=b[i]; for(int k=0;k<8;k++) c=(c>>1)^(0xEDB88320&(0u-(c&1))); } return ~c; }
static uint8_t part[8192];
// Write a flasher block: v2 has region + channel, v1 doesn't
void flashBlock(int version,uint8_t region,uint8_t channel){
  memset(part,0xFF,sizeof part); uint8_t *b=part+8192-4096; const char *ph="correct horse battery staple"; size_t n=strlen(ph);
  memcpy(b,version==2?"WSRBIND2":"WSRBIND1",8); b[8]=(uint8_t)n; memcpy(b+9,ph,n); size_t i=9+n;
  b[i++]=2; b[i++]=0; if(version==2){ b[i++]=region; b[i++]=channel; }
  uint32_t id=0xCAFE0001; memcpy(b+i,&id,4); i+=4; uint32_t c=crc(b+8,i-8); memcpy(b+i,&c,4);
  g_testPartition.size=8192; g_testPartitionData=part; }
void boot(){ Radio.channel=0; Radio.bandwidth=-1; setup(); run(1500); }

int main(){
  for(int i=0;i<64;i++) pinv[i]=1;
  g_testPartitionData=nullptr; boot();
  CHECK(radioRegion==0 && radioChannel==25,"no flasher block: US/CA, channel 25");
  CHECK(tunedTo(915000000,2,10,22),"radio tuned to 915.0 MHz, 500 kHz, SF10, 22 dBm");

  flashBlock(2,1,8); boot();
  CHECK(rsBindSource==1,"the v2 block's bind phrase is read");
  CHECK(radioRegion==1 && radioChannel==8 && tunedTo(924000000,2,10,22),"flashed AU/NZ/BR channel 8: 924.0 MHz");
  flashBlock(2,0,0); boot();
  CHECK(tunedTo(902500000,2,10,22),"flashed US/CA channel 0: 902.5 MHz");
  flashBlock(2,1,0xFF); boot();
  CHECK(radioRegion==1 && Radio.channel==923000000,"region without a channel: that region's default (923.0)");
  flashBlock(2,1,15); boot();
  CHECK(radioRegion==1 && Radio.channel==923000000,"channel past the band: the region's default");
  flashBlock(2,9,3); boot();
  CHECK(radioRegion==0 && Radio.channel==915000000,"unknown region: US/CA 915.0 (its channel ignored)");
  flashBlock(1,0,0); boot();
  CHECK(rsBindSource==1 && radioRegion==0 && Radio.channel==915000000,"older v1 block: phrase still read, radio on US/CA 915.0");
  flashBlock(2,1,8); part[8192-4096+12]^=1; boot();
  CHECK(rsBindSource==0 && Radio.channel==915000000,"damaged block: unbound, US/CA 915.0");

  // No way to change it from the buttons
  flashBlock(2,1,8); boot();
  for(int pin: {39,7,6,38}) { hold(pin,2500); }
  hold(39,2500); hold(7,2500);
  pinv[7]=0; pinv[6]=0; run(2500); pinv[7]=1; pinv[6]=1; run(100);
  CHECK(radioRegion==1 && radioChannel==8 && Radio.channel==924000000,"long button holds on any page leave the radio alone");
  printf("%s (%d failures)\n",fails?"SOME FAILED":"ALL PASSED",fails); return fails;
}
