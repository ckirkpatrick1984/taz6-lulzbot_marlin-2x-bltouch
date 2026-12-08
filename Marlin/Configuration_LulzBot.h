#ifndef CONFIGURATION_LULZBOT
#define CONFIGURATION_LULZBOT

/*

   If compiling from the command line:

      build-all-taz-toolheads.sh

   Else, if compiling using Arduino IDE, edit the "#define" lines below.

   Printer Model Choices:
      Gladiola_Mini                     // Lulzbot Mini (Gladiola)
      Gladiola_MiniLCD                  // Lulzbot Mini (Gladiola w/ LCD)
      Hibiscus_Mini2                    // Lulzbot Mini 2 (Hibiscus)
      Juniper_TAZ5                      // Lulzbot TAZ 5 (Juniper, Juniperberry, Juniperbush)
      Oliveoil_TAZ6                     // Lulzbot TAZ 6 (Oliveoil)
      Quiver_TAZPro                     // Lulzbot TAZ Pro (Quiver)

   Mini Toolhead Choices:
      Gladiola_SingleExtruder           // Standard Single Extruder (Gladiola)
      Albatross_Flexystruder            // Flexystruder (Albatross)
      Finch_Aerostruder                 // Titan Aerostruder v1 0.50 mm (Finch)

   TAZ Toolhead Choices:
      Tilapia_SingleExtruder            // Standard Single Extruder (Tilapia)
      Kanyu_Flexystruder                // Flexystruder (Kanyu)
      Opah_Moarstruder                  // Moarstruder (Opah)
      Javelin_DualExtruderV2            // Dual Extruder v2 (Javelin)
      Longfin_FlexyDually               // FlexyDually (Longfin)
      Yellowfin_DualExtruderV3          // Dual Extruder v3 (Yellowfin)

   Universal Toolheads (Mini/Mini 2/TAZ):
      CecropiaSilk_SingleExtruderAeroV2 // SE  | 0.5 mm (Aero v2)
      Goldenrod_HardenedExtruder        // HE  | 0.5 mm
      AchemonSphinx_SmallLayer          // SL  | 0.25 mm (Micro)
      BandedTiger_HardenedSteel         // HS  | 0.8 mm
      DingyCutworm_HardenedSteelPlus    // HS+ | 1.2 mm

   Quiver Toolhead Choices:
      Quiver_DualExtruder               // Standard Dual Aerostruder (Quiver)

*/

// If compiling using the Arduino IDE, remove the "//" from the following lines and
// set printer model and toolhead after the "LULZBOT_" and "TOOLHEAD_" respectively:

#define LULZBOT_Oliveoil_TAZ6
#define TOOLHEAD_Tilapia_SingleExtruder

// Project addition (not upstream LulzBot): this printer's stock
// electrical bed-washer probe has been replaced with a BLTouch.
// Comment this out to build the stock, unmodified Oliveoil_TAZ6
// configuration instead.
#define LULZBOT_USE_BLTOUCH

// Project addition (Overworld TAZ 6, 2026-12-08): the two Z motors are on
// separate drivers -- left motor on the Z driver (Z1), right motor on the
// otherwise unused E1 driver (Z2) -- so G34 can level the X gantry with the
// BLTouch. Needs the BLTouch, and the rewired harness: with both motors still
// on the Z header, G34 would move only one side's driver and nothing else.
#if defined(LULZBOT_USE_BLTOUCH)
  #define LULZBOT_USE_Z2_ON_E1
#endif

#endif /* CONFIGURATION_LULZBOT */
