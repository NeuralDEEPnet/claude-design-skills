# NDN Sky Facet: New York supercar, 1:24 print kit (r2)

Designed by Neural Deep Net. A blue New York supercar scale toy: smooth body, one-piece glass canopy, 32.6 mm turbine wheels that spin.

## What's in the kit

| Part | Qty | Size (mm) | Print orientation |
|---|---|---|---|
| Body | 1 | 187.5 × 80.2 × 44.5 | on its flat floor, as exported |
| Wheel | 4 | Ø32.6 × 14 | inner face (axle hole) down, turbine face up |
| Axle | 2 | 72.4 × 5 × 4 (double-D) | on a flat |

Files in `print/` are already in print orientation, sitting on Z = 0. The `.3mf` files are the ones to use; the `.stl` files are spares. `ndn-skyfacet_assembled_r2_1-24.glb` is the assembled car for viewers and Blender.

**No supports.** All three parts pass the layer check with 0 failing layers: nothing prints in mid-air. The wheel arches have 45° shoulders and a short flat bridge, and the mirrors have 45° undersides. Turn supports off.

## Recommended settings (Prusa MK4S / CORE One, 0.4 mm nozzle, PETG)

| | Body | Wheels | Axles |
|---|---|---|---|
| Profile | 0.20 mm STRUCTURAL | 0.15 mm QUALITY | 0.15 mm QUALITY |
| Perimeters | 3 | 3 | 5 |
| Infill | 12 % gyroid | 20 % gyroid | 100 % |
| Supports | off | off | off |
| Brim | no | no | yes, 3 mm (small contact area) |
| Material | blue PETG | black PETG | any PETG |

- PETG nozzle about 225 °C (AzureFilm Hyper Speed PETG). The stock profile's 250 °C is too hot. Use a satin or textured sheet, because PETG bonds too hard to smooth PEI.
- **Two-tone option:** add a filament change (M600) at **Z = 5.4 mm** on the body for the gloss-black lower body from the concept. The sill crease is modelled at exactly that height, so the colour line is crisp.
- Bambu Lab equivalent: 0.20 mm Strength (body), 0.16 mm Optimal (wheels and axles), same perimeters and infill, supports off.

## Fits (why the wheels spin)

| Interface | Value | Type |
|---|---|---|
| Axle Ø5.0 in body bore Ø5.7 | 0.35 mm per side | running clearance: the axle spins in the body |
| Axle double-D in wheel hole | 0.08 mm | press fit: the wheel locks onto the axle |
| Wheel inner face to body | 1.0 mm | side gap |
| Wheel to arch | 1.6 mm radial, 1.4 mm at top | arch clearance |

Checked in CAD: no part overlaps, and each axle and wheel set was rotated through 360° in 15° steps with zero contact.

## Assembly

1. Push an axle through the body bore. It should spin freely; if it is tight, run a 5.5–6 mm drill through the bore by hand.
2. Press a wheel onto each end (D flats aligned, turbine face outward) until it stops. The axle ends 0.4 mm short of the bottom of the wheel hole.
3. If a wheel is loose, add a drop of CA glue. If it won't go on, regenerate with `--fit 0.04`.

**Test first:** print one wheel and one axle (about 25 min) before the body. That proves the press fit and spin on your printer.

## Scale system (source/skyfacet.py)

`python3 skyfacet.py --scale 24 --run 0.35 --fit 0.08 --out out`

- The shape scales with the scale; fits, grooves, text depth and the glass inset stay in real millimetres.
- Minimums are clamped: axle 3–6 mm, groove ≥ 0.8 mm, spoke ≥ 1.6 mm, text ≥ 4 mm.

| Scale | Body length | Result |
|---|---|---|
| 1:18 | 250 mm | 0 fail layers; needs a diagonal placement on the MK4S, or a CORE One L / XL |
| 1:24 | 187.5 mm | **this kit**; 0 fail layers |
| 1:32 | 141 mm | 0 fail layers |
| 1:43 | 105 mm | 0 fail layers; wheel spokes are fine, so try a 0.25 mm nozzle |
| 1:64 | 70 mm | 0 fail layers; use a 0.25 mm nozzle |

`render.py` and `rast.c` make the preview images, and `plate.py` makes the print-plate view.

## Branding

"NDN" is engraved on the rear deck. "DESIGNED BY NEURAL DEEP NET" and "NDN SKY FACET 1:24" are engraved under the floor, mirrored so they read correctly from below. These are text in DejaVu Sans Bold: swap in the official Neural Deep Net logo outline when available.

## Check results (docs/audit_report.txt)

- Wheel and axle: CLEAN and PASS.
- Body: watertight; 0 failing layers. Its warnings are cosmetic: hairline gaps in the underside text, a sliver at the mirror roots, and thin knife edges at the arch lips. The slicer may drop these few square millimetres.
- Not sliced yet: the next step is a slice preview in PrusaSlicer.
