from PIL import Image, ImageDraw

FRAME_W, FRAME_H = 32, 32
FRAMES = 4

# Palette
TRANSPARENT  = (0,   0,   0,   0)
ROBE         = (72,  52,  140, 255)
ROBE_DARK    = (48,  32,  100, 255)
ROBE_LIGHT   = (110, 85,  180, 255)   # highlight edge when robe sways
SKIN         = (230, 190, 140, 255)
HAT          = (40,  28,  90,  255)
HAT_BRIM     = (60,  42,  120, 255)
STAFF        = (139, 90,  43,  255)
STAFF_LIGHT  = (180, 130, 70,  255)
EYES         = (255, 255, 255, 255)
EYE_PUPIL    = (20,  20,  60,  255)
EYEBROW      = (55,  35,  15,  255)   # dark brown
NOSE         = (200, 155, 105, 255)   # darker skin tone
MOUTH        = (180, 100,  80, 255)   # muted red
BEARD        = (240, 240, 235, 255)   # off-white
BEARD_SHAD   = (190, 188, 182, 255)   # beard shadow/depth

# Orb: dim → medium → bright → medium  (high contrast pulse)
ORB_CORE = [
    (40,  100, 255, 255),   # frame 0 — dim blue
    (120, 200, 255, 255),   # frame 1 — medium
    (230, 245, 255, 255),   # frame 2 — white-hot
    (100, 170, 255, 255),   # frame 3 — medium-dim
]
ORB_GLOW = [
    (20,  50,  160, 200),   # frame 0
    (60,  130, 220, 210),   # frame 1
    (160, 210, 255, 220),   # frame 2
    (50,  100, 200, 200),   # frame 3
]

# Per-frame animation params
# hat_dy: hat vertical offset (0 or -1)
# robe_sway: horizontal skew applied to robe bottom (+1, 0, -1)
ANIM = [
    {"hat_dy": 0,  "robe_sway":  0},   # frame 0 — neutral
    {"hat_dy": -1, "robe_sway":  1},   # frame 1 — hat up, robe right
    {"hat_dy": -1, "robe_sway":  1},   # frame 2 — held up (orb peak)
    {"hat_dy": 0,  "robe_sway": -1},   # frame 3 — hat back, robe left
]


def draw_frame(draw: ImageDraw.ImageDraw, ox: int, frame: int) -> None:
    a = ANIM[frame]
    hat_dy   = a["hat_dy"]
    sway     = a["robe_sway"]

    # ── staff ─────────────────────────────────────────────────────────────
    for y in range(7, 29):
        col = STAFF_LIGHT if y % 3 == 0 else STAFF
        draw.point((ox + 22, y), col)

    # ── robe body (swaying trapezoid) ─────────────────────────────────────
    # Base center at x=16; bottom sways by `sway` pixels
    for y in range(15, 29):
        t        = (y - 15) / 13.0          # 0.0 → 1.0 top→bottom
        width    = int(8 + t * 7)           # 8 → 15 px wide
        center   = 16 + int(t * sway)       # bottom shifts with sway
        x0       = ox + center - width // 2
        x1       = x0 + width
        for x in range(x0, x1):
            if x == x0:
                col = ROBE_LIGHT if sway > 0 else ROBE_DARK
            elif x == x1 - 1:
                col = ROBE_DARK if sway > 0 else ROBE_LIGHT
            else:
                col = ROBE
            draw.point((x, y), col)

    # ── head ──────────────────────────────────────────────────────────────
    head_y0 = 11
    for y in range(head_y0, head_y0 + 4):
        for x in range(ox + 12, ox + 21):
            draw.point((x, y), SKIN)

    # ── face details ──────────────────────────────────────────────────────
    # simple eyes — single pixel pupils
    eye_y = head_y0 + 1
    draw.point((ox + 14, eye_y), EYE_PUPIL)
    draw.point((ox + 18, eye_y), EYE_PUPIL)

    # ── beard ─────────────────────────────────────────────────────────────
    # triangular, 5 rows below mouth, tapers to point
    beard_rows = [
        range(ox + 13, ox + 20),   # y+0  wide
        range(ox + 13, ox + 20),   # y+1
        range(ox + 14, ox + 19),   # y+2  narrow
        range(ox + 14, ox + 18),   # y+3
        range(ox + 15, ox + 17),   # y+4  tip
    ]
    for i, row in enumerate(beard_rows):
        by = head_y0 + 4 + i
        for x in row:
            # shadow on edges, highlight in center
            if x == row.start or x == row.stop - 1:
                draw.point((x, by), BEARD_SHAD)
            else:
                draw.point((x, by), BEARD)

    # ── hat cone (shifts with hat_dy) ─────────────────────────────────────
    hat_base = 10 + hat_dy
    for y in range(4 + hat_dy, hat_base + 1):
        half = (hat_base - y) // 2 + 1
        cx   = ox + 16
        for x in range(cx - half, cx + half + 1):
            draw.point((x, y), HAT)
    # brim
    for x in range(ox + 11, ox + 22):
        draw.point((x, hat_base), HAT_BRIM)
    draw.point((ox + 10, hat_base), HAT_BRIM)
    draw.point((ox + 22, hat_base), HAT_BRIM)

    # ── eyes ──────────────────────────────────────────────────────────────
    eye_y = head_y0 + 1
    draw.point((ox + 14, eye_y), EYE_PUPIL)
    draw.point((ox + 18, eye_y), EYE_PUPIL)

    # ── orb (glow ring + bright core, floats with hat) ────────────────────
    orb_cx = ox + 22
    orb_cy = 4 + hat_dy          # orb tip tracks hat

    # outer glow ring (radius ~3)
    glow = ORB_GLOW[frame]
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if 5 <= dx*dx + dy*dy <= 9:
                draw.point((orb_cx + dx, orb_cy + dy), glow)

    # inner core (radius ~2)
    core = ORB_CORE[frame]
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx*dx + dy*dy <= 4:
                draw.point((orb_cx + dx, orb_cy + dy), core)

    # specular highlight on core
    if frame == 2:
        draw.point((orb_cx - 1, orb_cy - 1), (255, 255, 255, 255))

    # ── arms ──────────────────────────────────────────────────────────────
    arm_base_y = 17
    # left arm — sways opposite to robe bottom
    lx = ox + 12 - sway
    draw.line([(ox + 13, arm_base_y), (lx, arm_base_y + 4)], fill=ROBE_DARK)
    # right arm — holds staff
    draw.line([(ox + 20, arm_base_y), (ox + 22, arm_base_y - 2)], fill=ROBE_DARK)


sheet = Image.new("RGBA", (FRAME_W * FRAMES, FRAME_H), TRANSPARENT)
draw  = ImageDraw.Draw(sheet)

for i in range(FRAMES):
    draw_frame(draw, i * FRAME_W, i)

out_path = r"C:\projetos\teste\sprite sheet\mago_idle.png"
sheet.save(out_path)
print(f"Saved: {out_path}  ({FRAME_W * FRAMES}x{FRAME_H})")
