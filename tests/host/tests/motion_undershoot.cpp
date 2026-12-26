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
static int coastMs=0; static int lastDir=0; static bool stuck5=false, flicker=false; static double lowest=99;
static const int LP[4]={34,33,47,48}; static const double LH[4]={4.0,4.5,5.0,5.5};
int digitalRead(uint8_t p){ for(int i=0;i<4;i++) if(p==LP[i]){ if(i==2&&stuck5) return 1; if(i==2&&flicker) return 1; return fabs(pos-LH[i])<=ZONE ? 1 : 0; } return pinv[p]; }
void physics(){ int dir=0; if(outv[2]==1){ dir = outv[3]==1 ? 1 : -1; coastMs=60; lastDir=dir; } else if(coastMs>0){ coastMs--; dir=lastDir; }
  pos += dir*0.5/STEP_MS; if(pos<3.9) pos=3.9; if(pos>5.6) pos=5.6; if(pos<lowest) lowest=pos; }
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
// Moves DOWN to 4.5 / 5 ft go past the switch and come back up to it, so they stop in the same spot as moves going up.
// 4 ft is never undershot (that could crash the jack).
static double mm(double h){ return (pos-h)*304.8; }
static bool waitPhase(UndershootPhase p){ for(long i=0;i<400000;i++){ if(state.Undershoot_Phase==p) return true; run(1); } return false; }
int main(){
  for(int i=0;i<64;i++) pinv[i]=1;
  setup(); inSetup=false; run(6000);

  // Where each height stops when it's reached going UP
  double up45, up5, dn;
  pressH(L45); CHECK(runUntilStopped(500000) && onSw(4.5),"4 -> 4.5 going up"); up45=mm(4.5);
  starts=0; pressH(L5); CHECK(runUntilStopped(500000) && onSw(5.0),"4.5 -> 5 going up"); up5=mm(5.0);
  CHECK(starts==1,"going up: straight to the switch, no second approach");
  pressH(L55); CHECK(runUntilStopped(500000) && onSw(5.5),"(at 5.5)");

  // 5.5 -> 5 going down: past the switch, then back up to the same spot
  starts=0; lowest=99; pressH(L5); CHECK(runUntilStopped(500000),"5.5 -> 5 finishes"); dn=mm(5.0);
  printf("      5 ft: parked %.2f mm from centre going up, %.2f mm going down; turned around %.1f mm below\n",up5,dn,(5.0-lowest)*304.8);
  CHECK(fabs(dn-up5)<0.3 && onSw(5.0) && state.Last_Stop_On_Switch,"5 ft from above parks in the same spot as from below");
  CHECK(lowest<5.0-ZONE && lowest>5.0-ZONE-1.0/304.8,"went down only until the switch read off");
  CHECK(starts==2 && state.Undershoot_Phase==UNDERSHOOT_NONE && !state.Height_Request_Active,"two motor runs, move finished");
  int s0=starts; run(60000); CHECK(starts==s0,"stays put afterwards");

  // 5 -> 4.5
  pressH(L45); CHECK(runUntilStopped(500000),"5 -> 4.5 finishes"); dn=mm(4.5);
  printf("      4.5 ft: %.2f mm going up, %.2f mm going down\n",up45,dn);
  CHECK(fabs(dn-up45)<0.3 && onSw(4.5),"4.5 ft from above parks in the same spot as from below");

  // 4.5 -> 4: one run, never leaves the bottom switch
  starts=0; lowest=99; pressH(L4); CHECK(runUntilStopped(500000) && onSw(4.0),"4.5 -> 4 finishes on the switch");
  printf("      4 ft: lowest point %.1f mm from centre\n",(lowest-4.0)*304.8);
  CHECK(starts==1 && lowest>4.0-ZONE,"4 ft is never undershot");

  // Passing straight through 5 and 4.5 on the way to 4 doesn't undershoot either
  pressH(L55); CHECK(runUntilStopped(900000) && onSw(5.5),"(at 5.5)");
  starts=0; pressH(L4); CHECK(runUntilStopped(900000) && onSw(4.0) && starts==1,"5.5 -> 4 drives through 5 and 4.5 without stopping");

  // A remote's pick works the same way
  pressH(L55); CHECK(runUntilStopped(900000),"(at 5.5)");
  sendHeight(2); CHECK(runUntilStopped(500000) && fabs(mm(5.0)-up5)<0.3,"5 ft picked on a remote, from above: same spot");

  // New picks during the undershoot are obeyed
  pressH(L55); CHECK(runUntilStopped(500000),"(at 5.5)");
  pressH(L5); waitPhase(UNDERSHOOT_DOWN); run(500); pressH(L4);
  CHECK(runUntilStopped(500000) && onSw(4.0),"4 ft picked while going past 5: carries on down to 4");
  pressH(L55); CHECK(runUntilStopped(900000),"(at 5.5)");
  pressH(L5); waitPhase(UNDERSHOOT_UP); run(200); pressH(L45);
  CHECK(runUntilStopped(500000) && fabs(mm(4.5)-up45)<0.3,"4.5 ft picked while turning around: goes to 4.5");

  // Manual drive during the undershoot: releasing the button stops it there
  pressH(L55); CHECK(runUntilStopped(900000),"(at 5.5)");
  pressH(L5); waitPhase(UNDERSHOOT_DOWN); goPage(SCREEN_HEIGHT); pinv[6]=0; run(300); pinv[6]=1; run(200);
  double p=pos; run(20000); CHECK(!state.Motor_Running && fabs(pos-p)<0.001 && state.Undershoot_Phase==UNDERSHOOT_NONE,"manual drive cancels it: stays where the button was released");

  // The switch flickers on again while turning around: must still come up to the proper spot
  pressH(L55); CHECK(runUntilStopped(900000),"(at 5.5)");
  pressH(L5); waitPhase(UNDERSHOOT_UP); run(200); flicker=true; run(200); flicker=false;
  CHECK(runUntilStopped(500000) && fabs(mm(5.0)-up5)<0.3,"switch flicker during the turn-around doesn't end the move early");

  // 5 ft switch stuck on: stops with a sensor fault instead of driving on down
  pressH(L55); CHECK(runUntilStopped(500000),"(at 5.5)");
  pressH(L5); waitPhase(UNDERSHOOT_DOWN); stuck5=true; double p0=pos; CHECK(runUntilStopped(500000),"stuck switch: stops");
  printf("      stuck 5 ft switch: stopped %.1f mm further down\n",(p0-pos)*304.8);
  CHECK(diag.heightSensorFault && diag.heightFaultMask==4 && pos>4.8,"...with a SENSOR FAULT on 5 ft, well above 4.5 ft");
  CHECK(wrongDir==0,"never: motor power on with the direction relay wrong, unsettled, or switching under power");
  printf("%s (%d failures)\n",fails?"SOME FAILED":"ALL PASSED",fails); return fails;
}
