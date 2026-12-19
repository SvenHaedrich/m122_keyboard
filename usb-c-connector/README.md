# USB-C Feedthrough

The IBM M122 comes with a special plastic part that keeps the spiral cable in place.
The part described here replaces the original spiral cable feedthrough with a USB-C connector.

![Original Part](original_part.png)

## Files

Provided are standard 3D-CAD files.

![FreeCAD Render](freecad_render.png)

## Additional Part

For the USB-C connector itself a PCB is required. I used one available via Amazon:
RUNCCI-YUN USB C breakout board to DIP PCB - where it is sold in packs of 10 pieces.

![USB C Connector PCB](usbc_pcb.png)

## Usage

First the PCB carrying the USB-C connector needs some soldering.

- Shield (SH) and GND (G) need to be connected.
- A 5k1 ohm resistor has to connect CC1 and GND (G).
The PCB does not connect CC2, so you might need to match orientation when a USB-C to USB-C cable is used.

Connect the USB-C connector PCB to the USB extension connector (J2) of the keyboard interface PCB.

- SH has to connect to GND (1) of the keyboard PCB.
- D+ has to connect to USB_D+ (2) of the keyboard PCB.
- D- has to connect to USB_D- (3) of the keyboard PCB.
- V has to connect to VBUS (4) of the keyboard PCB.

Make sure that the wire connections are twisted but keep polarity correct.
The USB-C PCB is held in place by two M2 screws and M2 nuts.

![Mounted](in_place.png)
