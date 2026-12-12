// ===========================================================================
// Radio region and channel (identical copy in both sketches)
// ===========================================================================
//
// The region table (RADIO_REGIONS) and the current radioRegion / radioChannel live in the main tab.
// The region and channel are picked in the web flasher and written into the flash block with the bind phrase
// (Radio_Security.ino reads it into rsFlashRegion / rsFlashChannel). There is no menu to change them: re-flash with the
// web flasher instead. A board without that block (or with an older one) uses US/CA, 915.0 MHz.
// Every unit must use the same region and channel, or they won't hear each other.

uint32_t radioFrequencyHz(uint8_t region, uint8_t channel)
{
  return RADIO_REGIONS[region].firstHz + (uint32_t)channel * RADIO_REGIONS[region].stepHz;
}

const char *radioBandwidthText(uint8_t bandwidth)
{
  return bandwidth == 2 ? "500" : bandwidth == 1 ? "250" : "125";
}

// Region + channel from the web flasher's block. Call after radioSecurityBegin() and BEFORE the radio is started.
// Anything missing or out of range falls back to US/CA, 915.0 MHz.
void loadRadioSettings()
{
  uint8_t region = rsFlashRegion;
  uint8_t channel = rsFlashChannel;
  if (region >= RADIO_REGION_COUNT)
  {
    region = 0;
    channel = 0xFF;   // A channel without a valid region means nothing
  }
  if (channel >= RADIO_REGIONS[region].channels)
    channel = RADIO_REGIONS[region].defaultChannel;
  radioRegion = region;
  radioChannel = channel;
}

// Tune the radio to the loaded region / channel (once, in setup(), right after Radio.Init)
void applyRadioSettings()
{
  const RadioRegionInfo &r = RADIO_REGIONS[radioRegion];
  Radio.SetChannel(radioFrequencyHz(radioRegion, radioChannel));
  Radio.SetTxConfig(MODEM_LORA, r.powerDbm, 0, r.bandwidth,
                    r.spreadingFactor, LORA_CODINGRATE,
                    LORA_PREAMBLE_LENGTH, LORA_FIX_LENGTH_PAYLOAD_ON,
                    true, 0, 0, LORA_IQ_INVERSION_ON, 3000);
  Serial.printf("Radio: %s, %.1f MHz, SF%u BW%s, %d dBm\n", r.name, radioFrequencyHz(radioRegion, radioChannel) / 1e6,
                r.spreadingFactor, radioBandwidthText(r.bandwidth), r.powerDbm);
}

// One NETWORK page line: "US/CA 915.0MHz"
void radioSettingsText(char *out, size_t n)
{
  snprintf(out, n, "%s %.1fMHz", RADIO_REGIONS[radioRegion].name, radioFrequencyHz(radioRegion, radioChannel) / 1e6);
}
