#!/usr/bin/env python3
"""
IDPA Competition Fit Simulation for the HK MP5 9mm Magazine Pouch:
  - 42" DAA Lynx belt on an adult male mannequin in IDPA ready stance
  - 2x HK MP5 9mm pouches mounted on the left hip with 1 orange Lynx spacer link
  - 2x 30rd curved HK MP5 magazines seated (curving rearward)

Output:
  - images/mp5_idpa_lynx_simulation.png
"""

import math
import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from build123d import export_stl
from generate_mp5_pouch import build_pouch
from generate_mp5_with_mag import build_mp5_30rd_mag


def _make_capsule_limb(p0, p1, r0, r1, sections=16):
    """Create a tapered limb segment between 3D points p0 and p1."""
    p0 = np.asarray(p0, dtype=float)
    p1 = np.asarray(p1, dtype=float)
    vec = p1 - p0
    length = np.linalg.norm(vec)
    direction = vec / length

    # Build a tapered cylinder along +Z from 0 to length
    theta = np.linspace(0, 2 * np.pi, sections, endpoint=False)
    ring0 = np.column_stack([r0 * np.cos(theta), r0 * np.sin(theta), np.zeros(sections)])
    ring1 = np.column_stack([r1 * np.cos(theta), r1 * np.sin(theta), np.full(sections, length)])
    verts = np.vstack([[0, 0, 0], ring0, ring1, [0, 0, length]])

    faces = []
    for i in range(sections):
        j = (i + 1) % sections
        # bottom cap
        faces.append([0, 1 + j, 1 + i])
        # side quad
        faces.append([1 + i, 1 + j, 1 + sections + j])
        faces.append([1 + i, 1 + sections + j, 1 + sections + i])
        # top cap
        faces.append([1 + 2 * sections, 1 + sections + i, 1 + sections + j])

    mesh = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=False)

    # Rotate +Z to direction
    z_axis = np.array([0.0, 0.0, 1.0])
    axis = np.cross(z_axis, direction)
    norm_a = np.linalg.norm(axis)
    if norm_a > 1e-6:
        angle = math.acos(np.clip(np.dot(z_axis, direction), -1.0, 1.0))
        R = trimesh.transformations.rotation_matrix(angle, axis / norm_a)
        mesh.apply_transform(R)
    elif np.dot(z_axis, direction) < 0:
        R = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
        mesh.apply_transform(R)

    mesh.apply_translation(p0)
    return mesh


def build_mannequin():
    """Build an adult male mannequin (~176 cm tall) in IDPA ready stance facing +X."""
    parts = []

    # Legs (standing on Z=0, hip joints at Z=880, Y=+-98)
    for sy in (-1, 1):
        # Calf + thigh
        parts.append(_make_capsule_limb([0, sy * 105, 0], [0, sy * 102, 450], 56, 68))
        parts.append(_make_capsule_limb([0, sy * 102, 450], [0, sy * 95, 890], 68, 86))

    # Pelvis / waist block (elliptical cylinder Z=860..1010)
    pelvis = trimesh.creation.cylinder(radius=1.0, height=150.0, sections=24)
    pelvis.apply_scale([132.0, 196.0, 1.0])
    pelvis.apply_translation([0, 0, 935.0])
    parts.append(pelvis)

    # Torso (Z=1000..1450, expanding slightly to chest/shoulders)
    torso = _make_capsule_limb([0, 0, 1000], [0, 0, 1450], 1.0, 1.0, sections=24)
    # Scale X/Y non-uniformly
    v = torso.vertices.copy()
    t = np.clip((v[:, 2] - 1000.0) / 450.0, 0.0, 1.0)
    sx = 132.0 + 18.0 * t
    sy = 196.0 + 36.0 * t
    v[:, 0] *= sx
    v[:, 1] *= sy
    torso.vertices = v
    parts.append(torso)

    # Neck & Head
    parts.append(_make_capsule_limb([0, 0, 1450], [0, 0, 1545], 58, 52))
    head = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    head.apply_scale([98.0, 82.0, 118.0])
    head.apply_translation([12, 0, 1650])
    parts.append(head)

    # Arms in IDPA ready stance (hands together in front of chest at X=340, Z=1220)
    for sy in (-1, 1):
        shoulder = [0, sy * 235, 1400]
        elbow = [95, sy * 245, 1175]
        hand = [330, sy * 24, 1215]
        parts.append(_make_capsule_limb(shoulder, elbow, 52, 44))
        parts.append(_make_capsule_limb(elbow, hand, 42, 34))

    return trimesh.util.concatenate(parts)


def build_belt_and_pouches(pouch_mesh, mag_mesh):
    """
    Build a 42" DAA Lynx belt at Z=980 mm around the mannequin waist,
    with 2x HK MP5 pouches on the left hip (+Y) separated by 1 orange spacer link.
    """
    a_x = 135.0
    b_y = 202.0
    z_belt = 980.0

    # Sample arc-length parameterization of the ellipse
    n_samp = 2000
    ts = np.linspace(0, 2 * np.pi, n_samp, endpoint=False)
    xs = a_x * np.cos(ts)
    ys = b_y * np.sin(ts)
    dx = np.diff(np.append(xs, xs[0]))
    dy = np.diff(np.append(ys, ys[0]))
    ds = np.sqrt(dx**2 + dy**2)
    s_cum = np.concatenate([[0.0], np.cumsum(ds[:-1])])
    perim = np.sum(ds)

    n_links = round(perim / 33.0)  # ~32 links for 42" belt
    link_pitch = perim / n_links

    def pose_at_s(s_val):
        s_mod = s_val % perim
        idx = int(np.searchsorted(s_cum, s_mod, side="right")) - 1
        t = ts[idx % n_samp]
        px = a_x * np.cos(t)
        py = b_y * np.sin(t)
        # Outward normal & forward tangent (CCW around +Z)
        tx = -a_x * math.sin(t)
        ty = b_y * math.cos(t)
        tn = math.hypot(tx, ty)
        tx /= tn
        ty /= tn
        # Angle of tangent in XY
        ang = math.atan2(ty, tx)
        return px, py, ang

    # Place pouch 1, orange spacer link, and pouch 2 on left hip (+Y, around s = 0.25 * perim)
    # Wait: at t=pi/2 (s = 0.25*perim), tangent points (-1, 0), i.e., -X (rearward)!
    # In pouch coords, +X is front spine, -Y is body side (inward), +Y is outward.
    # For left hip (+Y), outward normal is +Y, inward is -Y, front is +X -> tangent along +X is CW,
    # so angle of pouch local +X should be pi (or -pi) when tangent is -X? No:
    # At left hip (+Y): pouch local +X points toward +X (front of shooter), pouch local +Y points toward +Y (outward)!
    # That means at t=pi/2, pouch rotation around Z is 0 deg!
    # More generally, outward normal at ellipse point is (ty, -tx) = (cos, sin) -> Wait:
    # Tangent CCW at t=pi/2 is (-1, 0), outward normal is (0, +1).
    # So if pouch local +Y aligns with outward normal (nx, ny) = (-ty, tx):
    # pouch rotation around Z = atan2(ny, nx) - pi/2!
    # Check at t=pi/2: nx=0, ny=1 -> atan2(1,0) - pi/2 = 0!
    # So local +X = (1,0) (forward!) and local -Y = (0,-1) (into body!). Exact!

    s_center = 0.23 * perim  # Slightly forward of pure 9 o'clock hip
    idx_spacer = round(s_center / link_pitch)
    idx_pouch_front = idx_spacer - 1
    idx_pouch_rear = idx_spacer + 1

    belt_meshes = []
    orange_meshes = []
    pouch_meshes = []
    mag_meshes = []

    # In pouch coords, Lynx link pin centerline is at Y = -23.4 mm, Z_mid = 50.0 mm
    y_pin_local = -23.4
    z_mid_local = 50.0

    for k in range(n_links):
        s_k = k * link_pitch
        px, py, ang_ccw = pose_at_s(s_k)
        # Outward normal (nx, ny) = (ty, -tx) for CCW tangent (tx, ty) = (cos(ang_ccw), sin(ang_ccw))
        nx = math.sin(ang_ccw)
        ny = -math.cos(ang_ccw)
        rot_z = math.atan2(ny, nx) - math.pi / 2.0

        if k in (idx_pouch_front, idx_pouch_rear):
            # Mount MP5 pouch + magazine so its Lynx pin center sits at (px, py, z_belt)
            T = np.eye(4)
            T[:3, :3] = trimesh.transformations.rotation_matrix(rot_z, [0, 0, 1])[:3, :3]
            # Offset so local (0, y_pin_local, z_mid_local) lands at (px, py, z_belt)
            local_anchor = np.array([0.0, y_pin_local, z_mid_local])
            world_anchor = T[:3, :3] @ local_anchor
            T[:3, 3] = np.array([px, py, z_belt]) - world_anchor

            pm = pouch_mesh.copy()
            pm.apply_transform(T)
            pouch_meshes.append(pm)

            mm = mag_mesh.copy()
            mm.apply_transform(T)
            mag_meshes.append(mm)
        else:
            # Standard DAA Lynx link (33 x 7 x 38.7 mm)
            lnk = trimesh.creation.box(extents=[32.0, 7.0, 38.7])
            T = trimesh.transformations.rotation_matrix(rot_z, [0, 0, 1])
            T[:3, 3] = [px, py, z_belt]
            lnk.apply_transform(T)
            if k == idx_spacer:
                orange_meshes.append(lnk)
            else:
                belt_meshes.append(lnk)

    return (
        trimesh.util.concatenate(belt_meshes),
        trimesh.util.concatenate(orange_meshes),
        trimesh.util.concatenate(pouch_meshes),
        trimesh.util.concatenate(mag_meshes),
    )


def render_simulation(man_mesh, belt_mesh, orange_mesh, pouch_mesh, mag_mesh, out_png):
    groups = [
        (man_mesh, np.array([105.0, 112.0, 122.0])),     # Mannequin gray
        (belt_mesh, np.array([42.0, 46.0, 54.0])),       # Dark charcoal Lynx belt
        (orange_mesh, np.array([235.0, 130.0, 35.0])),   # Orange spacer link
        (pouch_mesh, np.array([86.0, 100.0, 118.0])),    # Tactical slate gray pouch
        (mag_mesh, np.array([155.0, 162.0, 172.0])),     # Satin gunmetal MP5 mag
    ]

    verts_list, faces_list, col_list = [], [], []
    offset = 0
    for m, rgb in groups:
        verts_list.append(m.vertices)
        faces_list.append(m.faces + offset)
        col_list.append(np.tile(rgb, (len(m.faces), 1)))
        offset += len(m.vertices)

    verts = np.vstack(verts_list)
    faces = np.vstack(faces_list)
    face_rgb = np.vstack(col_list)

    v0 = verts[faces[:, 0]]
    v1 = verts[faces[:, 1]]
    v2 = verts[faces[:, 2]]
    normals = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(norms, 1e-12)

    pouch_center = pouch_mesh.bounds.mean(axis=0)
    man_center = man_mesh.bounds.mean(axis=0)

    def rasterize(elev_deg, azim_deg, target, span_override=None, width=680, height=600):
        elev = math.radians(elev_deg)
        azim = math.radians(azim_deg)
        cam_dir = np.array([
            math.cos(elev) * math.cos(azim),
            math.cos(elev) * math.sin(azim),
            math.sin(elev),
        ])
        world_up = np.array([0.0, 0.0, 1.0])
        if abs(np.dot(cam_dir, world_up)) > 0.98:
            world_up = np.array([1.0, 0.0, 0.0])
        right = np.cross(world_up, cam_dir)
        right /= np.linalg.norm(right)
        up = np.cross(cam_dir, right)
        up /= np.linalg.norm(up)

        v_c = verts - target
        u = v_c @ right
        v = v_c @ up
        d = v_c @ cam_dir

        vis = (normals @ cam_dir) > -0.02
        f_vis = faces[vis]
        n_vis = normals[vis]
        rgb_vis = face_rgb[vis]

        l_key = right * 0.45 + up * 0.55 + cam_dir * 0.70
        l_key /= np.linalg.norm(l_key)
        l_fill = -right * 0.6 + up * 0.3 + cam_dir * 0.5
        l_fill /= np.linalg.norm(l_fill)
        shade = (
            0.25
            + 0.60 * np.clip(n_vis @ l_key, 0.0, 1.0)
            + 0.20 * np.clip(n_vis @ l_fill, 0.0, 1.0)
        )
        colors = np.clip(rgb_vis * (shade[:, None] * 1.4), 0, 255).astype(np.uint8)

        if span_override is None:
            span = max(u.max() - u.min(), v.max() - v.min()) * 1.10
        else:
            span = span_override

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
        ("1. IDPA Ready Stance — Full Left-Front 3/4", 16, 48, man_center, 1950.0),
        ("2. Left-Side Profile (Arm, Torso & Mag Height)", 8, 90, [40.0, 0.0, 1120.0], 980.0),
        ("3. Close-Up: 2x Pouches + 1 Spacer Link (Orange)", 12, 82, pouch_center + [0, 0, 20], 340.0),
        ("4. Top-Down Left Hip (42\" Waist Curve & 1-Link Gap)", 82, 90, pouch_center + [0, -60, 0], 420.0),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13, 11.5), dpi=150, facecolor="#14181f")
    for ax, (title, elev, azim, tgt, sp) in zip(axes.flat, views):
        img = rasterize(elev, azim, np.asarray(tgt, dtype=float), span_override=sp)
        ax.imshow(img)
        ax.set_title(title, color="#e6edf3", fontsize=11, pad=8, fontweight="bold")
        ax.axis("off")

    plt.suptitle(
        "IDPA Competition Fit Simulation: 42\" DAA Lynx Belt + 2x HK MP5 Pouches (1-Link Spacing)",
        color="#ffffff",
        fontsize=13.5,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    plt.savefig(out_png, dpi=150, facecolor="#14181f")
    plt.close(fig)
    print(f"Saved IDPA simulation render to: {out_png}")


if __name__ == "__main__":
    scratch_dir = "/tmp/mp5_pouch_scratch"
    os.makedirs(scratch_dir, exist_ok=True)
    pouch_stl = os.path.join(scratch_dir, "sim_pouch.stl")
    mag_stl = os.path.join(scratch_dir, "sim_mag.stl")

    print("Building pouch and rear-curving 30rd MP5 magazine...")
    pouch = build_pouch()
    mag = build_mp5_30rd_mag()
    export_stl(pouch, pouch_stl, tolerance=0.08, angular_tolerance=0.20)
    export_stl(mag, mag_stl, tolerance=0.10, angular_tolerance=0.25)

    pouch_mesh = trimesh.load(pouch_stl)
    mag_mesh = trimesh.load(mag_stl)

    man_mesh = build_mannequin()
    belt_mesh, orange_mesh, pouches_mesh, mags_mesh = build_belt_and_pouches(pouch_mesh, mag_mesh)

    out_png = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", "mp5_idpa_lynx_simulation.png")
    render_simulation(man_mesh, belt_mesh, orange_mesh, pouches_mesh, mags_mesh, out_png)
    print("DONE!")
