#!/usr/bin/env python3
"""
Parametric CAD generator for a 3D-printable magazine pouch for the
standard HK MP5 9x19mm curved magazine (30rd / 15rd steel & polymer;
also fits MKE, KCI, POF, and straight MP5 9mm magazines).

Duplicates the Grand Power Stribog SP10A3 pouch architecture:
  - Prints upright on Z=0 (supports only under the small Lynx clevis ears).
  - XY-plane C-hoop flexure spring with bottom floor relief slot (continuous filament
    path along bending axis -> zero layer-delamination risk).
  - Dual M4 / #8-32 adjustable tension clamp bosses with captured M4 hex nut pockets
    and recessed socket-head counterbores (also works passively without screws or with
    1/8" shock cord).
  - Internal smooth lead-in flared funnel + rounded anti-friction retention guide ribs.
  - Centered bottom drain & top-cartridge relief slot so rounds never press against
    the pouch floor.
  - Integrated Double-Alpha (DAA) Lynx belt link mount (33.0 mm pin-to-pin, 38.7 mm tall,
    7.0 mm thick, Ø3.15 mm pin holes, recessed 20 x 32 mm Velcro pocket).

Outputs:
  - mp5_mag_pouch.3mf  (ready-to-slice 3MF in millimeters)
  - mp5_mag_pouch.step (editable B-Rep CAD file)
  - Multi-view shaded render for visual verification
"""

import math
import os
import zipfile
import xml.etree.ElementTree as ET
from build123d import (
    BuildPart,
    BuildSketch,
    Plane,
    Mode,
    Locations,
    RectangleRounded,
    Rectangle,
    SlotOverall,
    Circle,
    RegularPolygon,
    Polygon,
    Text,
    FontStyle,
    Align,
    extrude,
    loft,
    fillet,
    chamfer,
    export_step,
    export_stl,
    Mesher,
    Unit,
    GeomType,
)


def build_pouch():
    # -------------------------------------------------------------------------
    # Key Parametric Dimensions (all in mm)
    # -------------------------------------------------------------------------
    # Standard HK MP5 9mm magazine body: ~22.6 mm (Y) x 35.5 mm (X), curved (~1.6 mm
    # sagitta over 95 mm pouch depth). 37.8 mm X clearance allows smooth insertion
    # bullets-forward or bullets-rearward for both 30rd curved and 15rd/straight mags.
    cav_x = 37.8          # Front-to-back interior clearance
    cav_y = 23.6          # Side-to-side interior clearance (+1.0 mm nominal)
    cav_r = 2.2           # Internal corner fillet radius (matches steel MP5 mag)

    wall = 3.6            # Main pouch wall thickness (9 perimeters @ 0.4 mm nozzle)
    out_x = cav_x + 2 * wall   # 45.0 mm
    out_y = cav_y + 2 * wall   # 30.8 mm
    out_r = cav_r + wall       # 5.8 mm

    height = 100.0        # Total upright pouch height (holds ~45% of 30rd MP5 mag)
    floor_t = 5.0         # Bottom floor thickness

    # Top flared funnel lip
    flare_z0 = 88.0       # Start of outer 45-deg bevel for flared collar
    flare_z1 = 92.0       # Start of internal funnel expansion
    flare_out_add = 2.0   # Extra outer wall radius at top rim
    flare_in_add = 2.2    # Internal funnel expansion per side at top rim

    # C-hoop flexure split & dual M4 retention bosses (+X front spine)
    split_gap = 4.0       # Vertical flex gap width (Y in [-2, +2])
    boss_z_list = [28.0, 70.0]
    boss_protrude = 11.5  # Protrusion past outer +X wall
    boss_y_outer = 10.0   # Outer half-width of boss ears (Y from 2 to 10, -10 to -2)
    boss_h = 14.0         # Vertical flat height of each boss
    boss_bolt_x = out_x / 2 + 5.8  # X center of M4 bolts (22.5 + 5.8 = 28.3 mm)
    m4_hole_d = 4.4       # M4 / #8-32 clearance hole
    m4_cbore_d = 7.8      # Socket-head cap screw counterbore diameter
    m4_cbore_depth = 3.5  # Counterbore depth from +Y boss face
    m4_nut_af = 7.35      # M4 hex nut across-flats (7.0 mm nominal + 0.35 mm print tol)
    m4_nut_depth = 3.5    # Captured hex nut pocket depth from -Y boss face

    # Integrated Double-Alpha (DAA) Lynx Belt Link Mount (-Y body side)
    # Replaces one Lynx link directly (33.0 mm pin-to-pin, 38.7 mm tall, 7.0 mm thick)
    lynx_pin_pitch = 33.0     # Center-to-center pin spacing along X (pins at -16.5, +16.5)
    lynx_h = 38.7             # Standard DAA Lynx link height (Z)
    lynx_t = 7.0              # Standard DAA Lynx link thickness off pad (Y)
    lynx_standoff = 4.5       # Standoff neck behind pouch body so adjacent links articulate
    lynx_pin_d = 3.15         # Through-hole for 3.0 mm DAA Lynx roll pin or M3 quick-pin
    lynx_z_mid = 50.0         # Vertical center of the Lynx link on the pouch

    # Internal anti-friction / retention guide ribs
    rib_xs = [-9.0, 9.0]
    rib_w = 4.0
    rib_protrude = 0.45   # Reduces rib-to-rib Y span to 23.6 - 0.9 = 22.7 mm
    rib_z0 = 9.0
    rib_z1 = 86.0

    with BuildPart() as pouch:
        # ---------------------------------------------------------------------
        # 1. Outer Body Shell + Flared Top Collar (Lofted, zero overhang > 45 deg)
        # ---------------------------------------------------------------------
        with BuildSketch(Plane.XY) as sk_base:
            RectangleRounded(out_x, out_y, out_r)
        extrude(sk_base.sketch, amount=flare_z0)

        with BuildSketch(Plane.XY.offset(flare_z0)) as sk_f0:
            RectangleRounded(out_x, out_y, out_r)
        with BuildSketch(Plane.XY.offset(flare_z0 + 3.0)) as sk_f1:
            RectangleRounded(
                out_x + 2 * flare_out_add,
                out_y + 2 * flare_out_add,
                out_r + flare_out_add,
            )
        loft([sk_f0.sketch, sk_f1.sketch])

        with BuildSketch(Plane.XY.offset(flare_z0 + 3.0)) as sk_top:
            RectangleRounded(
                out_x + 2 * flare_out_add,
                out_y + 2 * flare_out_add,
                out_r + flare_out_add,
            )
        extrude(sk_top.sketch, amount=height - (flare_z0 + 3.0))

        # ---------------------------------------------------------------------
        # 2. Integrated DAA Lynx Belt Link Mount (-Y Body Side)
        #    Direct drop-in replacement for one DAA Lynx link:
        #    33.0 mm pin-to-pin, 38.7 mm tall, 7.0 mm thick, Ø3.15 mm pin holes
        # ---------------------------------------------------------------------
        y_back = -out_y / 2.0                           # -15.4
        y_link_front = y_back - lynx_standoff           # -19.9
        y_link_back = y_link_front - lynx_t             # -26.9 (body-facing Velcro side)
        y_pin = (y_link_front + y_link_back) / 2.0      # -23.4

        z_l0 = lynx_z_mid - lynx_h / 2.0                # 30.65
        z_l1 = lynx_z_mid + lynx_h / 2.0                # 69.35

        # Standoff neck connecting pouch back (-15.4) to Lynx link (-19.9)
        # Includes a 45-deg bottom gusset for support-free strength
        neck_w = 24.0
        with BuildSketch(Plane.YZ.offset(-neck_w / 2.0)) as sk_neck:
            Polygon(
                (y_back + 1.5, z_l0 - lynx_standoff - 2.0),
                (y_back, z_l0 - lynx_standoff - 2.0),
                (y_link_front - 1.5, z_l0),
                (y_link_front - 1.5, z_l1),
                (y_back, z_l1 + 2.0),
                (y_back + 1.5, z_l1 + 2.0),
            )
        extrude(sk_neck.sketch, amount=neck_w)

        # Central Lynx link body (X from -12.5 to +12.5)
        link_body_w = 25.0
        with BuildSketch(Plane.XY.offset(z_l0)) as sk_link_body:
            with Locations((0.0, y_pin)):
                Rectangle(link_body_w, lynx_t)
        extrude(sk_link_body.sketch, amount=lynx_h)

        # Female clevis ears on -X end (pin center at X = -16.5 mm)
        pin_x_fem = -lynx_pin_pitch / 2.0               # -16.5
        ear_h = 12.5
        knuckle_r = lynx_t / 2.0                        # 3.5 mm
        for z_ear_start in (z_l0, z_l1 - ear_h):
            with BuildSketch(Plane.XY.offset(z_ear_start)) as sk_ear:
                with Locations((pin_x_fem + 2.5, y_pin)):
                    Rectangle(5.0, lynx_t)
                with Locations((pin_x_fem, y_pin)):
                    Circle(knuckle_r)
            extrude(sk_ear.sketch, amount=ear_h)

        # Male center tongue on +X end (pin center at X = +16.5 mm)
        pin_x_male = lynx_pin_pitch / 2.0               # +16.5
        tongue_h = 12.7
        z_tongue_start = lynx_z_mid - tongue_h / 2.0
        with BuildSketch(Plane.XY.offset(z_tongue_start)) as sk_tongue:
            with Locations((pin_x_male - 2.5, y_pin)):
                Rectangle(5.0, lynx_t)
            with Locations((pin_x_male, y_pin)):
                Circle(knuckle_r)
        extrude(sk_tongue.sketch, amount=tongue_h)

        # Drill Ø3.15 mm vertical roll-pin / quick-pin holes through both hinge ends
        for px in (pin_x_fem, pin_x_male):
            with BuildSketch(Plane.XY.offset(z_l0 - 1.0)) as sk_pin:
                with Locations((px, y_pin)):
                    Circle(lynx_pin_d / 2.0)
            extrude(sk_pin.sketch, amount=lynx_h + 2.0, mode=Mode.SUBTRACT)

        # Recessed Velcro tape pocket on the body-facing (-Y) surface of the Lynx link
        # Sized for 20 x 32 mm adhesive hook Velcro pad (1.2 mm deep, 45-deg top/bottom chamfers)
        velcro_w = 20.0
        velcro_depth = 1.2
        velcro_z0 = z_l0 + 3.35
        velcro_z1 = z_l1 - 3.35
        with BuildSketch(Plane.YZ.offset(-velcro_w / 2.0)) as sk_velcro:
            Polygon(
                (y_link_back - 0.5, velcro_z0),
                (y_link_back + velcro_depth, velcro_z0 + velcro_depth),
                (y_link_back + velcro_depth, velcro_z1 - velcro_depth),
                (y_link_back - 0.5, velcro_z1),
            )
        extrude(sk_velcro.sketch, amount=velcro_w, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 3. Dual Adjustable M4 Retention Bosses (+X Front Spine)
        #    45-deg self-supporting underside gussets -> zero supports!
        # ---------------------------------------------------------------------
        x_front = out_x / 2.0                           # +22.5
        x_boss_tip = x_front + boss_protrude            # +34.0
        boss_span_y = 2 * boss_y_outer                  # 20.0 mm (split cut later)

        for bz in boss_z_list:
            z_b0 = bz - boss_h / 2.0
            z_b1 = bz + boss_h / 2.0
            z_gusset_bot = z_b0 - boss_protrude         # 45-deg bottom chamfer
            z_top_cham = z_b1 + 3.5                     # Gentle top taper

            with BuildSketch(Plane.XZ.offset(-boss_y_outer)) as sk_boss:
                Polygon(
                    (x_front - 2.0, z_gusset_bot),
                    (x_front, z_gusset_bot),
                    (x_boss_tip, z_b0),
                    (x_boss_tip, z_b1),
                    (x_front, z_top_cham),
                    (x_front - 2.0, z_top_cham),
                )
            extrude(sk_boss.sketch, amount=boss_span_y)

        # Fillet outer front vertical edges of the bosses
        boss_tip_edges = [
            e for e in pouch.edges()
            if e.geom_type == GeomType.LINE
            and abs(e.center().X - x_boss_tip) < 0.2
            and abs(abs(e.center().Y) - boss_y_outer) < 0.2
        ]
        if boss_tip_edges:
            fillet(boss_tip_edges, radius=2.0)

        # ---------------------------------------------------------------------
        # 4. Subtract Interior Magazine Cavity + Flared Funnel Lead-In
        # ---------------------------------------------------------------------
        with BuildSketch(Plane.XY.offset(floor_t)) as sk_cav:
            RectangleRounded(cav_x, cav_y, cav_r)
        extrude(sk_cav.sketch, amount=flare_z1 - floor_t, mode=Mode.SUBTRACT)

        with BuildSketch(Plane.XY.offset(flare_z1)) as sk_cf0:
            RectangleRounded(cav_x, cav_y, cav_r)
        with BuildSketch(Plane.XY.offset(height + 0.2)) as sk_cf1:
            RectangleRounded(
                cav_x + 2 * flare_in_add,
                cav_y + 2 * flare_in_add,
                cav_r + flare_in_add,
            )
        loft([sk_cf0.sketch, sk_cf1.sketch], mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 5. Add Internal Anti-Friction / Retention Guide Ribs (Smooth Ramps)
        # ---------------------------------------------------------------------
        for rx in rib_xs:
            for side in (-1, 1):
                y_wall = side * (cav_y / 2.0)
                y_tip = side * (cav_y / 2.0 - rib_protrude)
                with BuildSketch(Plane.YZ.offset(rx - rib_w / 2.0)) as sk_rib:
                    Polygon(
                        (y_wall + side * 0.8, rib_z0 - 2.0),
                        (y_tip, rib_z0 + 2.0),
                        (y_tip, rib_z1 - 6.0),
                        (y_wall + side * 0.8, rib_z1 + 2.0),
                    )
                extrude(sk_rib.sketch, amount=rib_w)

        # ---------------------------------------------------------------------
        # 6. Bottom Floor Drainage & Top-Cartridge Clearance Slot
        # ---------------------------------------------------------------------
        with BuildSketch(Plane.XY.offset(-1.0)) as sk_drain:
            SlotOverall(22.0, 12.0)
        extrude(sk_drain.sketch, amount=floor_t + 2.0, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 7. XY-Plane C-Hoop Flex Split (+X Front Wall + Floor Relief Slot)
        #    Allows continuous XY filament perimeters to flex smoothly!
        # ---------------------------------------------------------------------
        with BuildSketch(Plane.XY.offset(-1.0)) as sk_split:
            with Locations((out_x / 2.0 + 2.0, 0.0)):
                Rectangle(boss_protrude + wall + 12.0, split_gap)
        extrude(sk_split.sketch, amount=height + 4.0, mode=Mode.SUBTRACT)

        # Floor flex relief channel along +Y inner wall edge (from +X split back to X=-12)
        # Terminates in a smooth R=2.0 circular stress-relief hole
        relief_w = 2.8
        relief_y_center = cav_y / 2.0 - relief_w / 2.0   # +10.4 mm
        with BuildSketch(Plane.XY.offset(-1.0)) as sk_floor_relief:
            with Locations((cav_x / 2.0 - 2.0, relief_y_center / 2.0)):
                Rectangle(4.5, relief_y_center + relief_w / 2.0)
            with Locations((3.5, relief_y_center)):
                Rectangle(cav_x - 7.0, relief_w)
            with Locations((-12.0, relief_y_center)):
                Circle(2.0)
        extrude(sk_floor_relief.sketch, amount=floor_t + 1.5, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 8. M4 Retention Bolt Holes, Socket-Head Counterbores & Hex Nut Traps
        #    Explicit planes: +Y = outer (away from body), -Y = inner (body side)
        # ---------------------------------------------------------------------
        for bz in boss_z_list:
            bolt_plane = Plane(
                origin=(boss_bolt_x, -boss_y_outer - 1.0, bz),
                x_dir=(1, 0, 0),
                z_dir=(0, 1, 0),
            )
            with BuildSketch(bolt_plane) as sk_bolt:
                Circle(m4_hole_d / 2.0)
            extrude(sk_bolt.sketch, amount=boss_span_y + 2.0, mode=Mode.SUBTRACT)

            cb_plane = Plane(
                origin=(boss_bolt_x, boss_y_outer + 1.0, bz),
                x_dir=(-1, 0, 0),
                z_dir=(0, -1, 0),
            )
            with BuildSketch(cb_plane) as sk_cb:
                Circle(m4_cbore_d / 2.0)
            extrude(sk_cb.sketch, amount=m4_cbore_depth + 1.0, mode=Mode.SUBTRACT)

            nut_radius = m4_nut_af / math.sqrt(3.0)
            nut_plane = Plane(
                origin=(boss_bolt_x, -boss_y_outer - 1.0, bz),
                x_dir=(1, 0, 0),
                z_dir=(0, 1, 0),
            )
            with BuildSketch(nut_plane) as sk_nut:
                RegularPolygon(radius=nut_radius, side_count=6, rotation=30.0)
            extrude(sk_nut.sketch, amount=m4_nut_depth + 1.0, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 9. Ergonomic Outer (+Y) Top Thumb/Finger Grab Scallop
        # ---------------------------------------------------------------------
        scallop_r = 14.5
        scallop_z_center = height + 7.0   # Dips 7.5 mm below the 100 mm rim
        scallop_plane = Plane(
            origin=(0.0, cav_y / 2.0 - 2.0, scallop_z_center),
            x_dir=(-1, 0, 0),
            z_dir=(0, 1, 0),
        )
        with BuildSketch(scallop_plane) as sk_scallop:
            Circle(scallop_r)
        extrude(sk_scallop.sketch, amount=wall + flare_out_add + 6.0, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 10. Exterior Tactical Styling: Grip Flutes & Recessed Identification
        # ---------------------------------------------------------------------
        y_outer_face = out_y / 2.0
        for fz in [20.0, 29.0, 38.0]:
            with BuildSketch(Plane.YZ.offset(-12.5)) as sk_flute:
                Polygon(
                    (y_outer_face + 1.0, fz - 1.8),
                    (y_outer_face - 0.8, fz - 1.0),
                    (y_outer_face - 0.8, fz + 1.0),
                    (y_outer_face + 1.0, fz + 1.8),
                )
            extrude(sk_flute.sketch, amount=25.0, mode=Mode.SUBTRACT)

        # Recessed "MP5" + "9MM" text on outer +Y wall (0.7 mm deep)
        text_plane = Plane(origin=(0.0, y_outer_face, 63.0), x_dir=(-1, 0, 0), z_dir=(0, 1, 0))
        with BuildSketch(text_plane) as sk_txt1:
            Text(
                "MP5",
                font_size=7.0,
                font="DejaVu Sans",
                font_style=FontStyle.BOLD,
                align=(Align.CENTER, Align.CENTER),
            )
        extrude(sk_txt1.sketch, amount=-0.7, mode=Mode.SUBTRACT)

        text_plane2 = Plane(origin=(0.0, y_outer_face, 53.5), x_dir=(-1, 0, 0), z_dir=(0, 1, 0))
        with BuildSketch(text_plane2) as sk_txt2:
            Text(
                "9MM",
                font_size=5.2,
                font="DejaVu Sans",
                font_style=FontStyle.BOLD,
                align=(Align.CENTER, Align.CENTER),
            )
        extrude(sk_txt2.sketch, amount=-0.7, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 11. Subtle Bottom Outer Chamfer (0.6 mm anti-elephant's-foot bevel)
        # ---------------------------------------------------------------------
        bot_outer_edges = [
            e for e in pouch.edges()
            if abs(e.center().Z) < 0.05
            and (
                abs(e.center().Y) > cav_y / 2.0 + 1.0
                or e.center().X < -cav_x / 2.0 - 1.0
            )
        ]
        if bot_outer_edges:
            try:
                chamfer(bot_outer_edges, length=0.6)
            except Exception as exc:
                print(f"Note: skipped partial bottom chamfer ({exc})")

    return pouch.part


def write_clean_3mf(part, stl_path, out_3mf_path):
    """
    Export the build123d part to a clean, standards-compliant 3MF file (in millimeters)
    with explicit metadata and verified watertight manifold mesh.
    """
    export_stl(part, stl_path, tolerance=0.02, angular_tolerance=0.05)

    mesher = Mesher(unit=Unit.MM)
    part.label = "MP5_9mm_Mag_Pouch"
    mesher.add_shape(part)
    mesher.add_meta_data(
        name_space="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        name="Title",
        value="HK MP5 9mm Magazine Pouch (DAA Lynx Mount)",
        metadata_type="xs:string",
        must_preserve=False,
    )
    mesher.add_meta_data(
        name_space="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        name="Description",
        value="OWB magazine pouch for standard HK MP5 9x19mm magazines (curved & straight) with an integrated Double-Alpha Lynx belt link mount (33.0 mm pin-to-pin, 38.7 mm tall, 3.15 mm pin holes, recessed Velcro pocket), XY-plane C-hoop flexure retention, and dual M4 adjustable tension clamp.",
        metadata_type="xs:string",
        must_preserve=False,
    )
    mesher.write(out_3mf_path)


def _rasterize_view(verts, faces, normals, elev_deg, azim_deg, width=720, height=640):
    """Fast pure-NumPy Z-buffered orthographic triangle rasterizer (zero sorting artifacts)."""
    import numpy as np

    elev = math.radians(elev_deg)
    azim = math.radians(azim_deg)
    cam_dir = np.array([
        math.cos(elev) * math.cos(azim),
        math.cos(elev) * math.sin(azim),
        math.sin(elev),
    ])
    world_up = np.array([0.0, 0.0, 1.0])
    if abs(np.dot(cam_dir, world_up)) > 0.98:
        world_up = np.array([0.0, 1.0, 0.0])
    right = np.cross(world_up, cam_dir)
    right /= np.linalg.norm(right)
    up = np.cross(cam_dir, right)
    up /= np.linalg.norm(up)

    center = (verts.min(axis=0) + verts.max(axis=0)) * 0.5
    v_centered = verts - center

    u = v_centered @ right
    v = v_centered @ up
    d = v_centered @ cam_dir

    face_facing = normals @ cam_dir
    vis = face_facing > -0.02
    f_vis = faces[vis]
    n_vis = normals[vis]

    l_key = right * 0.45 + up * 0.55 + cam_dir * 0.70
    l_key /= np.linalg.norm(l_key)
    l_fill = -right * 0.6 + up * 0.3 + cam_dir * 0.5
    l_fill /= np.linalg.norm(l_fill)
    shade = (
        0.24
        + 0.62 * np.clip(n_vis @ l_key, 0.0, 1.0)
        + 0.22 * np.clip(n_vis @ l_fill, 0.0, 1.0)
    )
    base_rgb = np.array([86.0, 100.0, 118.0])
    colors = np.clip(base_rgb[None, :] * (shade[:, None] * 1.45), 0, 255).astype(np.uint8)

    span = max(u.max() - u.min(), v.max() - v.min()) * 1.18
    scale = min(width, height) / span
    px = (u * scale + width * 0.5).astype(np.float32)
    py = (-v * scale + height * 0.5).astype(np.float32)
    pz = d.astype(np.float32)

    img = np.full((height, width, 3), (20, 24, 31), dtype=np.uint8)
    zbuf = np.full((height, width), -1e9, dtype=np.float32)

    x0 = px[f_vis[:, 0]]; y0 = py[f_vis[:, 0]]; z0 = pz[f_vis[:, 0]]
    x1 = px[f_vis[:, 1]]; y1 = py[f_vis[:, 1]]; z1 = pz[f_vis[:, 1]]
    x2 = px[f_vis[:, 2]]; y2 = py[f_vis[:, 2]]; z2 = pz[f_vis[:, 2]]

    area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)

    for i in range(len(f_vis)):
        a = area[i]
        if abs(a) < 1e-4:
            continue
        min_x = max(0, int(math.floor(min(x0[i], x1[i], x2[i]))))
        max_x = min(width - 1, int(math.ceil(max(x0[i], x1[i], x2[i]))))
        min_y = max(0, int(math.floor(min(y0[i], y1[i], y2[i]))))
        max_y = min(height - 1, int(math.ceil(max(y0[i], y1[i], y2[i]))))
        if min_x > max_x or min_y > max_y:
            continue

        xs = np.arange(min_x, max_x + 1, dtype=np.float32)[None, :] + 0.5
        ys = np.arange(min_y, max_y + 1, dtype=np.float32)[:, None] + 0.5

        w0 = ((x1[i] - xs) * (y2[i] - ys) - (y1[i] - ys) * (x2[i] - xs)) / a
        w1 = ((x2[i] - xs) * (y0[i] - ys) - (y2[i] - ys) * (x0[i] - xs)) / a
        w2 = 1.0 - w0 - w1

        mask = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(mask):
            continue

        z_interp = w0 * z0[i] + w1 * z1[i] + w2 * z2[i]
        sub_z = zbuf[min_y : max_y + 1, min_x : max_x + 1]
        upd = mask & (z_interp > sub_z)
        if np.any(upd):
            sub_z[upd] = z_interp[upd]
            img[min_y : max_y + 1, min_x : max_x + 1][upd] = colors[i]

    return img


def validate_and_render(stl_path, out_3mf_path, preview_path):
    import numpy as np
    import trimesh
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with zipfile.ZipFile(out_3mf_path, "r") as zf:
        names = zf.namelist()
        print("3MF archive contents:", names)
        model_xml = [n for n in names if n.endswith(".model")][0]
        root = ET.fromstring(zf.read(model_xml))
        unit_attr = root.attrib.get("unit", "unknown")
        print(f"3MF model XML: {model_xml}, unit={unit_attr}")

    scene_or_mesh = trimesh.load(out_3mf_path)
    if isinstance(scene_or_mesh, trimesh.Scene):
        meshes = list(scene_or_mesh.geometry.values())
        mesh = trimesh.util.concatenate(meshes)
    else:
        mesh = scene_or_mesh

    bounds = mesh.bounds
    extents = mesh.extents
    print(f"Mesh vertices: {len(mesh.vertices):,}, faces: {len(mesh.faces):,}")
    print(f"Bounding box min: {np.round(bounds[0], 2)} mm")
    print(f"Bounding box max: {np.round(bounds[1], 2)} mm")
    print(f"Overall extents (X x Y x Z): {extents[0]:.2f} x {extents[1]:.2f} x {extents[2]:.2f} mm")
    print(f"Watertight: {mesh.is_watertight}")
    print(f"Winding consistent: {mesh.is_winding_consistent}")
    print(f"Volume: {mesh.volume / 1000.0:.2f} cm^3")
    est_weight_petg = (mesh.volume / 1000.0) * 1.27
    print(f"Estimated weight (100% solid PETG): {est_weight_petg:.1f} g (~{est_weight_petg * 0.72:.0f} g at 4 walls / 25% infill)")

    assert mesh.is_watertight, "ERROR: Mesh is not watertight!"
    assert mesh.is_winding_consistent, "ERROR: Mesh winding is not consistent!"
    assert abs(bounds[0][2]) < 0.05, f"ERROR: Model does not rest on Z=0 (min Z={bounds[0][2]})"

    os.makedirs(os.path.dirname(preview_path), exist_ok=True)
    verts = mesh.vertices
    faces = mesh.faces
    v0 = verts[faces[:, 0]]
    v1 = verts[faces[:, 1]]
    v2 = verts[faces[:, 2]]
    normals = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(norms, 1e-12)

    views = [
        ("Front-Outer 3/4 (M4 Clamp, Scallop & Markings)", 22, 55),
        ("Rear-Belt 3/4 (DAA Lynx Link Clevis & Velcro Recess)", 22, -50),
        ("Top-Down (Flared Funnel, Ribs & Lynx Link Standoff)", 72, 35),
        ("Bottom-Up (Drain Slot & XY Floor Flex Relief)", -72, 35),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13, 11.5), dpi=150, facecolor="#14181f")
    for ax, (title, elev, azim) in zip(axes.flat, views):
        img = _rasterize_view(verts, faces, normals, elev, azim, width=680, height=600)
        ax.imshow(img)
        ax.set_title(title, color="#e6edf3", fontsize=11, pad=8, fontweight="bold")
        ax.axis("off")

    plt.suptitle(
        "HK MP5 (9mm) Magazine Pouch (DAA Lynx Link Mount)",
        color="#ffffff",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(preview_path, dpi=150, facecolor="#14181f")
    plt.close(fig)
    print(f"Saved preview render to: {preview_path}")


if __name__ == "__main__":
    print("Building HK MP5 9mm Magazine Pouch CAD model...")
    part = build_pouch()

    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_3mf = os.path.join(out_dir, "mp5_mag_pouch.3mf")
    out_step = os.path.join(out_dir, "mp5_mag_pouch.step")
    preview_png = os.path.join(out_dir, "images", "mp5_pouch_standalone.png")
    scratch_dir = "/tmp/mp5_pouch_scratch"
    os.makedirs(scratch_dir, exist_ok=True)
    tmp_stl = os.path.join(scratch_dir, "mp5_mag_pouch.stl")

    export_step(part, out_step)
    print(f"Exported STEP: {out_step}")

    write_clean_3mf(part, tmp_stl, out_3mf)
    print(f"Exported 3MF:  {out_3mf}")

    validate_and_render(tmp_stl, out_3mf, preview_png)
    print("ALL CHECKS PASSED!")
