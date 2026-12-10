# Grand Power Stribog SP10A3 (10mm) Magazine Pouch

3D-printable magazine pouch for the **Grand Power Stribog SP10A3 10mm** (UMP-pattern straight polymer magazines; also fits SP45A3 and HK UMP .40 / .45 straight magazines), featuring an integrated **Double-Alpha (DAA) Lynx** belt link mount for quick competition swaps.

## Files
- [`stribog_sp10a3_mag_pouch.3mf`](stribog_sp10a3_mag_pouch.3mf) — Ready-to-slice 3MF mesh (millimeters, watertight manifold)
- [`stribog_sp10a3_mag_pouch.step`](stribog_sp10a3_mag_pouch.step) — Editable B-Rep STEP CAD model
- [`generate_sp10a3_pouch.py`](generate_sp10a3_pouch.py) — Parametric `build123d` CAD generator script

## Design Features
- **Magazine Fit:** `42.2 × 30.2 mm` internal cavity with `0.45 mm` anti-friction guide ribs (`29.3 mm` rib-to-rib span), `108 mm` upright height, flared top funnel, outer finger-grab scallop, and a `26 × 14 mm` bottom drain / cartridge-relief slot.
- **XY-Plane C-Hoop Flexure + M4 Tension Clamp:** Full-height `4.0 mm` front spine split with an L-shaped floor relief channel and dual M4 clamp bosses (counterbored for socket-head cap screws with captured M4 hex nut pockets).
- **Integrated DAA Lynx Belt Link Mount:**
  - Replaces one standard DAA Lynx link directly (`33.0 mm` pin-to-pin pitch, `38.7 mm` tall, `7.0 mm` thick, `Ø 3.15 mm` pin holes for `3.0 mm` DAA roll pins or `M3` quick-pins).
  - `4.5 mm` standoff neck allows adjacent Lynx links to articulate freely without hitting the pouch body.
  - Recessed `20 × 32 × 1.2 mm` pocket on the body-facing surface for adhesive-backed hook Velcro to engage the inner belt.
- **Multi-Pouch Spacing:** Use **1 Lynx link** between pouches (`19.2 mm` curved gap on a 42" belt) for compact carry, or **2 Lynx links** (`51.1 mm` gap) for maximum reload finger clearance.

## Recommended Print Settings
- **Material:** ASA, ABS, PETG, or PETG-CF (avoid standard PLA for outdoor/hot-car use)
- **Orientation:** Upright (`Z = 0` on build plate)
- **Supports:** Touching build plate / tree supports under the small protruding Lynx clevis hinge ears only
- **Walls / Infill:** 4–5 perimeters (`0.4 mm` nozzle), 25–30% gyroid infill, `0.20 mm` layer height (~75 g filament)

## Previews
![Standalone Pouch](images/pouch_standalone.png)
![Pouch with 20rd SP10A3 Magazine](images/pouch_with_magazine.png)
![IDPA 42-inch Lynx Belt Fit Simulation](images/idpa_lynx_simulation.png)

---

# HK MP5 (9mm) Magazine Pouch

3D-printable magazine pouch duplicating the SP10A3 pouch architecture for **standard HK MP5 9×19mm magazines** (30rd & 15rd curved steel/polymer, MKE, KCI, POF, and straight MP5 9mm magazines), with the same integrated **Double-Alpha (DAA) Lynx** belt link mount.

## Files
- [`mp5_mag_pouch.3mf`](mp5_mag_pouch.3mf) — Ready-to-slice 3MF mesh (millimeters, watertight manifold)
- [`mp5_mag_pouch.step`](mp5_mag_pouch.step) — Editable B-Rep STEP CAD model
- [`generate_mp5_pouch.py`](generate_mp5_pouch.py) — Parametric `build123d` CAD generator script

## Design Differences for MP5 9mm
- **Magazine Fit:** `37.8 × 23.6 mm` internal cavity (`2.2 mm` corner radius) with `0.45 mm` anti-friction guide ribs (`22.7 mm` rib-to-rib span), `100 mm` upright height, flared top funnel, outer finger-grab scallop, and a `22 × 12 mm` bottom drain / cartridge-relief slot. Front-to-back `37.8 mm` clearance accommodates the standard 30rd MP5 curve (~1.6 mm sagitta over 95 mm) in either bullets-forward or bullets-rearward orientation.
- **Retention & Mount:** Identical XY-plane C-hoop flexure split (`4.0 mm` gap) with L-shaped floor relief, dual M4 clamp bosses (`Z = 28 mm, 70 mm`), and integrated DAA Lynx belt link mount (`33.0 mm` pin-to-pin, `38.7 mm` tall, `7.0 mm` thick, `Ø 3.15 mm` pin holes, `20 × 32 × 1.2 mm` Velcro recess).
- **Weight:** ~63 g filament (4 walls, 25% infill).

## Preview
![MP5 Standalone Pouch](images/mp5_pouch_standalone.png)

