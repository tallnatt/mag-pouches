#!/usr/bin/env python3
"""
Generates a 3D assembly model (STEP + 3MF) and multi-view shaded render of the
HK MP5 9mm Magazine Pouch with a standard 30-round curved HK MP5 magazine inserted.

Outputs:
  - mp5_pouch_with_mag.step
  - mp5_pouch_with_mag.3mf
  - images/mp5_pouch_with_magazine.png
"""

import math
import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from build123d import (
    BuildPart,
    BuildSketch,
    BuildLine,
    Plane,
    Mode,
    Locations,
    RectangleRounded,
    Rectangle,
    CenterArc,
    sweep,
    loft,
    extrude,
    export_step,
    export_stl,
    Compound,
    Mesher,
    Unit,
)

from generate_mp5_pouch import build_pouch, _rasterize_view


def build_mp5_30rd_mag():
    """
    Build a realistic 30-round curved HK MP5 9x19mm steel magazine:
      - Body cross-section: 35.5 mm (X) x 22.6 mm (Y), R=2.0 mm corners
      - Curved spine: R = 680 mm in XZ plane (~18 deg arc over 215 mm)
      - Oriented feed-lips DOWN (Z=5.5 mm) and floorplate UP (Z~218 mm),
        curving gently toward +X (bullets-forward orientation).
    """
    mag_x = 35.5
    mag_y = 22.6
    mag_r = 2.0

    R_curve = 680.0
    arc_len = 212.0
    theta_max = arc_len / R_curve  # ~0.3118 rad (~17.9 deg)

    # Position arc so that within the pouch (Z in [5.5, 100]), X stays centered
    # inside cav_x = 37.8 mm ([-18.9, +18.9]), curving toward the BACK (-X) as Z rises
    xc = -R_curve + 0.8
    zc = 52.0

    z_bot = 5.5
    z_top = 215.0

    a_bot = math.asin((z_bot - zc) / R_curve)
    a_top = math.asin((z_top - zc) / R_curve)

    def mag_plane(a, x_off=0.0):
        px = xc + x_off + R_curve * math.cos(a)
        pz = zc + R_curve * math.sin(a)
        tx = -math.sin(a)
        tz = math.cos(a)
        return Plane(
            origin=(px, 0.0, pz),
            x_dir=(tz, 0.0, -tx),
            z_dir=(tx, 0.0, tz),
        )

    with BuildPart() as mag:
        # 1. Loft main curved magazine body across 9 evenly spaced sections
        n_sec = 9
        body_sketches = []
        for i in range(n_sec):
            a = a_bot + (a_top - a_bot) * (i / (n_sec - 1))
            with BuildSketch(mag_plane(a)) as sk:
                RectangleRounded(mag_x, mag_y, mag_r)
            body_sketches.append(sk.sketch)
        loft(body_sketches)

        # 2. Stamped steel floorplate at the top (Z ~ 215 mm)
        with BuildSketch(mag_plane(a_top)) as sk_fp:
            RectangleRounded(mag_x + 2.4, mag_y + 2.2, mag_r + 0.6)
        extrude(sk_fp.sketch, amount=5.5)

        # 3. Subtle stamped side reinforcing ribs along the upper exposed portion
        a_r0 = math.asin((102.0 - zc) / R_curve)
        a_r1 = math.asin((206.0 - zc) / R_curve)
        for rib_x_off in (-8.5, 8.5):
            rib_sketches = []
            for i in range(5):
                a = a_r0 + (a_r1 - a_r0) * (i / 4)
                with BuildSketch(mag_plane(a, x_off=rib_x_off)) as sk_r:
                    RectangleRounded(4.2, mag_y + 0.8, 0.4)
                rib_sketches.append(sk_r.sketch)
            loft(rib_sketches)

    return mag.part


def render_assembly(pouch_stl, mag_stl, out_png):
    m_pouch = trimesh.load(pouch_stl)
    m_mag = trimesh.load(mag_stl)

    v_p = m_pouch.vertices
    f_p = m_pouch.faces
    v_m = m_mag.vertices
    f_m = m_mag.faces + len(v_p)

    verts = np.vstack([v_p, v_m])
    faces = np.vstack([f_p, f_m])

    v0 = verts[faces[:, 0]]
    v1 = verts[faces[:, 1]]
    v2 = verts[faces[:, 2]]
    normals = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(norms, 1e-12)

    # Per-face color: slate gray for pouch, satin gunmetal steel for MP5 mag
    is_mag = np.zeros(len(faces), dtype=bool)
    is_mag[len(f_p):] = True

    def rasterize_colored(elev_deg, azim_deg, width=680, height=620):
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

        vis = (normals @ cam_dir) > -0.02
        f_vis = faces[vis]
        n_vis = normals[vis]
        m_vis = is_mag[vis]

        l_key = right * 0.45 + up * 0.55 + cam_dir * 0.70
        l_key /= np.linalg.norm(l_key)
        l_fill = -right * 0.6 + up * 0.3 + cam_dir * 0.5
        l_fill /= np.linalg.norm(l_fill)
        shade = (
            0.24
            + 0.62 * np.clip(n_vis @ l_key, 0.0, 1.0)
            + 0.22 * np.clip(n_vis @ l_fill, 0.0, 1.0)
        )

        base_pouch = np.array([86.0, 100.0, 118.0])   # Tactical slate gray
        base_mag = np.array([150.0, 156.0, 166.0])    # Satin gunmetal steel
        base_rgb = np.where(m_vis[:, None], base_mag[None, :], base_pouch[None, :])
        colors = np.clip(base_rgb * (shade[:, None] * 1.45), 0, 255).astype(np.uint8)

        span = max(u.max() - u.min(), v.max() - v.min()) * 1.16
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

    views = [
        ("Front-Outer 3/4 (30rd MP5 Mag Seated)", 18, 52),
        ("Rear-Belt 3/4 (DAA Lynx Link & Mag Curve)", 18, -50),
        ("Front Spine (C-Hoop Flex Gap & M4 Bosses)", 4, 0),
        ("Outer Side Profile (Curved Mag & Grab Scallop)", 4, 90),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13, 12.0), dpi=150, facecolor="#14181f")
    for ax, (title, elev, azim) in zip(axes.flat, views):
        img = rasterize_colored(elev, azim, width=680, height=620)
        ax.imshow(img)
        ax.set_title(title, color="#e6edf3", fontsize=11, pad=8, fontweight="bold")
        ax.axis("off")

    plt.suptitle(
        "HK MP5 9mm Magazine Pouch with 30rd Curved Magazine Inserted",
        color="#ffffff",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    plt.savefig(out_png, dpi=150, facecolor="#14181f")
    plt.close(fig)
    print(f"Saved assembly render to: {out_png}")


if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    scratch_dir = "/tmp/mp5_pouch_scratch"
    os.makedirs(scratch_dir, exist_ok=True)

    print("Building pouch and 30rd curved HK MP5 magazine...")
    pouch = build_pouch()
    mag = build_mp5_30rd_mag()

    pouch.label = "MP5_9mm_Mag_Pouch"
    mag.label = "HK_MP5_30rd_Curved_Mag"

    assembly = Compound(children=[pouch, mag])
    assembly_step = os.path.join(out_dir, "mp5_pouch_with_mag.step")
    assembly_3mf = os.path.join(out_dir, "mp5_pouch_with_mag.3mf")
    export_step(assembly, assembly_step)
    print(f"Exported assembly STEP: {assembly_step}")

    mesher = Mesher(unit=Unit.MM)
    mesher.add_shape(pouch)
    mesher.add_shape(mag)
    mesher.write(assembly_3mf)
    print(f"Exported assembly 3MF:  {assembly_3mf}")

    pouch_stl = os.path.join(scratch_dir, "pouch.stl")
    mag_stl = os.path.join(scratch_dir, "mag.stl")
    export_stl(pouch, pouch_stl, tolerance=0.06, angular_tolerance=0.15)
    export_stl(mag, mag_stl, tolerance=0.08, angular_tolerance=0.20)

    out_png = os.path.join(out_dir, "images", "mp5_pouch_with_magazine.png")
    render_assembly(pouch_stl, mag_stl, out_png)
    print("DONE!")
