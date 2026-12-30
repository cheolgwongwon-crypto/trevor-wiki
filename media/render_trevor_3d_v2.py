#!/usr/bin/env python3
"""
Pure Python 3D SDF Raymarcher v2 — Mint 'ㅌ' Trevor's Daily Life (20s · 4-Act Edition)
Zero AI image/video generation! 100% math (numpy + Pillow + ffmpeg).
"""
import math
import os
import shutil
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/workspace/trevor3d/frames_v2"
BGM_PATH = "/workspace/downloads/trevor-arcade-bgm.mp3"
MP4_OUT = "/workspace/downloads/trevor-3d-daily-v2.mp4"
PREVIEW_OUT = "/workspace/downloads/trevor-3d-daily-v2-preview.png"

W, H = 480, 270
FPS = 30
DURATION = 20.0
TOTAL_FRAMES = int(FPS * DURATION)
MAX_STEPS = 54
MAX_DIST = 14.0
SURF_EPS = 0.0038

_xs = np.linspace(-1.0, 1.0, W, dtype=np.float32) * (W / H)
_ys = np.linspace(1.0, -1.0, H, dtype=np.float32)
PX, PY = np.meshgrid(_xs, _ys)


def smin(a, b, k=0.14):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def sd_sphere(x, y, z, cx, cy, cz, r):
    return np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) - r


def sd_ellipsoid(x, y, z, cx, cy, cz, rx, ry, rz):
    px = (x - cx) / rx
    py = (y - cy) / ry
    pz = (z - cz) / rz
    k0 = np.sqrt(px * px + py * py + pz * pz) + 1e-6
    return (k0 - 1.0) * min(rx, ry, rz)


def sd_box(x, y, z, cx, cy, cz, bx, by, bz, r=0.0):
    qx = np.abs(x - cx) - (bx - r)
    qy = np.abs(y - cy) - (by - r)
    qz = np.abs(z - cz) - (bz - r)
    ox = np.maximum(qx, 0.0)
    oy = np.maximum(qy, 0.0)
    oz = np.maximum(qz, 0.0)
    return np.sqrt(ox * ox + oy * oy + oz * oz) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0.0) - r


def sd_capsule_x(x, y, z, x0, x1, cy, cz, r):
    px = np.clip(x, x0, x1)
    return np.sqrt((x - px) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) - r


def sd_capsule_y(x, y, z, cx, y0, y1, cz, r):
    py = np.clip(y, y0, y1)
    return np.sqrt((x - cx) ** 2 + (y - py) ** 2 + (z - cz) ** 2) - r


def rot_y(x, z, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - z * s, x * s + z * c


def rot_x(y, z, a):
    c, s = math.cos(a), math.sin(a)
    return y * c - z * s, y * s + z * c


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def anim_params(t):
    """4-act 20s choreography."""
    # Act 1 (0-5s): Cozy coding behind silver mini laptop
    # Act 2 (5-10s): Check DSi & watch goldfish -2어 while compiling
    # Act 3 (10-15s): BUILD OK! Gold logo flash + high joyful jump spin + star burst!
    # Act 4 (15-20s): Happy close-up tilt & greeting
    celeb = ease((t - 9.8) / 0.8) if t >= 9.8 else 0.0
    compiling = 1.0 if (5.0 <= t < 10.0) else 0.0

    if t < 5.0:
        ty = 0.04 * abs(math.sin(t * 7.2))
        yaw = -0.06 + 0.14 * math.sin(t * 1.4)
        pitch = 0.07 + 0.04 * math.sin(t * 3.0)
        squash = 1.0 - 0.03 * abs(math.sin(t * 7.2))
        act = 1
    elif t < 10.0:
        u = (t - 5.0) / 5.0
        ty = 0.06 * abs(math.sin(t * 5.0))
        # Peek left toward DSi, then right toward goldfish/monitor
        yaw = -0.34 * math.sin(u * math.pi * 2.0)
        pitch = 0.04 + 0.05 * math.sin(t * 2.8)
        squash = 1.0 - 0.02 * abs(math.sin(t * 5.0))
        act = 2
    elif t < 15.0:
        u = (t - 10.0) / 5.0
        jump = abs(math.sin(u * math.pi * 4.0))
        ty = 0.56 * jump * (1.0 - 0.10 * u)
        # Cute spin on the middle big jump!
        yaw = 0.42 * math.sin(t * 5.5) + (2.0 * math.pi * ease((u - 0.25) / 0.25) if 0.25 <= u <= 0.55 else 0.0)
        pitch = -0.10 * jump
        squash = 1.0 + 0.07 * jump - 0.04 * (1.0 - jump)
        act = 3
    else:
        u = (t - 15.0) / 5.0
        ty = 0.16 * abs(math.sin(t * 4.8))
        yaw = 0.16 * math.sin(t * 2.2)
        pitch = -0.04 + 0.05 * math.sin(t * 2.8)
        squash = 1.0 + 0.02 * math.sin(t * 4.8)
        act = 4

    # Natural blinks
    blink = 1.0
    for bt in (1.5, 3.8, 6.2, 8.9, 11.4, 14.1, 16.5, 18.8):
        dt = abs(t - bt)
        if dt < 0.085:
            blink = max(0.10, dt / 0.085)

    # Goldfish -2어 circles faster during compile & celebration!
    fish_ang = t * (1.9 + 0.9 * compiling + 1.6 * celeb)

    # Smooth cinematic 4-act camera
    if t < 5.0:
        u = ease(t / 5.0)
        cam_x = -1.25 * (1.0 - u) + 0.05 * u
        cam_y = 1.16 - 0.08 * u
        cam_z = 3.15 - 0.25 * u
    elif t < 10.0:
        u = ease((t - 5.0) / 5.0)
        cam_x = 0.05 + 0.55 * math.sin(u * math.pi)
        cam_y = 1.08 + 0.14 * math.sin(u * math.pi)
        cam_z = 2.90 + 0.15 * math.sin(u * math.pi)
    elif t < 15.0:
        u = ease((t - 10.0) / 5.0)
        cam_x = -0.35 * math.sin(u * math.pi * 2.0)
        cam_y = 1.12 + 0.12 * math.sin(u * math.pi)
        cam_z = 3.05 - 0.15 * u
    else:
        u = ease((t - 15.0) / 5.0)
        cam_x = 0.10 * math.sin(t * 0.7)
        cam_y = 1.06 - 0.06 * u
        cam_z = 2.90 - 0.30 * u

    return {
        "t": t,
        "act": act,
        "celeb": celeb,
        "compiling": compiling,
        "ty": ty,
        "yaw": yaw,
        "pitch": pitch,
        "squash": squash,
        "blink": blink,
        "fish_ang": fish_ang,
        "cam": (cam_x, cam_y, cam_z),
    }


def scene_sdf(x, y, z, p):
    t = p["t"]
    celeb = p["celeb"]

    # Desk wood slab
    d_desk = sd_box(x, y, z, 0.0, -0.18, 0.0, 3.3, 0.18, 1.9, 0.06)
    mat = np.zeros_like(d_desk, dtype=np.int32)
    d = d_desk

    # Back wall
    d_wall = z + 1.68
    m_wall = d_wall < d
    d = np.where(m_wall, d_wall, d)
    mat = np.where(m_wall, 1, mat)

    # Cozy window frame on back wall (night sky pane IN FRONT of wood border!)
    d_win_pane = sd_box(x, y, z, -1.05, 1.25, -1.62, 0.56, 0.42, 0.015, 0.015)
    d_win_frame = sd_box(x, y, z, -1.05, 1.25, -1.65, 0.64, 0.50, 0.015, 0.02)
    m_wf = d_win_frame < d
    d = np.where(m_wf, d_win_frame, d)
    mat = np.where(m_wf, 22, mat)
    m_wp = d_win_pane < d
    d = np.where(m_wp, d_win_pane, d)
    mat = np.where(m_wp, 23, mat)

    # --- HERO: Refined plump 3D Mint 'ㅌ' Trevor ---
    tx = x
    ty = y - (0.63 + p["ty"])
    tz = z + 0.28
    tx, tz = rot_y(tx, tz, p["yaw"])
    ty, tz = rot_x(ty, tz, p["pitch"])
    # Subtle squash & stretch on jump!
    sq = p["squash"]
    ty = ty / sq
    tx = tx * math.sqrt(sq)

    # Crisp, plump, unmistakable 'ㅌ' (vertical spine LEFT, 3 bouncy rounded bars RIGHT!)
    tz_s = tz * 1.14
    d_spine = sd_capsule_y(tx, ty, tz_s, -0.27, -0.32, 0.32, 0.0, 0.22)
    d_top = sd_capsule_x(tx, ty, tz_s, -0.27, 0.35, 0.31, 0.0, 0.155)
    d_mid = sd_capsule_x(tx, ty, tz_s, -0.27, 0.32, 0.00, 0.0, 0.145)
    d_bot = sd_capsule_x(tx, ty, tz_s, -0.27, 0.35, -0.31, 0.0, 0.155)

    d_trevor = smin(d_spine, d_top, 0.055)
    d_trevor = smin(d_trevor, d_mid, 0.055)
    d_trevor = smin(d_trevor, d_bot, 0.055)

    # Glossy big vertical oval eyes (matching trevor-photo.png!)
    ry_eye = 0.142 * p["blink"]
    d_eye_l = sd_ellipsoid(tx, ty, tz, -0.135, 0.075, 0.225, 0.072, ry_eye, 0.058)
    d_eye_r = sd_ellipsoid(tx, ty, tz, 0.135, 0.075, 0.225, 0.072, ry_eye, 0.058)
    d_eyes = np.minimum(d_eye_l, d_eye_r)

    # Crisp dual sparkle eye highlights!
    d_hl_l = sd_sphere(tx, ty, tz, -0.118, 0.075 + 0.055 * p["blink"], 0.275, 0.028)
    d_hl_r = sd_sphere(tx, ty, tz, 0.152, 0.075 + 0.055 * p["blink"], 0.275, 0.028)
    d_hl_l2 = sd_sphere(tx, ty, tz, -0.150, 0.075 - 0.050 * p["blink"], 0.272, 0.013)
    d_hl_r2 = sd_sphere(tx, ty, tz, 0.120, 0.075 - 0.050 * p["blink"], 0.272, 0.013)
    d_hl = np.minimum(np.minimum(d_hl_l, d_hl_r), np.minimum(d_hl_l2, d_hl_r2))

    # Cute soft blush cheeks
    d_bl_l = sd_ellipsoid(tx, ty, tz, -0.285, -0.055, 0.215, 0.068, 0.036, 0.03)
    d_bl_r = sd_ellipsoid(tx, ty, tz, 0.285, -0.055, 0.215, 0.068, 0.036, 0.03)
    d_bl = np.minimum(d_bl_l, d_bl_r)

    m_t = d_trevor < d
    d = np.where(m_t, d_trevor, d)
    mat = np.where(m_t, 2, mat)
    m_e = d_eyes < d
    d = np.where(m_e, d_eyes, d)
    mat = np.where(m_e, 3, mat)
    m_h = d_hl < d
    d = np.where(m_h, d_hl, d)
    mat = np.where(m_h, 4, mat)
    m_b = d_bl < d
    d = np.where(m_b, d_bl, d)
    mat = np.where(m_b, 5, mat)

    # --- 3D Silver Mini Laptop with retro glowing logo display on back lid ---
    lx, ly, lz = x - 0.02, y, z - 0.36
    d_lap_base = sd_box(lx, ly, lz, 0.0, 0.028, 0.0, 0.48, 0.028, 0.30, 0.015)
    lid_y = ly - 0.04
    lid_z = lz - 0.24
    lid_y, lid_z = rot_x(lid_y, lid_z, -0.20)
    d_lap_lid = sd_box(lx, lid_y, lid_z, 0.0, 0.245, 0.0, 0.48, 0.255, 0.024, 0.018)
    d_lap = np.minimum(d_lap_base, d_lap_lid)
    d_panel = sd_box(lx, lid_y, lid_z, 0.0, 0.265, 0.022, 0.17, 0.10, 0.008, 0.022)
    d_logo = sd_ellipsoid(lx, lid_y, lid_z, 0.0, 0.265, 0.030, 0.082, 0.040, 0.010)

    m_l = d_lap < d
    d = np.where(m_l, d_lap, d)
    mat = np.where(m_l, 6, mat)
    m_p = d_panel < d
    d = np.where(m_p, d_panel, d)
    mat = np.where(m_p, 7, mat)
    m_lg = d_logo < d
    d = np.where(m_lg, d_logo, d)
    mat = np.where(m_lg, 8, mat)

    # --- 3D White Nintendo DSi (left front) ---
    dx, dy, dz = x + 1.05, y, z - 0.42
    dx, dz = rot_y(dx, dz, 0.36)
    d_ds_bot = sd_box(dx, dy, dz, 0.0, 0.026, 0.0, 0.34, 0.026, 0.20, 0.016)
    ds_uy, ds_uz = rot_x(dy - 0.05, dz + 0.19, 0.45)
    d_ds_top = sd_box(dx, ds_uy, ds_uz, 0.0, 0.18, 0.0, 0.34, 0.18, 0.020, 0.016)
    d_ds = np.minimum(d_ds_bot, d_ds_top)
    d_ds_scr = np.minimum(
        sd_box(dx, dy, dz, 0.0, 0.052, 0.0, 0.18, 0.006, 0.13, 0.004),
        sd_box(dx, ds_uy, ds_uz, 0.0, 0.18, 0.020, 0.18, 0.125, 0.006, 0.004),
    )
    m_ds = d_ds < d
    d = np.where(m_ds, d_ds, d)
    mat = np.where(m_ds, 9, mat)
    m_ds_s = d_ds_scr < d
    d = np.where(m_ds_s, d_ds_scr, d)
    mat = np.where(m_ds_s, 10, mat)

    # --- 3D Retro Coding Monitor (right back) ---
    mx, my, mz = x - 1.15, y, z + 0.48
    mx, mz = rot_y(mx, mz, -0.45)
    d_mon = np.minimum(
        np.minimum(
            sd_box(mx, my, mz, 0.0, 0.025, 0.0, 0.24, 0.025, 0.18, 0.015),
            sd_box(mx, my, mz, 0.0, 0.22, -0.05, 0.055, 0.20, 0.04, 0.01),
        ),
        sd_box(mx, my, mz, 0.0, 0.62, 0.0, 0.52, 0.34, 0.05, 0.025),
    )
    d_m_scr = sd_box(mx, my, mz, 0.0, 0.62, 0.052, 0.46, 0.28, 0.008, 0.01)
    m_mo = d_mon < d
    d = np.where(m_mo, d_mon, d)
    mat = np.where(m_mo, 11, mat)
    m_ms = d_m_scr < d
    d = np.where(m_ms, d_m_scr, d)
    mat = np.where(m_ms, 12, mat)

    # --- 3D Glass Water Basin + Swimming Goldfish -2어 ---
    fx, fy, fz = x - 1.05, y - 0.30, z - 0.45
    d_bowl_cup = np.maximum(np.maximum(sd_sphere(fx, fy, fz, 0.0, 0.0, 0.0, 0.33), -(y - 0.0)), y - 0.24)
    fa = p["fish_ang"]
    gx, gz = 0.14 * math.cos(fa), 0.14 * math.sin(fa)
    gy = 0.04 * math.sin(fa * 2.0) + 0.08
    d_fish = smin(
        sd_ellipsoid(fx, fy, fz, gx, gy, gz, 0.092, 0.048, 0.042),
        sd_ellipsoid(fx, fy, fz, gx - 0.095 * math.cos(fa - 0.35), gy, gz - 0.095 * math.sin(fa - 0.35), 0.042, 0.046, 0.018),
        0.02,
    )
    m_bo = d_bowl_cup < d
    d = np.where(m_bo, d_bowl_cup, d)
    mat = np.where(m_bo, 13, mat)
    m_fi = d_fish < d
    d = np.where(m_fi, d_fish, d)
    mat = np.where(m_fi, 15, mat)

    # --- 3D Steaming Cocoa Mug ---
    cx, cy, cz = x + 1.15, y, z + 0.55
    d_mug = np.minimum(
        sd_box(cx, cy, cz, 0.0, 0.20, 0.0, 0.17, 0.20, 0.17, 0.15),
        sd_ellipsoid(cx, cy, cz, -0.19, 0.20, 0.0, 0.06, 0.10, 0.035),
    )
    d_cocoa = sd_ellipsoid(cx, cy, cz, 0.0, 0.38, 0.0, 0.135, 0.018, 0.135)
    d_st = np.full_like(d, 10.0)
    for i in range(3):
        sp = (t * 0.65 + i * 0.33) % 1.0
        d_st = np.minimum(d_st, sd_sphere(cx, cy, cz, 0.05 * math.sin(t * 2.2 + i * 2.1), 0.48 + sp * 0.55, 0.0, 0.055 * (1.0 - 0.45 * sp)))
    m_mg = d_mug < d
    d = np.where(m_mg, d_mug, d)
    mat = np.where(m_mg, 16, mat)
    m_cc = d_cocoa < d
    d = np.where(m_cc, d_cocoa, d)
    mat = np.where(m_cc, 17, mat)
    m_st = d_st < d
    d = np.where(m_st, d_st, d)
    mat = np.where(m_st, 18, mat)

    # --- 3D Mini Potted Plant ---
    plx, ply, plz = x + 1.68, y, z + 0.15
    d_pot = sd_box(plx, ply, plz, 0.0, 0.16, 0.0, 0.16, 0.16, 0.16, 0.12)
    d_leaf = np.minimum(
        sd_sphere(plx, ply, plz, 0.0, 0.42, 0.0, 0.16),
        np.minimum(
            sd_sphere(plx, ply, plz, -0.13, 0.36, 0.06, 0.12),
            sd_sphere(plx, ply, plz, 0.13, 0.37, -0.05, 0.12),
        ),
    )
    m_pt = d_pot < d
    d = np.where(m_pt, d_pot, d)
    mat = np.where(m_pt, 19, mat)
    m_lf = d_leaf < d
    d = np.where(m_lf, d_leaf, d)
    mat = np.where(m_lf, 20, mat)

    # --- Celebration 3D swirling star orbs (Acts 3 & 4) ---
    if celeb > 0.01:
        ct = max(0.0, t - 9.8)
        d_part = np.full_like(d, 10.0)
        for i in range(6):
            ang = i * (2.0 * math.pi / 6.0) + ct * 1.5
            rad = (0.64 + 0.28 * math.sin(ct * 2.1 + i)) * celeb
            px_i = rad * math.cos(ang)
            py_i = 0.88 + 0.32 * math.sin(ct * 2.8 + i * 1.7)
            pz_i = -0.22 + 0.32 * math.sin(ang)
            pr = (0.068 + 0.022 * math.sin(ct * 4.8 + i)) * celeb
            d_part = np.minimum(d_part, sd_sphere(x, y, z, px_i, py_i, pz_i, pr))
        m_pr = d_part < d
        d = np.where(m_pr, d_part, d)
        mat = np.where(m_pr, 21, mat)

    return d, mat


def estimate_normal(x, y, z, p):
    e = 0.004
    dx = scene_sdf(x + e, y, z, p)[0] - scene_sdf(x - e, y, z, p)[0]
    dy = scene_sdf(x, y + e, z, p)[0] - scene_sdf(x, y - e, z, p)[0]
    dz = scene_sdf(x, y, z + e, p)[0] - scene_sdf(x, y, z - e, p)[0]
    ln = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-6
    return dx / ln, dy / ln, dz / ln


def soft_shadow(ox, oy, oz, lx, ly, lz, p):
    res = np.ones_like(ox, dtype=np.float32)
    t = 0.08
    for _ in range(11):
        h = scene_sdf(ox + lx * t, oy + ly * t, oz + lz * t, p)[0]
        res = np.minimum(res, np.clip(6.0 * h / (t + 0.02), 0.0, 1.0))
        t += np.clip(h, 0.04, 0.25)
    return np.clip(res, 0.25, 1.0)


def render_frame(frame_idx):
    t = frame_idx / FPS
    p = anim_params(t)
    cam = np.array(p["cam"], dtype=np.float32)
    target = np.array([0.0, 0.50, -0.05], dtype=np.float32)
    fwd = target - cam
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, np.array([0.0, 1.0, 0.0], dtype=np.float32))
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)

    fov = 1.68
    rdx = PX * right[0] + PY * up[0] + fov * fwd[0]
    rdy = PX * right[1] + PY * up[1] + fov * fwd[1]
    rdz = PX * right[2] + PY * up[2] + fov * fwd[2]
    rlen = np.sqrt(rdx * rdx + rdy * rdy + rdz * rdz) + 1e-6
    rdx /= rlen
    rdy /= rlen
    rdz /= rlen

    td = np.zeros((H, W), dtype=np.float32)
    hit = np.zeros((H, W), dtype=bool)
    mat = np.zeros((H, W), dtype=np.int32)
    active = np.ones((H, W), dtype=bool)

    for _ in range(MAX_STEPS):
        if not np.any(active):
            break
        px = cam[0] + rdx * td
        py = cam[1] + rdy * td
        pz = cam[2] + rdz * td
        d, m = scene_sdf(px, py, pz, p)
        newly_hit = active & (d < SURF_EPS)
        hit |= newly_hit
        mat = np.where(newly_hit, m, mat)
        active &= (~newly_hit) & (td < MAX_DIST)
        td = np.where(active, td + np.maximum(d, 0.008), td)

    hx, hy, hz = cam[0] + rdx * td, cam[1] + rdy * td, cam[2] + rdz * td
    nx, ny, nz = estimate_normal(hx, hy, hz, p)

    lx, ly, lz = 0.52, 0.74, 0.43
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll

    ndotl = np.maximum(nx * lx + ny * ly + nz * lz, 0.0)
    sh = np.where(hit, soft_shadow(hx + nx * 0.02, hy + ny * 0.02, hz + nz * 0.02, lx, ly, lz, p), 1.0)
    hvx, hvy, hvz = lx - rdx, ly - rdy, lz - rdz
    hvl = np.sqrt(hvx * hvx + hvy * hvy + hvz * hvz) + 1e-6
    spec = np.power(np.maximum((nx * hvx + ny * hvy + nz * hvz) / hvl, 0.0), 30.0)
    fres = np.power(np.clip(1.0 + (nx * rdx + ny * rdy + nz * rdz), 0.0, 1.0), 2.8)

    celeb = p["celeb"]
    comp = p["compiling"]
    pulse = 0.5 + 0.5 * math.sin(t * 9.0)

    # Laptop lid logo color: mint -> pulsing amber (compiling) -> bright gold (BUILD OK!)
    if celeb > 0.05:
        logo_col = (0.45 * (1 - celeb) + 1.00 * celeb, 0.98, 0.86 * (1 - celeb) + 0.34 * celeb)
        mon_col = (0.28, 1.00, 0.52)
    elif comp > 0.5:
        logo_col = (0.98, 0.76 + 0.18 * pulse, 0.28)
        mon_col = (0.92, 0.76 + 0.16 * pulse, 0.24)
    else:
        logo_col = (0.45, 0.98, 0.86)
        mon_col = (0.20, 0.86, 0.72)

    palette = {
        0: (0.76, 0.58, 0.40),
        1: (0.14, 0.18, 0.30),
        2: (0.40, 0.97, 0.83),  # vibrant mint 'ㅌ'
        3: (0.04, 0.05, 0.07),
        4: (1.00, 1.00, 1.00),
        5: (1.00, 0.62, 0.74),
        6: (0.80, 0.84, 0.90),
        7: (0.09, 0.12, 0.17),
        8: logo_col,
        9: (0.95, 0.96, 0.98),
        10: (0.36, 0.88, 0.98),
        11: (0.18, 0.22, 0.30),
        12: mon_col,
        13: (0.68, 0.90, 0.98),
        15: (1.00, 0.50, 0.16),
        16: (0.96, 0.95, 0.93),
        17: (0.36, 0.20, 0.12),
        18: (0.95, 0.97, 1.00),
        19: (0.76, 0.40, 0.28),
        20: (0.28, 0.74, 0.40),
        21: (1.00, 0.88, 0.28),
        22: (0.34, 0.26, 0.22),  # window wood frame
        23: (0.07, 0.11, 0.24),  # starry night sky pane
    }

    r = np.full((H, W), 0.10, dtype=np.float32)
    g = np.full((H, W), 0.14, dtype=np.float32)
    b = np.full((H, W), 0.24, dtype=np.float32)
    for mid, (cr, cg, cb) in palette.items():
        mask = mat == mid
        if np.any(mask):
            r = np.where(mask, cr, r)
            g = np.where(mask, cg, g)
            b = np.where(mask, cb, b)

    # Wood desk subtle grain
    desk_m = mat == 0
    stripe = 0.038 * np.sin(hz * 22.0) + 0.018 * np.sin(hx * 8.0 + hz * 4.0)
    r = np.where(desk_m, r + stripe, r)
    g = np.where(desk_m, g + stripe * 0.8, g)
    b = np.where(desk_m, b + stripe * 0.5, b)

    # Window twinkling stars + soft moon glow!
    win_m = mat == 23
    if np.any(win_m):
        star = (np.sin(hx * 45.0) * np.cos(hy * 42.0)) > 0.96
        tw = 0.5 + 0.5 * math.sin(t * 3.0)
        moon = ((hx + 0.78) ** 2 + (hy - 1.48) ** 2) < 0.018
        r = np.where(win_m & moon, 0.98, np.where(win_m & star, 0.95 * tw, r))
        g = np.where(win_m & moon, 0.95, np.where(win_m & star, 0.96 * tw, g))
        b = np.where(win_m & moon, 0.76, np.where(win_m & star, 1.00, b))

    emissive = (mat == 4) | (mat == 8) | (mat == 10) | (mat == 12) | (mat == 21) | (mat == 23)
    shade = 0.34 + 0.72 * ndotl * sh
    cr = r * shade + 0.30 * spec * sh + 0.18 * fres * (0.65 + 0.35 * celeb)
    cg = g * shade + 0.32 * spec * sh + 0.22 * fres * (0.65 + 0.35 * celeb)
    cb = b * shade + 0.36 * spec * sh + 0.28 * fres

    cr = np.where(emissive, r * 1.12, cr)
    cg = np.where(emissive, g * 1.12, cg)
    cb = np.where(emissive, b * 1.12, cb)

    bowl_m = mat == 13
    if np.any(bowl_m):
        cr = np.where(bowl_m, 0.42 + 0.46 * fres + 0.68 * spec, cr)
        cg = np.where(bowl_m, 0.76 + 0.20 * fres + 0.72 * spec, cg)
        cb = np.where(bowl_m, 0.94 + 0.06 * fres + 0.76 * spec, cb)

    img_arr = np.power(np.clip(np.stack([cr, cg, cb], axis=-1), 0.0, 1.0), 1.0 / 2.2)
    img = Image.fromarray((img_arr * 255.0).astype(np.uint8), mode="RGB")

    # Crisp TrevorJohabTown subtitle bar (auto-sized!)
    font_path = "/workspace/downloads/TrevorJohabTown-Regular.ttf"
    if os.path.exists(font_path):
        draw = ImageDraw.Draw(img)
        f_sm = ImageFont.truetype(font_path, 13)
        act = p["act"]
        if act == 1:
            cap, col = "1막 · 민트 ㅌ 트래버 코딩 시작!", (150, 255, 224)
        elif act == 2:
            cap, col = "2막 · DSi & 금붕어 -2어 구경 중...", (255, 220, 120)
        elif act == 3:
            cap, col = "3막 · BUILD OK! 황금 로고 번쩍!", (255, 236, 100)
        else:
            cap, col = "4막 · 오늘도 조합 완료! 안녕~", (190, 255, 238)
        bbox = draw.textbbox((15, H - 23), cap, font=f_sm)
        draw.rectangle([8, H - 26, bbox[2] + 10, H - 4], fill=(16, 22, 34))
        draw.text((15, H - 23), cap, font=f_sm, fill=col)

    out_path = os.path.join(OUT_DIR, f"frame_{frame_idx:04d}.png")
    img.save(out_path)
    return out_path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"

    if mode == "test":
        t0 = time.time()
        for idx in (45, 225, 360, 540):
            print("Saved", render_frame(idx))
        print(f"4 test frames in {time.time() - t0:.2f}s")
        return

    t0 = time.time()
    print(f"Rendering {TOTAL_FRAMES} frames (20s v2) using 4 workers...")
    with Pool(4) as pool:
        for i, _ in enumerate(pool.imap_unordered(render_frame, range(TOTAL_FRAMES)), 1):
            if i % 100 == 0 or i == TOTAL_FRAMES:
                print(f"  {i}/{TOTAL_FRAMES} ({time.time() - t0:.1f}s)")

    shutil.copy(os.path.join(OUT_DIR, "frame_0540.png"), PREVIEW_OUT)

    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(OUT_DIR, "frame_%04d.png"),
        "-i", BGM_PATH,
        "-t", f"{DURATION:.2f}",
        "-vf", "scale=1280:720:flags=lanczos",
        "-af", f"afade=t=in:st=0:d=0.5,afade=t=out:st={DURATION - 1.2:.2f}:d=1.2,volume=0.85",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        "-shortest",
        MP4_OUT,
    ]
    subprocess.run(cmd, check=True)
    print(f"DONE v2 in {time.time() - t0:.1f}s -> {MP4_OUT}")


if __name__ == "__main__":
    main()
