# Grand Power Stribog SP10A3 (10mm) Magazine Pouch

3D-printable magazine pouch for the **Grand Power Stribog SP10A3 10mm** (UMP-pattern straight polymer magazines; also fits SP45A3 and HK UMP .40 / .45 straight magazines), featuring an integrated **Double-Alpha (DAA) Lynx** belt link mount for quick competition swaps.

## Files
- [`stribog_sp10a3_mag_pouch.3mf`](stribog_sp10a3_mag_pouch.3mf) — Ready-to-slice 3MF mesh (millimeters, watertight manifold)
- [`stribog_sp10a3_mag_pouch.step`](stribog_sp10a3_mag_pouch.step) — Editable B-Rep STEP CAD model
- [`generate_sp10a3_pouch.py`](generate_sp10a3_pouch.py) — Parametric `build123d` CAD generator script

## Design Features
- **Magazine Fit:** `42.2 × 30.2 mm` internal cavity (`3.0 mm` corner radius) with `0.45 mm` anti-friction guide ribs (`29.3 mm` rib-to-rib span), `108 mm` upright height, flared top funnel, outer finger-grab scallop, and a `26 × 14 mm` bottom drain / cartridge-relief slot.
- **XY-Plane C-Hoop Flexure + M4 Tension Clamp:** Full-height `4.0 mm` front spine split with an L-shaped floor relief channel and dual M4 clamp bosses (`Z = 30, 74 mm`) with counterbored socket-head recesses and captured M4 hex nut pockets.
- **Integrated DAA Lynx Belt Link Mount:**
  - Replaces one standard DAA Lynx link directly (`33.0 mm` pin-to-pin pitch, `38.7 mm` tall, `7.0 mm` thick, `Ø 3.15 mm` pin holes for `3.0 mm` DAA roll pins or `M3` quick-pins).
  - `4.5 mm` standoff neck allows adjacent Lynx links to articulate freely without hitting the pouch body.
  - Recessed `20 × 32 × 1.2 mm` pocket on the body-facing surface for adhesive-backed hook Velcro to engage the inner belt.
- **Multi-Pouch Spacing:** Use **1 Lynx link** between pouches (`19.2 mm` curved gap on a 42" belt) for compact carry, or **2 Lynx links** (`51.1 mm` gap) for maximum reload finger clearance.

## Recommended Retention Hardware (Nuts & Bolts)
To secure the magazine and adjust draw tension via the dual front clamp bosses (`20.0 mm` boss span, `13.0 mm` clamping thickness between counterbore and nut pocket):
- **Recommended (Metric):** **2× `M4 × 16 mm`** (medium/firm tension) or **`M4 × 18 mm`** (medium/light tension) **Socket Head Cap Screws** + **2× `M4` Hex Nuts** (DIN 934, `7.0 mm` across-flats — drops straight into the `7.35 mm` captured hex pockets).
- **Vibration-Resistant Option:** **2× `M4 × 18 mm` or `M4 × 20 mm` SHCS** + **2× `M4` Nyloc Locknuts** (protrudes ~`1.5 mm` past the inner boss face, clear of the belt).
- **Imperial / Tool-Free:** **2× `#8-32 × 5/8"` (or `3/4"`) SHCS** with `#8-32` hex nuts + washers on the outer boss face, or `1/8"` (`3.2 mm`) elastic shock cord.

## Recommended Print Settings
- **Material:** ASA, ABS, PETG, or PETG-CF (avoid standard PLA for outdoor/hot-car use)
- **Orientation:** Upright (`Z = 0` on build plate)
- **Supports:** Touching build plate / tree supports under the small protruding Lynx clevis hinge ears only
- **Walls / Infill:** 4–5 perimeters (`0.4 mm` nozzle), 25–30% gyroid infill, `0.20 mm` layer height (~75 g filament)

## Previews
![Standalone Pouch](images/pouch_standalone.png)
![Pouch with 20rd SP10A3 Magazine](images/pouch_with_magazine.png)
![IDPA 42-inch Lynx Belt Fit Simulation](images/idpa_lynx_simulation.png)
