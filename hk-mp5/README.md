# HK MP5 (9×19mm) Magazine Pouch

3D-printable magazine pouch for **standard HK MP5 9×19mm magazines** (30rd & 15rd curved steel/polymer magazines from HK, MKE, KCI, POF, Overwatch Precision, as well as straight MP5 9mm magazines), featuring an integrated **Double-Alpha (DAA) Lynx** belt link mount for quick competition swaps.

## Files
- [`mp5_mag_pouch.3mf`](mp5_mag_pouch.3mf) — Ready-to-slice 3MF mesh (millimeters, watertight manifold)
- [`mp5_mag_pouch.step`](mp5_mag_pouch.step) — Editable B-Rep STEP CAD model
- [`mp5_pouch_with_mag.3mf`](mp5_pouch_with_mag.3mf) — Assembly 3MF showing a 30rd curved HK MP5 magazine seated in the pouch
- [`mp5_pouch_with_mag.step`](mp5_pouch_with_mag.step) — Assembly STEP CAD model with 30rd curved magazine
- [`generate_mp5_pouch.py`](generate_mp5_pouch.py) — Parametric `build123d` CAD generator script
- [`generate_mp5_with_mag.py`](generate_mp5_with_mag.py) — Assembly & render generator script
- [`generate_mp5_idpa_simulation.py`](generate_mp5_idpa_simulation.py) — IDPA 42" DAA Lynx belt fit simulation script

## Design Features
- **Magazine Fit:** `37.8 × 23.6 mm` internal cavity (`2.2 mm` corner radius) with `0.45 mm` anti-friction guide ribs (`22.7 mm` rib-to-rib clamping span), `100 mm` upright height, flared top funnel, outer finger-grab scallop, and a `22 × 12 mm` bottom drain / cartridge-relief slot. The `37.8 mm` front-to-back clearance accommodates the standard 30rd curved MP5 magazine (~`1.6 mm` sagitta over `95 mm`) in either bullets-forward or bullets-rearward orientation.
- **XY-Plane C-Hoop Flexure + M4 Tension Clamp:** Full-height `4.0 mm` front spine split with an L-shaped floor relief channel and dual M4 clamp bosses (`Z = 28, 70 mm`) with counterbored socket-head recesses and captured M4 hex nut pockets.
- **Integrated DAA Lynx Belt Link Mount:**
  - Replaces one standard DAA Lynx link directly (`33.0 mm` pin-to-pin pitch, `38.7 mm` tall, `7.0 mm` thick, `Ø 3.15 mm` pin holes for `3.0 mm` DAA roll pins or `M3` quick-pins).
  - `4.5 mm` standoff neck allows adjacent Lynx links to articulate freely without hitting the pouch body.
  - Recessed `20 × 32 × 1.2 mm` pocket on the body-facing surface for adhesive-backed hook Velcro to engage the inner belt.

## Recommended Retention Hardware (Nuts & Bolts)
To secure the magazine and adjust draw tension via the dual front clamp bosses (`20.0 mm` boss span, `13.0 mm` clamping thickness between counterbore and nut pocket):
- **Recommended (Metric):** **2× `M4 × 16 mm`** (medium/firm tension) or **`M4 × 18 mm`** (medium/light tension) **Socket Head Cap Screws** + **2× `M4` Hex Nuts** (DIN 934, `7.0 mm` across-flats — drops straight into the `7.35 mm` captured hex pockets).
- **Vibration-Resistant Option:** **2× `M4 × 18 mm` or `M4 × 20 mm` SHCS** + **2× `M4` Nyloc Locknuts** (protrudes ~`1.5 mm` past the inner boss face, clear of the belt).
- **Imperial / Tool-Free:** **2× `#8-32 × 5/8"` (or `3/4"`) SHCS** with `#8-32` hex nuts + washers on the outer boss face, or `1/8"` (`3.2 mm`) elastic shock cord.

## Recommended Print Settings
- **Material:** ASA, ABS, PETG, or PETG-CF (avoid standard PLA for outdoor/hot-car use)
- **Orientation:** Upright (`Z = 0` on build plate)
- **Supports:** Touching build plate / tree supports under the small protruding Lynx clevis hinge ears only
- **Walls / Infill:** 4–5 perimeters (`0.4 mm` nozzle), 25–30% gyroid infill, `0.20 mm` layer height (~63 g filament)

## Previews
![HK MP5 Standalone Pouch](images/mp5_pouch_standalone.png)
![HK MP5 Pouch with 30rd Curved Magazine](images/mp5_pouch_with_magazine.png)
![IDPA 42-inch Lynx Belt Fit Simulation](images/mp5_idpa_lynx_simulation.png)
