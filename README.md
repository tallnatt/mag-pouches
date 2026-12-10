# 3D-Printable Competition Magazine Pouches (DAA Lynx Mount)

Parametric `build123d` CAD designs for 3D-printable OWB competition magazine pouches featuring an integrated **Double-Alpha (DAA) Lynx** belt link mount, an XY-plane C-hoop flexure spring with dual adjustable tension bosses, anti-friction retention ribs, and zero-overhang upright printability.

## Available Pouches

| Platform | Folder | Compatible Magazines | Internal Cavity | Weight (PETG) |
| :--- | :--- | :--- | :--- | :--- |
| **Grand Power Stribog SP10A3 (10mm)** | [`stribog-sp10a3/`](stribog-sp10a3/README.md) | Stribog SP10A3 (10mm), SP45A3 (.45), HK UMP .40 / .45 straight polymer mags | `42.2 × 30.2 × 108 mm` | ~75 g |
| **HK MP5 (9×19mm)** | [`hk-mp5/`](hk-mp5/README.md) | Standard HK MP5 30rd & 15rd curved steel/polymer (HK, MKE, KCI, POF) & straight MP5 9mm mags | `37.8 × 23.6 × 100 mm` | ~63 g |

## Shared Architecture
- **XY-Plane C-Hoop Flexure:** Full-height `4.0 mm` front spine split with an L-shaped floor relief channel so filament perimeters flex along their strongest axis without layer delamination.
- **Integrated DAA Lynx Belt Link Mount:** Direct drop-in replacement for one standard DAA Lynx link (`33.0 mm` pin-to-pin pitch, `38.7 mm` tall, `7.0 mm` thick, `Ø 3.15 mm` pin holes for `3.0 mm` DAA roll pins or `M3` quick-pins) with a `4.5 mm` standoff neck and a recessed `20 × 32 × 1.2 mm` hook Velcro pocket.
- **Multi-Pouch Spacing:** Use **1 Lynx link** between pouches (`19.2 mm` curved gap on a 42" belt) for compact carry, or **2 Lynx links** (`51.1 mm` gap) for maximum reload finger clearance.

## Recommended Retention Hardware (Nuts & Bolts)

Each pouch uses **2 screw + nut sets** through the dual front clamp bosses (`20.0 mm` total span, `Ø 4.4 mm` through-hole, `Ø 7.8 × 3.5 mm` outer counterbore, `7.35 mm` across-flats × `3.5 mm` deep inner captured hex nut pocket):

| Option | Bolt Size | Nut Size | Notes |
| :--- | :--- | :--- | :--- |
| **Metric (Recommended)** | **2× `M4 × 16 mm` or `M4 × 18 mm` Socket Head Cap Screws (SHCS)** (DIN 912) | **2× `M4` Hex Nuts** (DIN 934, `7.0 mm` AF, `3.2 mm` thick) | Drops directly into the captured hex pockets; `16 mm` sits flush at medium/firm tension, `18 mm` gives extra thread margin for lighter tension. |
| **Metric Locknut** | **2× `M4 × 18 mm` or `M4 × 20 mm` SHCS** | **2× `M4` Nyloc Locknuts** (DIN 985, `5.0 mm` thick) | Prevents backing out under recoil/movement; nut protrudes ~`1.5 mm` past the inner boss face (still clears the belt). |
| **Imperial Alternative** | **2× `#8-32 × 5/8"` or `3/4"` SHCS** | **2× `#8-32` Hex Nuts** + thin washer | Fits the `Ø 4.4 mm` bore (`#8-32` is `4.17 mm`), though standard `11/32"` (`8.73 mm`) imperial nuts are wider than the `7.35 mm` M4 hex pocket and sit outside the boss face. |
| **Tool-Free / Passive** | `1/8"` (`3.2 mm`) elastic shock cord or none | — | Loop shock cord through the `4.4 mm` bores and knot, or print as-is for light passive friction retention. |

## Recommended Print Settings
- **Material:** ASA, ABS, PETG, or PETG-CF (avoid standard PLA for outdoor or hot-car use)
- **Orientation:** Upright (`Z = 0` on build plate)
- **Supports:** Touching build plate / tree supports under the small protruding Lynx clevis hinge ears only
- **Walls / Infill:** 4–5 perimeters (`0.4 mm` nozzle), 25–30% gyroid infill, `0.20 mm` layer height
