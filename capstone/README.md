# Capstone deliverables

This ramp was our senior capstone project at The Ohio State University (Capstone 4901, 2026) by
Michael Hayes, John Hinton, Matthew Miller and Parker Sizemore. This folder holds what we made for the class.

## Final poster

[![Adjustable Water Ski Ramp: final poster](final-poster.jpg)](Final%20Poster.pdf)

[PDF](Final%20Poster.pdf) · [PowerPoint](Final%20Poster.pptx)

Highlights:

- **Jack torque test:** lifting torque is linear in load, so a semi-trailer landing gear can lift the 1,800 lb
  ramp surface.
- **Bracket FEA:** factor of safety 6.1 (upper mounting bracket) and 5.0 (mounting bracket) under 5,000 lb plus a
  150 lb side load ([details](../hardware/brackets/fea/README.md)).
- **Weld coupon test:** the final welds held past the steel's yield in a 75-ton press.
- **Height change:** the ramp raised 6 in in 66 s, about 95% less time than adjusting it by hand.
- **Fault detection:** every safety check passed in hardware-in-the-loop simulation and on the real hardware.
- **LoRa range:** SF8 at 125 kHz gives a 9 dB SNR margin across the lake, with a 4 Hz link for up to 4 remotes.
  (Measured at SF8/125 kHz. The firmware now uses SF10/500 kHz for FCC compliance, about 1 dB less link budget.)

The satellite photo under the LoRa range map is Google Earth imagery (Imagery © Google), blurred in this public copy.
