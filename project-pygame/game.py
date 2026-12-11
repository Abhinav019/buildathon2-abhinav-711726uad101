import math
import random
import sys
import pygame

pygame.init()

WIDTH, HEIGHT = 1140, 740
FPS = 60
MAX_LEVELS = 100
QUICK_LEVELS = [1, 10, 25, 50, 75, 100]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Lep's World 2D - Realistic Animals & Enhanced Graphics")
clock = pygame.time.Clock()

hud_font = pygame.font.SysFont("arial", 18, bold=True)
btn_font = pygame.font.SysFont("arial", 15, bold=True)
small_font = pygame.font.SysFont("arial", 13, bold=True)
big_font = pygame.font.SysFont("arial", 40, bold=True)

# Palette
HILL_FAR = (20, 83, 45)
HILL_NEAR = (21, 128, 61)
GRASS_TOP = (74, 222, 128)
GRASS_DARK = (34, 197, 94)
SOIL_DARK = (113, 63, 18)
SOIL_LIGHT = (146, 64, 14)
MOVING_COL = (14, 165, 233)
SPRING_COL = (250, 204, 21)
SPIKE_COL = (226, 232, 240)
BREEZE_COL = (125, 211, 252)
GOAL_COL = (34, 211, 238)
LINE_COL = (248, 250, 252)
TEXT_COL = (248, 250, 252)

# Animal palettes
FROG_MAIN = (34, 197, 94)
FROG_SHADE = (21, 128, 61)
BIRD_MAIN = (249, 115, 22)
BIRD_SHADE = (194, 65, 12)
QUAD_MAIN = (225, 29, 72)
QUAD_SHADE = (159, 18, 57)

# Realistic human proportions & colours
SKIN_COL = (241, 194, 125)
SKIN_SHADE = (214, 162, 96)
SHIRT_COL = (37, 99, 235)
PANTS_COL = (30, 41, 59)
SHOE_COL = (15, 23, 42)
HAIR_COL = (74, 44, 24)
SCARF_COL = (244, 63, 94)

JOY_CENTER = (122, HEIGHT - 56)
JOY_RADIUS = 44
KNOB_MAX = 29
JUMP_BTN = pygame.Rect(WIDTH - 116, HEIGHT - 80, 94, 48)
DASH_BTN = pygame.Rect(WIDTH - 216, HEIGHT - 80, 90, 48)

GROUND_Y = 545.0
GRAVITY = 0.58
JUMP_VEL = -13.2
SPRING_VEL = -17.5

ARCHETYPES = ("high_steps", "spring_canyon", "breeze_ascension", "moving_bridges", "gauntlet_dash")
ANIMAL_KINDS = ("frog", "bird", "quad")


def make_animal(kind, rng, min_x, max_x, diff, seg_idx):
    base_x = rng.uniform(min_x + 20.0, max_x - 20.0)
    dir_sign = rng.choice((-1.0, 1.0))
    if kind == "frog":
        return {
            "kind": "frog",
            "x": base_x,
            "y": GROUND_Y - 14.0,
            "base_y": GROUND_Y - 14.0,
            "vx": dir_sign * (1.3 + diff * 1.1),
            "vy": 0.0,
            "min_x": min_x,
            "max_x": max_x,
            "r": 16.0,
            "hop_cd": rng.randint(15, 45),
            "anim_t": rng.uniform(0.0, math.tau),
            "alive": True,
        }
    if kind == "bird":
        flight_y = rng.uniform(315.0, 415.0)
        return {
            "kind": "bird",
            "x": base_x,
            "y": flight_y,
            "base_y": flight_y,
            "vx": dir_sign * (1.7 + diff * 1.4),
            "vy": 0.0,
            "min_x": min_x,
            "max_x": max_x,
            "r": 16.0,
            "anim_t": rng.uniform(0.0, math.tau),
            "alive": True,
        }
    return {
        "kind": "quad",
        "x": base_x,
        "y": GROUND_Y - 16.0,
        "base_y": GROUND_Y - 16.0,
        "vx": dir_sign * (1.6 + diff * 1.6 + (seg_idx % 2) * 0.25),
        "vy": 0.0,
        "min_x": min_x,
        "max_x": max_x,
        "r": 18.0,
        "anim_t": rng.uniform(0.0, math.tau),
        "alive": True,
    }


def build_level(level_num):
    """Build one of 100 distinct levels using prime-mixed seeds and archetype variation."""
    level_num = max(1, min(MAX_LEVELS, level_num))
    seed = (level_num * 104729 + 7919) * 31 + level_num * 131
    rng = random.Random(seed)
    diff = (level_num - 1) / float(MAX_LEVELS - 1)
    archetype = ARCHETYPES[(level_num * 7 + (level_num // 5)) % len(ARCHETYPES)]

    num_segments = 4 + ((level_num * 3) % 5) + (1 if level_num >= 60 else 0)
    static_plats = []
    movers = []
    springs = []
    spikes = []
    animals = []
    breezes = []
    coins = []

    cursor_x = 0.0
    for seg_idx in range(num_segments):
        seg_w = rng.uniform(580.0, 900.0)
        static_plats.append(pygame.Rect(int(cursor_x), int(GROUND_Y), int(seg_w), 120))

        if archetype == "high_steps":
            ledge_count = 3
            base_y = 435.0 - (seg_idx % 2) * 35.0
            drop_step = 48.0
        elif archetype == "breeze_ascension":
            ledge_count = 2
            base_y = 350.0
            drop_step = 0.0
        else:
            ledge_count = 2 + (seg_idx % 2)
            base_y = 420.0 - diff * 20.0
            drop_step = 32.0

        step_span = (seg_w - 170.0) / max(1, ledge_count)
        for l_idx in range(ledge_count):
            lx = cursor_x + 95.0 + l_idx * step_span + rng.uniform(-22.0, 22.0)
            ly = max(255.0, min(460.0, base_y - l_idx * drop_step + rng.uniform(-18.0, 18.0)))
            lw = rng.uniform(125.0, 175.0)
            static_plats.append(pygame.Rect(int(lx), int(ly), int(lw), 24))
            coins.append({"x": lx + lw * 0.5, "y": ly - 24.0, "r": 11.0, "collected": False})

        spring_count = 2 if archetype == "spring_canyon" else 1
        for s_i in range(spring_count):
            sx = cursor_x + seg_w * (0.28 + s_i * 0.36) + rng.uniform(-25.0, 25.0)
            springs.append(pygame.Rect(int(sx), int(GROUND_Y) - 14, 42, 14))

        spike_count = 1 + ((level_num + seg_idx) % 2) + (1 if archetype == "gauntlet_dash" else 0)
        for sp_i in range(spike_count):
            hk_x = cursor_x + 175.0 + sp_i * 210.0 + rng.uniform(-25.0, 25.0)
            if hk_x + 75.0 < cursor_x + seg_w - 45.0:
                hk_w = 46 + ((level_num + sp_i) % 3) * 10
                spikes.append(pygame.Rect(int(hk_x), int(GROUND_Y) - 16, hk_w, 16))

        c_min = cursor_x + 75.0
        c_max = cursor_x + seg_w - 75.0
        if c_max - c_min > 120.0:
            kind_a = ANIMAL_KINDS[(level_num + seg_idx) % len(ANIMAL_KINDS)]
            animals.append(make_animal(kind_a, rng, c_min, c_max, diff, seg_idx))
            if level_num >= 6 and seg_idx % 2 == 0:
                kind_b = ANIMAL_KINDS[(level_num + seg_idx + 1) % len(ANIMAL_KINDS)]
                animals.append(make_animal(kind_b, rng, c_min, c_max, diff, seg_idx + 1))

        if archetype == "breeze_ascension" or (level_num >= 4 and (seg_idx + level_num) % 2 == 0):
            bz_x = cursor_x + seg_w * rng.uniform(0.45, 0.72)
            breezes.append(pygame.Rect(int(bz_x), 245, 76, 300))

        cursor_x += seg_w

        if seg_idx < num_segments - 1:
            gap_w = 105.0 + diff * 55.0 + (seg_idx % 2) * 18.0
            bridge_x = cursor_x + 10.0
            bridge_y = rng.uniform(375.0, 445.0)
            vertical_mode = archetype == "moving_bridges" and (seg_idx % 2 == 1)
            movers.append({
                "rect": pygame.Rect(int(bridge_x), int(bridge_y), 124, 22),
                "ax": bridge_x,
                "ay": bridge_y,
                "amp_x": 0.0 if vertical_mode else rng.uniform(35.0, 75.0),
                "amp_y": rng.uniform(45.0, 75.0) if vertical_mode else 0.0,
                "spd": 0.022 + diff * 0.018 + (seg_idx % 3) * 0.004,
                "phase": rng.uniform(0.0, math.tau),
                "dx": 0.0,
                "dy": 0.0,
            })
            cursor_x += gap_w

    final_pad_w = 340.0
    static_plats.append(pygame.Rect(int(cursor_x), int(GROUND_Y), int(final_pad_w), 120))
    goal_x = cursor_x + final_pad_w - 95.0
    goal_y = GROUND_Y - 64.0
    world_w = cursor_x + final_pad_w

    return {
        "level_num": level_num,
        "archetype": archetype,
        "world_w": world_w,
        "static_plats": static_plats,
        "movers": movers,
        "springs": springs,
        "spikes": spikes,
        "animals": animals,
        "breezes": breezes,
        "coins": coins,
        "goal_x": goal_x,
        "goal_y": goal_y,
    }


def reset_game(level_num=1, keep_score=False, score=0, lives=3):
    lvl = build_level(level_num)
    return {
        "level": lvl,
        "px": 110.0,
        "py": GROUND_Y - 24.0,
        "pvx": 0.0,
        "pvy": 0.0,
        "pw": 26.0,
        "ph": 48.0,
        "on_ground": False,
        "coyote_timer": 0,
        "jump_buffer": 0,
        "dash_cd": 0,
        "dash_timer": 0,
        "facing": 1,
        "walk_phase": 0.0,
        "cam_x": 0.0,
        "score": score if keep_score else 0,
        "lives": lives if keep_score else 3,
        "joy_dragging": False,
        "joy_vx": 0.0,
        "joy_vy": 0.0,
        "paused": False,
        "all_clear": False,
        "game_over": False,
    }


def queue_jump(state):
    state["jump_buffer"] = 8


def trigger_dash(state):
    if state["dash_cd"] <= 0 and not state["game_over"] and not state["all_clear"]:
        state["dash_timer"] = 12
        state["dash_cd"] = 42
        state["pvx"] = state["facing"] * 10.6


def update_joy(state, mx, my):
    dx = mx - JOY_CENTER[0]
    dy = my - JOY_CENTER[1]
    d = math.hypot(dx, dy)
    if d > KNOB_MAX:
        dx = (dx / d) * KNOB_MAX
        dy = (dy / d) * KNOB_MAX
    state["joy_vx"] = dx / KNOB_MAX
    state["joy_vy"] = dy / KNOB_MAX


def update_animal(an):
    an["anim_t"] += 0.16
    kind = an["kind"]

    if kind == "frog":
        if an["y"] < an["base_y"] or an["vy"] != 0.0:
            an["x"] += an["vx"]
            an["vy"] += 0.45
            an["y"] += an["vy"]
            if an["y"] >= an["base_y"]:
                an["y"] = an["base_y"]
                an["vy"] = 0.0
                an["hop_cd"] = 22
        else:
            an["hop_cd"] -= 1
            if an["hop_cd"] <= 0:
                an["vy"] = -8.2

        if an["x"] - an["r"] < an["min_x"]:
            an["x"] = an["min_x"] + an["r"]
            an["vx"] = abs(an["vx"])
        elif an["x"] + an["r"] > an["max_x"]:
            an["x"] = an["max_x"] - an["r"]
            an["vx"] = -abs(an["vx"])

    elif kind == "bird":
        an["x"] += an["vx"]
        an["y"] = an["base_y"] + math.sin(an["anim_t"] * 0.45) * 28.0
        if an["x"] - an["r"] < an["min_x"]:
            an["x"] = an["min_x"] + an["r"]
            an["vx"] = abs(an["vx"])
        elif an["x"] + an["r"] > an["max_x"]:
            an["x"] = an["max_x"] - an["r"]
            an["vx"] = -abs(an["vx"])

    else:
        an["x"] += an["vx"]
        an["y"] = an["base_y"] - abs(math.sin(an["anim_t"])) * 4.0
        if an["x"] - an["r"] < an["min_x"]:
            an["x"] = an["min_x"] + an["r"]
            an["vx"] = abs(an["vx"])
        elif an["x"] + an["r"] > an["max_x"]:
            an["x"] = an["max_x"] - an["r"]
            an["vx"] = -abs(an["vx"])


def draw_animal(an, cam_x):
    """Draw a more realistic multi-part animal silhouette with limbs and shading."""
    cx = int(an["x"] - cam_x)
    cy = int(an["y"])
    if cx < -70 or cx > WIDTH + 70:
        return

    f = 1 if an["vx"] >= 0 else -1
    kind = an["kind"]

    # Ground shadow when frog or bird is above ground
    if kind in ("frog", "bird"):
        sh_y = int(an["base_y"] + 12) if kind == "frog" else int(GROUND_Y + 4)
        pygame.draw.ellipse(screen, (10, 45, 24), (cx - 14, sh_y - 3, 28, 6))

    if kind == "frog":
        airborne = an["y"] < an["base_y"] - 2.0
        # Hind thigh & shin/foot
        hip_x, hip_y = cx - f * 6, cy + 3
        knee_x = hip_x - f * (8 if airborne else 5)
        knee_y = hip_y - (4 if airborne else 6)
        foot_x = knee_x - f * (6 if airborne else 3)
        foot_y = cy + 9
        pygame.draw.line(screen, FROG_SHADE, (hip_x, hip_y), (knee_x, knee_y), 5)
        pygame.draw.line(screen, FROG_MAIN, (knee_x, knee_y), (foot_x, foot_y), 4)
        pygame.draw.line(screen, FROG_MAIN, (foot_x, foot_y), (foot_x + f * 6, foot_y), 3)

        # Front limb
        pygame.draw.line(screen, FROG_MAIN, (cx + f * 6, cy + 4), (cx + f * 9, cy + 10), 3)

        # Rounded body + spot + bulging eye
        pygame.draw.ellipse(screen, FROG_SHADE, (cx - 13, cy - 4, 26, 14))
        pygame.draw.ellipse(screen, FROG_MAIN, (cx - 13, cy - 7, 26, 14))
        pygame.draw.ellipse(screen, LINE_COL, (cx - 13, cy - 7, 26, 14), width=1)
        pygame.draw.circle(screen, FROG_SHADE, (cx - f * 2, cy - 2), 3)
        pygame.draw.circle(screen, FROG_MAIN, (cx + f * 8, cy - 9), 4)
        pygame.draw.circle(screen, (15, 23, 42), (cx + f * 9, cy - 9), 2)

    elif kind == "bird":
        wing_angle = math.sin(an["anim_t"] * 1.35)
        wing_tip_y = int(cy - 4 + wing_angle * 12)
        wing_tip_x = int(cx - f * 4 - abs(wing_angle) * 6)

        # Tail feathers
        tail_poly = [(cx - f * 12, cy - 1), (cx - f * 22, cy - 6), (cx - f * 21, cy + 3)]
        pygame.draw.polygon(screen, BIRD_SHADE, tail_poly)

        # Body (shaded belly + main plumage)
        pygame.draw.ellipse(screen, BIRD_SHADE, (cx - 13, cy - 5, 26, 14))
        pygame.draw.ellipse(screen, BIRD_MAIN, (cx - 13, cy - 8, 26, 12))
        pygame.draw.ellipse(screen, LINE_COL, (cx - 13, cy - 8, 26, 14), width=1)

        # Head & beak
        hx = cx + f * 10
        hy = cy - 5
        pygame.draw.circle(screen, BIRD_MAIN, (hx, hy), 7)
        pygame.draw.circle(screen, LINE_COL, (hx, hy), 7, width=1)
        beak = [(hx + f * 6, hy - 2), (hx + f * 14, hy + 1), (hx + f * 6, hy + 3)]
        pygame.draw.polygon(screen, SPRING_COL, beak)
        pygame.draw.circle(screen, (15, 23, 42), (hx + f * 2, hy - 1), 2)

        # Flapping wing
        wing_poly = [(cx + f * 2, cy - 3), (cx - f * 6, cy - 5), (wing_tip_x, wing_tip_y)]
        pygame.draw.polygon(screen, LINE_COL, wing_poly)
        pygame.draw.polygon(screen, BIRD_SHADE, wing_poly, width=1)

    else:  # quad (four-legged runner with tail, ears, snout, and shaded coat)
        stride = math.sin(an["anim_t"]) * 8.0
        tail_wag = math.cos(an["anim_t"] * 0.9) * 5.0

        # Wagging tail
        pygame.draw.line(
            screen,
            QUAD_SHADE,
            (cx - f * 12, cy - 3),
            (int(cx - f * 22), int(cy - 8 + tail_wag)),
            4,
        )

        # Far-side legs (shaded)
        pygame.draw.line(screen, QUAD_SHADE, (cx - f * 8, cy + 4), (int(cx - f * 8 - stride), cy + 14), 4)
        pygame.draw.line(screen, QUAD_SHADE, (cx + f * 7, cy + 4), (int(cx + f * 7 + stride), cy + 14), 4)

        # Torso with belly shade
        pygame.draw.rect(screen, QUAD_SHADE, (cx - 13, cy - 2, 26, 9), border_radius=5)
        pygame.draw.rect(screen, QUAD_MAIN, (cx - 13, cy - 8, 26, 12), border_radius=5)
        pygame.draw.rect(screen, LINE_COL, (cx - 13, cy - 8, 26, 14), width=1, border_radius=5)

        # Near-side legs
        pygame.draw.line(screen, QUAD_MAIN, (cx - f * 7, cy + 4), (int(cx - f * 7 + stride), cy + 14), 4)
        pygame.draw.line(screen, QUAD_MAIN, (cx + f * 8, cy + 4), (int(cx + f * 8 - stride), cy + 14), 4)

        # Head, ear & muzzle
        hx = cx + f * 12
        hy = cy - 7
        pygame.draw.polygon(screen, QUAD_SHADE, [(hx - f * 2, hy - 5), (hx - f * 5, hy - 13), (hx + f * 3, hy - 6)])
        pygame.draw.circle(screen, QUAD_MAIN, (hx, hy), 7)
        pygame.draw.circle(screen, LINE_COL, (hx, hy), 7, width=1)
        pygame.draw.rect(screen, QUAD_MAIN, (hx + f * 3 - (4 if f < 0 else 0), hy - 2, 8, 5), border_radius=2)
        pygame.draw.circle(screen, (15, 23, 42), (hx + f * 2, hy - 2), 2)


def draw_parallax(cam_x, level_num):
    a_r = 18 + ((level_num * 37) % 55)
    a_g = 32 + ((level_num * 53) % 75)
    a_b = 95 + ((level_num * 29) % 110)

    b_r = 45 + ((level_num * 43) % 85)
    b_g = 120 + ((level_num * 31) % 85)
    b_b = 185 + ((level_num * 19) % 65)

    sky_a = (min(255, a_r), min(255, a_g), min(255, a_b))
    sky_b = (min(255, b_r), min(255, b_g), min(255, b_b))

    bands = 8
    for i in range(bands):
        t = i / float(bands)
        col = tuple(int(sky_a[c] + (sky_b[c] - sky_a[c]) * t) for c in range(3))
        y0 = int(i * (580 / bands))
        y1 = int((i + 1) * (580 / bands)) + 1
        pygame.draw.rect(screen, col, (0, y0, WIDTH, y1 - y0))

    # Sun / celestial disc in upper sky
    sun_x = int(WIDTH * 0.78 - (cam_x * 0.04) % 140)
    pygame.draw.circle(screen, (254, 249, 195), (sun_x, 110), 28)

    # Drifting clouds
    cloud_shift = int(cam_x * 0.12) % 420
    for cl_x in range(-420 - cloud_shift, WIDTH + 420, 420):
        pygame.draw.ellipse(screen, (241, 245, 249), (cl_x + 40, 130, 96, 26))
        pygame.draw.ellipse(screen, (241, 245, 249), (cl_x + 65, 118, 54, 24))

    screen.fill((15, 23, 42), (0, 580, WIDTH, HEIGHT - 580))

    far_shift = int(cam_x * 0.22) % 360
    for hx in range(-360 - far_shift, WIDTH + 360, 360):
        pygame.draw.circle(screen, HILL_FAR, (hx + 180, 545), 140)

    near_shift = int(cam_x * 0.45) % 280
    for hx in range(-280 - near_shift, WIDTH + 280, 280):
        pygame.draw.circle(screen, HILL_NEAR, (hx + 140, 560), 105)


def draw_plat_box(scr, is_mover=False):
    if scr.right < -60 or scr.left > WIDTH + 60:
        return
    base_col = MOVING_COL if is_mover else SOIL_DARK
    inner_col = (56, 189, 248) if is_mover else SOIL_LIGHT
    top_col = (186, 230, 253) if is_mover else GRASS_TOP
    trim_col = (2, 132, 199) if is_mover else GRASS_DARK

    pygame.draw.rect(screen, base_col, scr, border_radius=6)
    inner = pygame.Rect(scr.left + 4, scr.top + 10, max(4, scr.width - 8), max(4, scr.height - 12))
    pygame.draw.rect(screen, inner_col, inner, border_radius=4)
    pygame.draw.rect(screen, top_col, pygame.Rect(scr.left, scr.top, scr.width, 9), border_radius=5)
    pygame.draw.rect(screen, trim_col, pygame.Rect(scr.left + 2, scr.top + 8, max(2, scr.width - 4), 3))
    pygame.draw.rect(screen, LINE_COL, scr, width=2, border_radius=6)


def draw_spikes(scr):
    if scr.right < -40 or scr.left > WIDTH + 40:
        return
    tooth_w = 14
    x = scr.left
    while x + tooth_w <= scr.right + 2:
        pts = [(x, scr.bottom), (x + tooth_w // 2, scr.top), (x + tooth_w, scr.bottom)]
        pygame.draw.polygon(screen, SPIKE_COL, pts)
        pygame.draw.polygon(screen, (15, 23, 42), pts, width=1)
        x += tooth_w


def draw_breeze(scr):
    if scr.right < -40 or scr.left > WIDTH + 40:
        return
    pygame.draw.rect(screen, BREEZE_COL, scr, width=2, border_radius=8)
    for line_x in (scr.left + 18, scr.left + 38, scr.left + 58):
        pygame.draw.line(screen, BREEZE_COL, (line_x, scr.bottom - 12), (line_x, scr.top + 12), 2)


def draw_human(state):
    """Draw an articulated human character (head, neck, torso, two-joint limbs)."""
    cx = int(state["px"] - state["cam_x"])
    bottom_y = int(state["py"] + state["ph"] * 0.5)
    f = state["facing"]

    if state["dash_timer"] > 0:
        pygame.draw.line(screen, SCARF_COL, (cx - f * 5, bottom_y - 31), (cx - f * 26, bottom_y - 28), 5)

    moving = state["on_ground"] and abs(state["pvx"]) > 0.4
    swing = math.sin(state["walk_phase"]) * 9.0 if moving else (6.0 if not state["on_ground"] else 0.0)

    hip_x, hip_y = cx, bottom_y - 18
    shoulder_x, shoulder_y = cx, bottom_y - 33
    head_x, head_y = cx + f * 1, bottom_y - 42

    b_knee_x = int(hip_x - swing * 0.55)
    b_knee_y = hip_y + 8
    b_foot_x = int(hip_x - swing)
    b_foot_y = bottom_y - 3
    pygame.draw.line(screen, PANTS_COL, (hip_x, hip_y), (b_knee_x, b_knee_y), 5)
    pygame.draw.line(screen, PANTS_COL, (b_knee_x, b_knee_y), (b_foot_x, b_foot_y), 4)
    pygame.draw.rect(screen, SHOE_COL, (b_foot_x - 3, b_foot_y - 2, 9 if f >= 0 else 8, 4), border_radius=2)

    b_elbow_x = int(shoulder_x + swing * 0.45)
    b_elbow_y = shoulder_y + 7
    b_hand_x = int(shoulder_x + swing * 0.85)
    b_hand_y = shoulder_y + 13
    pygame.draw.line(screen, SKIN_SHADE, (shoulder_x, shoulder_y + 2), (b_elbow_x, b_elbow_y), 3)
    pygame.draw.line(screen, SKIN_SHADE, (b_elbow_x, b_elbow_y), (b_hand_x, b_hand_y), 3)

    pygame.draw.line(screen, SKIN_COL, (cx, shoulder_y), (cx, shoulder_y - 4), 5)
    torso_poly = [
        (shoulder_x - 7, shoulder_y),
        (shoulder_x + 7, shoulder_y),
        (hip_x + 5, hip_y + 1),
        (hip_x - 5, hip_y + 1),
    ]
    pygame.draw.polygon(screen, SHIRT_COL, torso_poly)
    pygame.draw.polygon(screen, LINE_COL, torso_poly, width=1)

    f_knee_x = int(hip_x + swing * 0.55)
    f_knee_y = hip_y + 8
    f_foot_x = int(hip_x + swing)
    f_foot_y = bottom_y - 3
    pygame.draw.line(screen, PANTS_COL, (hip_x, hip_y), (f_knee_x, f_knee_y), 5)
    pygame.draw.line(screen, PANTS_COL, (f_knee_x, f_knee_y), (f_foot_x, f_foot_y), 4)
    pygame.draw.rect(screen, SHOE_COL, (f_foot_x - 3, f_foot_y - 2, 9 if f >= 0 else 8, 4), border_radius=2)

    f_elbow_x = int(shoulder_x - swing * 0.45)
    f_elbow_y = shoulder_y + 7
    f_hand_x = int(shoulder_x - swing * 0.85)
    f_hand_y = shoulder_y + 13
    pygame.draw.line(screen, SKIN_COL, (shoulder_x, shoulder_y + 2), (f_elbow_x, f_elbow_y), 4)
    pygame.draw.line(screen, SKIN_COL, (f_elbow_x, f_elbow_y), (f_hand_x, f_hand_y), 3)

    pygame.draw.circle(screen, SKIN_COL, (head_x, head_y), 7)
    pygame.draw.circle(screen, LINE_COL, (head_x, head_y), 7, width=1)
    pygame.draw.arc(screen, HAIR_COL, (head_x - 7, head_y - 8, 14, 10), 0.0, math.pi, 4)
    pygame.draw.circle(screen, (15, 23, 42), (head_x + f * 3, head_y), 2)


state = reset_game(1)

while True:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            cur_lvl = state["level"]["level_num"]
            if event.key == pygame.K_r:
                state = reset_game(cur_lvl, keep_score=False)
            elif event.key == pygame.K_n and cur_lvl < MAX_LEVELS:
                state = reset_game(cur_lvl + 1, keep_score=True, score=state["score"], lives=max(1, state["lives"]))
            elif event.key == pygame.K_b and cur_lvl > 1:
                state = reset_game(cur_lvl - 1, keep_score=True, score=state["score"], lives=max(1, state["lives"]))
            elif event.key == pygame.K_g:
                next_q = QUICK_LEVELS[0]
                for q in QUICK_LEVELS:
                    if q > cur_lvl:
                        next_q = q
                        break
                state = reset_game(next_q, keep_score=True, score=state["score"], lives=max(1, state["lives"]))
            elif event.key == pygame.K_p and not state["game_over"] and not state["all_clear"]:
                state["paused"] = not state["paused"]
            elif event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP) and not state["paused"]:
                queue_jump(state)
            elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_e) and not state["paused"]:
                trigger_dash(state)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if math.hypot(mx - JOY_CENTER[0], my - JOY_CENTER[1]) <= JOY_RADIUS + 18:
                state["joy_dragging"] = True
                update_joy(state, mx, my)
            elif JUMP_BTN.collidepoint(mx, my) and not state["paused"]:
                queue_jump(state)
            elif DASH_BTN.collidepoint(mx, my) and not state["paused"]:
                trigger_dash(state)

        elif event.type == pygame.MOUSEMOTION and state["joy_dragging"]:
            mx, my = event.pos
            update_joy(state, mx, my)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if state["joy_dragging"]:
                state["joy_dragging"] = False
                state["joy_vx"] = 0.0
                state["joy_vy"] = 0.0

    keys = pygame.key.get_pressed()
    kmx = (1 if keys[pygame.K_RIGHT] or keys[pygame.K_d] else 0) - (
        1 if keys[pygame.K_LEFT] or keys[pygame.K_a] else 0
    )
    move_x = state["joy_vx"] if state["joy_dragging"] else float(kmx)
    move_x = max(-1.0, min(1.0, move_x))

    if not state["paused"] and not state["game_over"] and not state["all_clear"]:
        lvl = state["level"]
        world_w = lvl["world_w"]

        for m in lvl["movers"]:
            m["phase"] += m["spd"]
            old_x = float(m["rect"].x)
            old_y = float(m["rect"].y)
            new_x = m["ax"] + math.sin(m["phase"]) * m["amp_x"]
            new_y = m["ay"] + math.cos(m["phase"]) * m["amp_y"]
            m["rect"].x = int(new_x)
            m["rect"].y = int(new_y)
            m["dx"] = new_x - old_x
            m["dy"] = new_y - old_y

        if move_x < -0.15:
            state["facing"] = -1
        elif move_x > 0.15:
            state["facing"] = 1

        if state["coyote_timer"] > 0:
            state["coyote_timer"] -= 1
        if state["jump_buffer"] > 0:
            state["jump_buffer"] -= 1
        if state["dash_cd"] > 0:
            state["dash_cd"] -= 1
        if state["dash_timer"] > 0:
            state["dash_timer"] -= 1

        if state["dash_timer"] <= 0:
            state["pvx"] = move_x * 5.3

        if abs(state["pvx"]) > 0.3 and state["on_ground"]:
            state["walk_phase"] += abs(state["pvx"]) * 0.065

        if state["jump_buffer"] > 0 and (state["on_ground"] or state["coyote_timer"] > 0):
            state["pvy"] = JUMP_VEL
            state["on_ground"] = False
            state["coyote_timer"] = 0
            state["jump_buffer"] = 0

        in_breeze = False
        p_check = pygame.Rect(
            int(state["px"] - state["pw"] * 0.5),
            int(state["py"] - state["ph"] * 0.5),
            int(state["pw"]),
            int(state["ph"]),
        )
        for bz in lvl["breezes"]:
            if p_check.colliderect(bz):
                in_breeze = True
                state["pvy"] = max(-11.5, state["pvy"] - 0.95)
                state["on_ground"] = False
                break

        if not in_breeze:
            state["pvy"] = min(15.0, state["pvy"] + GRAVITY)

        all_plats = lvl["static_plats"] + [m["rect"] for m in lvl["movers"]]

        state["px"] = max(24.0, min(world_w - 24.0, state["px"] + state["pvx"]))
        p_rect = pygame.Rect(
            int(state["px"] - state["pw"] * 0.5),
            int(state["py"] - state["ph"] * 0.5),
            int(state["pw"]),
            int(state["ph"]),
        )
        for plat in all_plats:
            if p_rect.colliderect(plat):
                if state["pvx"] > 0:
                    state["px"] = plat.left - state["pw"] * 0.5
                elif state["pvx"] < 0:
                    state["px"] = plat.right + state["pw"] * 0.5
                p_rect.centerx = int(state["px"])

        was_on_ground = state["on_ground"]
        state["on_ground"] = False
        prev_bottom = state["py"] + state["ph"] * 0.5
        state["py"] += state["pvy"]
        p_rect.centery = int(state["py"])

        for plat in all_plats:
            if p_rect.colliderect(plat):
                if state["pvy"] >= 0 and prev_bottom <= plat.top + 15:
                    state["py"] = plat.top - state["ph"] * 0.5
                    state["pvy"] = 0.0
                    state["on_ground"] = True
                elif state["pvy"] < 0:
                    state["py"] = plat.bottom + state["ph"] * 0.5
                    state["pvy"] = 0.0
                p_rect.centery = int(state["py"])

        if state["on_ground"]:
            for m in lvl["movers"]:
                if abs((state["py"] + state["ph"] * 0.5) - m["rect"].top) <= 6 and m["rect"].left - 8 <= state["px"] <= m["rect"].right + 8:
                    state["px"] += m["dx"]
                    state["py"] += m["dy"]
                    break

        if was_on_ground and not state["on_ground"] and state["pvy"] >= 0:
            state["coyote_timer"] = 6

        p_rect = pygame.Rect(
            int(state["px"] - state["pw"] * 0.5),
            int(state["py"] - state["ph"] * 0.5),
            int(state["pw"]),
            int(state["ph"]),
        )
        for sp in lvl["springs"]:
            if p_rect.colliderect(sp) and state["pvy"] >= -2.0:
                state["pvy"] = SPRING_VEL
                state["on_ground"] = False

        for hk in lvl["spikes"]:
            if p_rect.colliderect(hk):
                state["lives"] -= 1
                state["px"] = max(90.0, state["px"] - 70.0)
                state["py"] = GROUND_Y - 42.0
                state["pvx"] = 0.0
                state["pvy"] = -5.0
                if state["lives"] <= 0:
                    state["lives"] = 0
                    state["game_over"] = True
                break

        if state["py"] > HEIGHT + 60:
            state["lives"] -= 1
            if state["lives"] <= 0:
                state["lives"] = 0
                state["game_over"] = True
            else:
                state["px"] = max(110.0, state["cam_x"] + 120.0)
                state["py"] = 220.0
                state["pvx"] = 0.0
                state["pvy"] = 0.0

        for coin in lvl["coins"]:
            if not coin["collected"]:
                if math.hypot(coin["x"] - state["px"], coin["y"] - state["py"]) <= coin["r"] + 22.0:
                    coin["collected"] = True
                    state["score"] += 15

        for an in lvl["animals"]:
            if not an["alive"]:
                continue
            update_animal(an)

            dx = state["px"] - an["x"]
            dy = state["py"] - an["y"]
            if abs(dx) <= an["r"] + state["pw"] * 0.45 and abs(dy) <= an["r"] + state["ph"] * 0.45:
                if state["pvy"] > 0 and dy < 0:
                    an["alive"] = False
                    state["pvy"] = JUMP_VEL * 0.75
                    state["score"] += 30
                else:
                    state["lives"] -= 1
                    state["px"] = max(80.0, state["px"] - 65.0)
                    state["pvx"] = -4.0
                    state["pvy"] = -5.0
                    if state["lives"] <= 0:
                        state["lives"] = 0
                        state["game_over"] = True

        if math.hypot(lvl["goal_x"] - state["px"], lvl["goal_y"] - state["py"]) <= 46.0:
            state["score"] += 100
            if lvl["level_num"] < MAX_LEVELS:
                state = reset_game(lvl["level_num"] + 1, keep_score=True, score=state["score"], lives=state["lives"])
            else:
                state["all_clear"] = True

        target_cam = max(0.0, min(world_w - WIDTH, state["px"] - WIDTH * 0.36))
        state["cam_x"] += (target_cam - state["cam_x"]) * 0.14

    # --- Render ---
    lvl = state["level"]
    draw_parallax(state["cam_x"], lvl["level_num"])

    for bz in lvl["breezes"]:
        draw_breeze(bz.move(-int(state["cam_x"]), 0))

    for plat in lvl["static_plats"]:
        draw_plat_box(plat.move(-int(state["cam_x"]), 0), is_mover=False)

    for m in lvl["movers"]:
        draw_plat_box(m["rect"].move(-int(state["cam_x"]), 0), is_mover=True)

    for sp in lvl["springs"]:
        scr = sp.move(-int(state["cam_x"]), 0)
        if -40 <= scr.right and scr.left <= WIDTH + 40:
            pygame.draw.rect(screen, SPRING_COL, scr, border_radius=4)
            pygame.draw.rect(screen, LINE_COL, scr, width=2, border_radius=4)

    for hk in lvl["spikes"]:
        draw_spikes(hk.move(-int(state["cam_x"]), 0))

    for coin in lvl["coins"]:
        if not coin["collected"]:
            cx = int(coin["x"] - state["cam_x"])
            cy = int(coin["y"])
            if -30 <= cx <= WIDTH + 30:
                pygame.draw.circle(screen, SPRING_COL, (cx, cy), int(coin["r"]))
                pygame.draw.circle(screen, LINE_COL, (cx, cy), int(coin["r"]), width=2)
                pygame.draw.circle(screen, (254, 249, 195), (cx - 3, cy - 3), 3)

    gx = int(lvl["goal_x"] - state["cam_x"])
    gy = int(lvl["goal_y"])
    if -50 <= gx <= WIDTH + 50:
        pygame.draw.line(screen, LINE_COL, (gx, int(GROUND_Y)), (gx, gy), 4)
        pygame.draw.polygon(screen, GOAL_COL, [(gx, gy), (gx + 34, gy + 12), (gx, gy + 24)])

    for an in lvl["animals"]:
        if an["alive"]:
            draw_animal(an, state["cam_x"])

    if not state["game_over"]:
        draw_human(state)

    hud = hud_font.render(
        f"Level {lvl['level_num']}/{MAX_LEVELS} ({lvl['archetype']})   |   Score: {state['score']}   |   Hearts: {state['lives']}/3   |   N/B/G: Jump Level   |   R: Reset",
        True,
        TEXT_COL,
    )
    screen.blit(hud, (16, 15))

    ring_col = (56, 189, 248) if state["joy_dragging"] else TEXT_COL
    knob_col = (250, 204, 21) if state["joy_dragging"] else (148, 163, 184)
    pygame.draw.circle(screen, (30, 41, 59), JOY_CENTER, JOY_RADIUS)
    pygame.draw.circle(screen, ring_col, JOY_CENTER, JOY_RADIUS, width=3 if state["joy_dragging"] else 2)
    kx = int(JOY_CENTER[0] + state["joy_vx"] * KNOB_MAX)
    ky = int(JOY_CENTER[1] + state["joy_vy"] * KNOB_MAX)
    pygame.draw.circle(screen, knob_col, (kx, ky), 15)
    pygame.draw.circle(screen, TEXT_COL, (kx, ky), 15, width=2)

    ctrl_note = small_font.render("Drag Joystick or A/D / Arrows: Run   |   Space/W: Jump   |   Shift/E: Dash", True, TEXT_COL)
    screen.blit(ctrl_note, (184, HEIGHT - 64))

    pygame.draw.rect(screen, (37, 99, 235), DASH_BTN, border_radius=8)
    pygame.draw.rect(screen, TEXT_COL, DASH_BTN, width=2, border_radius=8)
    d_txt = btn_font.render("DASH", True, TEXT_COL)
    screen.blit(d_txt, d_txt.get_rect(center=DASH_BTN.center))

    pygame.draw.rect(screen, (22, 163, 74), JUMP_BTN, border_radius=8)
    pygame.draw.rect(screen, TEXT_COL, JUMP_BTN, width=2, border_radius=8)
    j_txt = btn_font.render("JUMP", True, TEXT_COL)
    screen.blit(j_txt, j_txt.get_rect(center=JUMP_BTN.center))

    if state["all_clear"]:
        surf = big_font.render("ALL 100 LEVELS CLEARED! PRESS R", True, GOAL_COL)
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    elif state["game_over"]:
        surf = big_font.render("GAME OVER - PRESS R", True, QUAD_MAIN)
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    elif state["paused"]:
        surf = big_font.render("PAUSED", True, TEXT_COL)
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    pygame.display.flip()