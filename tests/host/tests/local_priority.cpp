#include "Arduino.h"
#include "LoRaWan_APP.h"
static int pinv[64]; static int outv[64]; static int adc=3200;
RadioT Radio;
void pinMode(uint8_t,uint8_t){} static int bootRelayOnWrites=0; static bool inSetup=true;
void digitalWrite(uint8_t p,uint8_t v){ if(p>=1&&p<=3){ outv[p]=v; if(inSetup && v==1) bootRelayOnWrites++; } else outv[p]=v; } int analogRead(uint8_t){return adc;}
// ---- physical ramp model ----
static double pos=4.0;            // ft
static const double STEP_MS=152.4/2.25*1000; // 135 rpm x 1 mm/rev = 2.25 mm/s -> 0.5 ft step = 67.7 s
static double ZONE=ZONE_MM/304.8;   // magnetic sensor active within +/-ZONE_MM of its height
static int coastMs=0; static int lastDir=0; static bool dead5=false;
static const int LP[4]={34,33,47,48}; static const double LH[4]={4.0,4.5,5.0,5.5};
int digitalRead(uint8_t p){ for(int i=0;i<4;i++) if(p==LP[i]){ if(i==2&&dead5) return 0; return fabs(pos-LH[i])<=ZONE ? 1 : 0; } return pinv[p]; }
void physics(){ int dir=0; if(outv[2]==1){ dir = outv[3]==1 ? 1 : -1; coastMs=60; lastDir=dir; } else if(coastMs>0){ coastMs--; dir=lastDir; }
  pos += dir*0.5/STEP_MS; if(pos<3.9) pos=3.9; if(pos>5.6) pos=5.6; }
#include SRC
#include "radio_test.h"
bool onSw(double h){ return fabs(pos-h)<=ZONE; }
static int fails=0;
#define CHECK(c,msg) do{ if(!(c)){printf("FAIL: %s\n",msg);fails++;} else printf("ok:   %s\n",msg);}while(0)
static int starts=0; static int prevPow=0;
static int wrongDir=0; static int lastDirOut=0; static unsigned long dirChangedAt=0;
void run(int ms){ for(int i=0;i<ms;i++){ g_millis++; loop(); if(outv[3]!=lastDirOut){ lastDirOut=outv[3]; dirChangedAt=g_millis; if(outv[2]) wrongDir++; } if(outv[2] && (outv[3]!=(int)state.Motor_Direction_Up || g_millis-dirChangedAt<95)) wrongDir++; physics(); if(outv[2]&&!prevPow) starts++; prevPow=outv[2]; } }
void holdMenu(){ pinv[38]=0; run(1100); pinv[38]=1; run(60); }
void goPage(ScreenState s){ if(state.oledSleeping) holdMenu(); for(int i=0;i<8 && currentScreen!=s;i++) holdMenu(); }
void pressH(int v){ goPage(SCREEN_SET_HEIGHT); adc=v; run(120); adc=3200; run(120); }
const int L4=2980,L45=2610,L5=1960,L55=0;
bool runUntilStopped(int maxMs){ int quiet=0; for(int i=0;i<maxMs;i++){ run(1); if(!state.Motor_Running && !state.DirectionChangePending && !state.MotorPowerPending) quiet++; else quiet=0; if(quiet>3000) return true; } return false; }
void sendHeight(int8_t idx){ static uint8_t seq=10, ctr=0; CommandPacket c; c.remoteId=1; c.seq=seq++; c.targetHeightIndex=idx; c.waterCommand=-1; c.remoteControlMode=0; c.bypassCommand=-1; c.txCounter=ctr++; rxCommand(c,-60,7); }
// A height picked at the ramp keeps its priority over the remotes' height picks until the ramp gets there, also when the
// move reverses direction. Afterwards (or after a fault) the remotes can pick again.
static bool refused(int8_t idx){ float before=state.Desired_Height; sendHeight(idx); run(20); return state.Desired_Height==before && state.localOverrideActive; }
static bool arrives(double h){ return runUntilStopped(900000) && onSw(h) && !state.localOverrideActive; }
int main(){
  for(int i=0;i<64;i++) pinv[i]=1;
  setup(); inSetup=false; run(6000);

  // From rest, first move going the other way than last time
  pressH(L55); CHECK(refused(1),"4 -> 5.5 picked at the ramp: remote pick refused at the start");
  run(5000); CHECK(state.Motor_Running && refused(1),"...and while moving");

  // Pick at the ramp that makes it reverse mid-move
  run((int)(STEP_MS*1.4)); pressH(L45); CHECK(refused(3),"4.5 picked at the ramp while going up: remote refused during the reversal pause");
  run(5000); CHECK(state.Motor_Running && !state.Motor_Direction_Up && refused(3),"...and while driving back down");
  for(long i=0;i<400000 && state.Undershoot_Phase!=UNDERSHOOT_UP;i++) run(1);
  CHECK(refused(3),"...and while turning around below 4.5");
  CHECK(arrives(4.5),"arrives at 4.5; the ramp's priority ends");

  sendHeight(3); run(20); CHECK(state.Desired_Height==5.5f,"now a remote can pick 5.5");
  CHECK(arrives(5.5),"(at 5.5)"); run(6000);

  // Starting from the top end stop, downward
  pressH(L5); CHECK(refused(0),"5.5 -> 5 picked at the ramp: refused at the start"); run(5000);
  CHECK(refused(0),"...and while moving"); CHECK(arrives(5.0),"arrives at 5");

  // Picking the height it's already at doesn't lock the remotes out
  pressH(L5); run(50); CHECK(!state.localOverrideActive,"picking the current height: no lock");

  // A remote's manual drive still takes over from a ramp pick (on purpose)
  pressH(L4); run(5000);
  { CommandPacket c; c.remoteId=1; c.seq=0; c.targetHeightIndex=-1; c.waterCommand=-1; c.remoteControlMode=1; c.bypassCommand=-1; c.txCounter=200; rxCommand(c,-60,7); }
  run(20); CHECK(state.Control_Mode==MODE_MANUAL && !state.localOverrideActive,"remote manual drive takes over");
  CHECK(runUntilStopped(60000),"(remote manual times out and stops)"); run(6000);

  // A fault ends the move: the ramp's priority doesn't stay stuck on
  pressH(L4); CHECK(arrives(4.0),"(at 4)");
  dead5=true; pressH(L5); for(long i=0;i<400000 && !diag.heightSensorFault && !diag.motorTimeoutFault;i++) run(1);
  run(50); CHECK((diag.heightSensorFault||diag.motorTimeoutFault) && !state.localOverrideActive && !state.Motor_Running,"fault: stopped, priority released");
  CHECK(wrongDir==0,"never: motor power on with the direction relay wrong, unsettled, or switching under power");
  printf("%s (%d failures)\n",fails?"SOME FAILED":"ALL PASSED",fails); return fails;
}
