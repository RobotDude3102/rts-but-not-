import heapq
import math
import time
import tkinter as tk
from collections import deque


WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640
TURN_SPEED = 2.8
FRAME_INTERVAL_MS = 16
PROJECTILE_SPEED = 520
PROJECTILE_COOLDOWN = 0.22
PROJECTILE_RADIUS = 3
BOT_ATTACK_RANGE = 240
BOT_TURN_SPEED = 2.8
BOT_ACCELERATION = 360
BOT_FIRE_COOLDOWN_MULTIPLIER = 3.0
BOT_RELOAD_MOVEMENT_MULTIPLIER = 0.5
BOT_SIGHT_RANGE = 1000
BOT_VISION_HALF_ANGLE = math.radians(50)
BOT_DETECTION_MIN_DELAY = 0.15
BOT_DETECTION_MAX_DELAY = 2.0
BOT_SEARCH_DURATION = 4.0
BOT_GUARD_SCAN_SPEED = 0.45
BOT_SEARCH_SCAN_SPEED = 1.2
BOT_STATE_SEARCHING = "searching"
BOT_STATE_PURSUIT = "pursuit"
BOT_STATE_GUARDING = "guarding"
NAV_CELL_SIZE = 32
BOT_RADIUS = 12
PLAYER_RADIUS = 12
UNIT_MAX_HEALTH = 100
SHADOW_UPDATE_DISTANCE = 6
CLASS_MOVE_SPEED = {
    "infantry": 152,
    "scout": 192,
    "heavy": 100,
    "medic": 136,
}
CLASS_DAMAGE = {
    "infantry": 25,
    "scout": 15,
    "heavy": 40,
    "medic": 12,
}
SHADOW_LENGTH_MULTIPLIER = 3
MAP_AREA_MULTIPLIER = 20
ISLAND_RADIUS_FRACTION = 0.46
MAP_LINEAR_SCALE = math.sqrt(
    MAP_AREA_MULTIPLIER / (math.pi * ISLAND_RADIUS_FRACTION**2)
)
BOT_FIRE_COOLDOWNS = {
    "infantry": 0.65 * BOT_FIRE_COOLDOWN_MULTIPLIER,
    "scout": 0.35 * BOT_FIRE_COOLDOWN_MULTIPLIER,
    "heavy": 1.0 * BOT_FIRE_COOLDOWN_MULTIPLIER,
    "medic": 0.8 * BOT_FIRE_COOLDOWN_MULTIPLIER,
}
BOT_SPAWN_POSITIONS = (
    (0.72, 0.28),
    (0.28, 0.28),
    (0.72, 0.72),
    (0.28, 0.72),
    (0.50, 0.15),
    (0.85, 0.50),
    (0.50, 0.85),
    (0.15, 0.50),
    (0.63, 0.18),
    (0.37, 0.82),
)

TEAM_PALETTES = {
    "Team 1": {
        "shadow": "#3c5030",
        "ring": "#d8d69c",
        "track": "#292a24",
        "track_outline": "#171915",
        "side": "#52613b",
        "outline": "#303b2b",
        "body": "#87905a",
        "detail": "#a3a16a",
        "detail_outline": "#59613f",
        "gun": "#292a24",
        "helmet": "#c0b994",
        "mark": "#c7c875",
    },
    "Team 2": {
        "shadow": "#263d58",
        "ring": "#b7d4ee",
        "track": "#1c2b3d",
        "track_outline": "#111c29",
        "side": "#3a5b7c",
        "outline": "#263f59",
        "body": "#648ab0",
        "detail": "#91b5d4",
        "detail_outline": "#426783",
        "gun": "#243b54",
        "helmet": "#c6d9e7",
        "mark": "#e5c76a",
    },
    "Team 3": {
        "shadow": "#52302b",
        "ring": "#edc0a9",
        "track": "#321d1b",
        "track_outline": "#211211",
        "side": "#79463e",
        "outline": "#4d302c",
        "body": "#b36858",
        "detail": "#d9967e",
        "detail_outline": "#805044",
        "gun": "#402622",
        "helmet": "#ddc5a5",
        "mark": "#e6ce70",
    },
    "Team 4": {
        "shadow": "#40334f",
        "ring": "#d3bee7",
        "track": "#282132",
        "track_outline": "#191521",
        "side": "#5f4b77",
        "outline": "#40334f",
        "body": "#8972a7",
        "detail": "#b09ac7",
        "detail_outline": "#63527a",
        "gun": "#30273d",
        "helmet": "#d6c9dd",
        "mark": "#e3c878",
    },
}

CLASS_SHAPES = {
    "infantry": {
        "shadow": (18, 13),
        "tracks": [
            [(-12, -5), (-8, -6), (-6, -2), (-11, -1)],
            [(-12, 5), (-8, 6), (-6, 2), (-11, 1)],
        ],
        "side": [(-12, -6), (-5, -7), (-3, 7), (-12, 6)],
        "body": [
            (-8, -5), (-3, -8), (6, -7), (11, -3),
            (11, 3), (6, 7), (-3, 8), (-8, 5),
        ],
        "details": [
            [(-1, -7), (4, -6), (7, -3), (2, -2)],
            [(-1, 7), (4, 6), (7, 3), (2, 2)],
        ],
        "gun_end": 19,
        "barrel_end": 23,
        "gun_width": 4,
        "helmet_radius": 5,
    },
    "scout": {
        "shadow": (18, 11),
        "tracks": [
            [(-14, -5), (-9, -7), (-5, -4), (-10, -1)],
            [(-14, 5), (-9, 7), (-5, 4), (-10, 1)],
        ],
        "side": [(-11, -5), (-5, -7), (-2, 7), (-10, 5)],
        "body": [
            (-7, -4), (-2, -8), (6, -7), (11, -4),
            (9, 3), (4, 7), (-4, 6), (-7, 2),
        ],
        "details": [
            [(0, -7), (5, -6), (7, -3), (2, -2)],
            [(0, 7), (5, 6), (7, 3), (2, 2)],
        ],
        "gun_end": 18,
        "barrel_end": 22,
        "gun_width": 3,
        "helmet_radius": 4,
    },
    "heavy": {
        "shadow": (19, 15),
        "tracks": [
            [(-16, -6), (-10, -9), (-5, -5), (-10, -1)],
            [(-16, 6), (-10, 9), (-5, 5), (-10, 1)],
        ],
        "side": [(-13, -7), (-5, -9), (-2, 9), (-13, 7)],
        "body": [
            (-8, -5), (-3, -10), (7, -9), (12, -4),
            (12, 4), (7, 9), (-3, 10), (-8, 5),
        ],
        "details": [
            [(-3, -8), (4, -8), (7, -4), (1, -2)],
            [(-3, 8), (4, 8), (7, 4), (1, 2)],
        ],
        "gun_end": 20,
        "barrel_end": 24,
        "gun_width": 5,
        "helmet_radius": 6,
    },
    "medic": {
        "shadow": (18, 13),
        "tracks": [
            [(-12, -5), (-8, -6), (-6, -2), (-11, -1)],
            [(-12, 5), (-8, 6), (-6, 2), (-11, 1)],
        ],
        "side": [(-12, -6), (-5, -7), (-3, 7), (-12, 6)],
        "body": [
            (-8, -4), (-4, -8), (6, -8), (11, -4),
            (11, 4), (6, 8), (-4, 8), (-8, 4),
        ],
        "details": [
            [(-1, -7), (4, -6), (7, -3), (2, -2)],
            [(-1, 7), (4, 6), (7, 3), (2, 2)],
        ],
        "gun_end": 19,
        "barrel_end": 23,
        "gun_width": 4,
        "helmet_radius": 5,
    },
}


class Bot:
    def __init__(self, team, x, y, ai, class_name="infantry"):
        self.team = team
        self.x = x
        self.y = y
        self.angle = 0
        self.guard_x = x
        self.guard_y = y
        self.state = BOT_STATE_GUARDING
        self.last_known_target = None
        self.search_until = 0.0
        self.detection_target = None
        self.detection_started = 0.0
        self.detection_delay = 0.0
        self.class_name = class_name
        self.ai = ai
        self.health = UNIT_MAX_HEALTH
        self.vx = 0.0
        self.vy = 0.0
        self.last_shot = -BOT_FIRE_COOLDOWNS[class_name]
        self.path = []
        self.path_target = None
        self.next_path_update = 0


class BotAI:
    def update(self, bot, battlefield, elapsed, now):
        raise NotImplementedError


class RiflemanAI(BotAI):
    @staticmethod
    def movement_speed(bot, battlefield, now):
        speed = battlefield.unit_move_speed(
            bot.class_name, bot.x, bot.y
        )
        if now < bot.last_shot + BOT_FIRE_COOLDOWNS[bot.class_name]:
            return speed * BOT_RELOAD_MOVEMENT_MULTIPLIER
        return speed

    @staticmethod
    def turn_toward(bot, target_angle, elapsed):
        difference = (target_angle - bot.angle + math.pi) % math.tau - math.pi
        max_turn = BOT_TURN_SPEED * elapsed
        bot.angle += max(-max_turn, min(max_turn, difference))

    @staticmethod
    def ease_velocity(bot, target_vx, target_vy, elapsed, max_speed):
        delta_x = target_vx - bot.vx
        delta_y = target_vy - bot.vy
        delta_speed = math.hypot(delta_x, delta_y)
        max_change = BOT_ACCELERATION * elapsed
        if delta_speed > max_change:
            scale = max_change / delta_speed
            delta_x *= scale
            delta_y *= scale
        bot.vx += delta_x
        bot.vy += delta_y

        speed = math.hypot(bot.vx, bot.vy)
        if speed > max_speed:
            bot.vx *= max_speed / speed
            bot.vy *= max_speed / speed

    @staticmethod
    def move_with_velocity(bot, battlefield, elapsed):
        next_x = bot.x + bot.vx * elapsed
        next_y = bot.y + bot.vy * elapsed
        if battlefield.segment_is_clear(
            bot.x, bot.y, next_x, next_y, BOT_RADIUS
        ):
            bot.x = next_x
            bot.y = next_y
            return True
        else:
            bot.vx = 0
            bot.vy = 0
            return False

    def move_toward(self, bot, battlefield, target_x, target_y, elapsed, now):
        move_speed = self.movement_speed(bot, battlefield, now)
        dx = target_x - bot.x
        dy = target_y - bot.y
        distance = math.hypot(dx, dy)
        if distance <= 18:
            bot.path.clear()
            bot.path_target = None
            self.ease_velocity(bot, 0, 0, elapsed, move_speed)
            self.move_with_velocity(bot, battlefield, elapsed)
            return

        target_cell = battlefield.navigation_cell(target_x, target_y)
        if target_cell != bot.path_target or now >= bot.next_path_update:
            bot.path = battlefield.find_path((bot.x, bot.y), (target_x, target_y))
            bot.path_target = target_cell
            bot.next_path_update = now + 0.5

        if not bot.path:
            self.ease_velocity(bot, 0, 0, elapsed, move_speed)
            self.move_with_velocity(bot, battlefield, elapsed)
            return

        while len(bot.path) > 1 and battlefield.segment_is_clear(
            bot.x, bot.y, *bot.path[1], BOT_RADIUS
        ):
            bot.path.pop(0)

        waypoint_x, waypoint_y = bot.path[0]
        dx = waypoint_x - bot.x
        dy = waypoint_y - bot.y
        waypoint_distance = math.hypot(dx, dy)
        if waypoint_distance <= 4:
            bot.path.pop(0)
            if not bot.path:
                self.ease_velocity(bot, 0, 0, elapsed, move_speed)
                self.move_with_velocity(bot, battlefield, elapsed)
                return
            waypoint_x, waypoint_y = bot.path[0]
            dx = waypoint_x - bot.x
            dy = waypoint_y - bot.y
            waypoint_distance = math.hypot(dx, dy)

        desired_angle = math.atan2(dy, dx)
        self.turn_toward(bot, desired_angle, elapsed)
        slow_radius = NAV_CELL_SIZE * 1.5
        desired_speed = move_speed * min(1.0, waypoint_distance / slow_radius)
        desired_vx = math.cos(desired_angle) * desired_speed
        desired_vy = math.sin(desired_angle) * desired_speed
        self.ease_velocity(bot, desired_vx, desired_vy, elapsed, move_speed)
        if not self.move_with_velocity(bot, battlefield, elapsed):
            bot.path.clear()
            bot.next_path_update = 0

    def scan(self, bot, speed, elapsed):
        bot.angle = (bot.angle + speed * elapsed) % math.tau

    def update(self, bot, battlefield, elapsed, now):
        visible_target = battlefield.find_visible_enemy(bot, now)
        if visible_target is not None:
            bot.state = BOT_STATE_PURSUIT
            bot.last_known_target = visible_target
        elif bot.state == BOT_STATE_PURSUIT:
            bot.state = BOT_STATE_SEARCHING
            bot.search_until = now + BOT_SEARCH_DURATION

        if bot.state == BOT_STATE_PURSUIT and visible_target is not None:
            target_x, target_y = visible_target
            dx = target_x - bot.x
            dy = target_y - bot.y
            distance = math.hypot(dx, dy)
            if distance <= BOT_ATTACK_RANGE:
                bot.path.clear()
                bot.path_target = None
                move_speed = self.movement_speed(bot, battlefield, now)
                self.ease_velocity(bot, 0, 0, elapsed, move_speed)
                self.move_with_velocity(bot, battlefield, elapsed)
                target_angle = math.atan2(dy, dx)
                self.turn_toward(bot, target_angle, elapsed)
                aim_error = abs(
                    (target_angle - bot.angle + math.pi) % math.tau - math.pi
                )
                if (
                    aim_error < 0.15
                    and now
                    >= bot.last_shot + BOT_FIRE_COOLDOWNS[bot.class_name]
                ):
                    battlefield.spawn_projectile(
                        bot.x, bot.y, bot.angle, bot.class_name, bot.team
                    )
                    bot.last_shot = now
                return
            self.move_toward(
                bot, battlefield, target_x, target_y, elapsed, now
            )
            return

        if bot.state == BOT_STATE_SEARCHING:
            if now >= bot.search_until:
                bot.state = BOT_STATE_GUARDING
                bot.last_known_target = None
            elif bot.last_known_target is not None:
                target_x, target_y = bot.last_known_target
                if math.hypot(target_x - bot.x, target_y - bot.y) > 24:
                    self.move_toward(
                        bot, battlefield, target_x, target_y, elapsed, now
                    )
                else:
                    move_speed = self.movement_speed(bot, battlefield, now)
                    self.ease_velocity(bot, 0, 0, elapsed, move_speed)
                    self.move_with_velocity(bot, battlefield, elapsed)
                    self.scan(bot, BOT_SEARCH_SCAN_SPEED, elapsed)
                return

        guard_distance = math.hypot(bot.guard_x - bot.x, bot.guard_y - bot.y)
        if guard_distance > 24:
            self.move_toward(
                bot, battlefield, bot.guard_x, bot.guard_y, elapsed, now
            )
        else:
            move_speed = self.movement_speed(bot, battlefield, now)
            self.ease_velocity(bot, 0, 0, elapsed, move_speed)
            self.move_with_velocity(bot, battlefield, elapsed)
            self.scan(bot, BOT_GUARD_SCAN_SPEED, elapsed)


class Battlefield:
    def __init__(self, root, enemy_count=1):
        if not 1 <= enemy_count <= len(BOT_SPAWN_POSITIONS):
            raise ValueError(
                f"enemy_count must be between 1 and {len(BOT_SPAWN_POSITIONS)}"
            )
        self.root = root
        self.root.title("rts")
        self.fullscreen = True
        self.view_width = root.winfo_screenwidth()
        self.view_height = root.winfo_screenheight()
        self.base_width = self.view_width
        self.base_height = self.view_height
        self.width = self.base_width * MAP_LINEAR_SCALE
        self.height = self.base_height * MAP_LINEAR_SCALE
        self.camera_x = 0
        self.camera_y = 0
        self.root.resizable(True, True)

        self.canvas = tk.Canvas(
            root,
            width=self.view_width,
            height=self.view_height,
            background="#4c8294",
            highlightthickness=0,
            scrollregion=(0, 0, self.width, self.height),
        )
        self.canvas.pack()

        self.x = self.width / 2
        self.y = self.height / 2
        self.angle = -math.pi / 2
        self.player_health = UNIT_MAX_HEALTH
        self.keys_down = set()
        self.last_frame = time.perf_counter()
        self.fps_last_update = self.last_frame
        self.fps_frame_count = 0
        self.fps_value = 0.0
        self.projectiles = []
        self.last_shot = -PROJECTILE_COOLDOWN
        self.unit_items = {}
        self.unit_item_coords = {}
        self.unit_item_options = {}
        self.visible_unit_items = {}
        self.terrain_zones = self.create_terrain_zones()
        self.obstacles = self.create_obstacles()
        self.shadow_items = []
        self.shadow_origin = None
        self.bots = [
            Bot("Team 2", self.width * x, self.height * y, RiflemanAI())
            for x, y in BOT_SPAWN_POSITIONS[:enemy_count]
        ]
        for bot in self.bots:
            bot.angle = math.atan2(self.y - bot.y, self.x - bot.x)

        self.team_var = tk.StringVar(value="Team 1")
        self.class_var = tk.StringVar(value="Infantry")
        self.create_selection_menus()
        self.death_item = self.canvas.create_text(
            self.x,
            self.y,
            text="UNIT DESTROYED",
            fill="#f3d9bd",
            font=("TkDefaultFont", 26, "bold"),
            state=tk.HIDDEN,
            tags="hud",
        )

        self.draw_terrain()
        self.draw_obstacles()
        self.draw_bots()
        self.draw_player()
        self.update_shadows()
        self.update_camera()

        root.bind("<KeyPress>", self.on_key_press)
        root.bind("<KeyRelease>", self.on_key_release)
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        root.attributes("-fullscreen", True)
        root.focus_set()
        self.update()

    def create_selection_menus(self):
        controls = tk.Frame(self.root, background="#34452a", padx=8, pady=4)
        controls.place(relx=1.0, x=-16, y=12, anchor="ne")

        for column, (label, variable, choices) in enumerate(
            (
                ("Team", self.team_var, tuple(TEAM_PALETTES)),
                ("Class", self.class_var, ("Infantry", "Scout", "Heavy", "Medic")),
            )
        ):
            tk.Label(
                controls,
                text=label,
                background="#34452a",
                foreground="#edf2df",
                font=("TkDefaultFont", 10, "bold"),
            ).grid(row=0, column=column * 2, padx=(4, 2))
            menu = tk.OptionMenu(
                controls, variable, *choices, command=self.on_selection_change
            )
            menu.config(
                background="#526d3c",
                foreground="#edf2df",
                activebackground="#607b47",
                activeforeground="#ffffff",
                highlightthickness=0,
            )
            menu["menu"].config(
                background="#526d3c",
                foreground="#edf2df",
                activebackground="#607b47",
                activeforeground="#ffffff",
            )
            menu.grid(row=0, column=column * 2 + 1, padx=(0, 8))

    def on_selection_change(self, _value):
        self.draw_player()
        self.raise_render_layers()

    def set_fullscreen(self, enabled):
        self.fullscreen = enabled
        self.root.attributes("-fullscreen", enabled)

        if enabled:
            width = self.root.winfo_screenwidth()
            height = self.root.winfo_screenheight()
        else:
            width = WINDOW_WIDTH
            height = WINDOW_HEIGHT
            x = (self.root.winfo_screenwidth() - width) // 2
            y = (self.root.winfo_screenheight() - height) // 2
            self.root.geometry(f"{width}x{height}+{x}+{y}")

        self.view_width = width
        self.view_height = height
        self.canvas.config(
            width=width,
            height=height,
            scrollregion=(0, 0, self.width, self.height),
        )
        self.draw_bots()
        self.draw_player()
        self.update_shadows(force=True)
        self.update_camera()

    def draw_terrain(self):
        if hasattr(self, "fps_item"):
            self.canvas.delete(self.fps_item)
        if hasattr(self, "help_item"):
            self.canvas.delete(self.help_item)

        shoreline = self.island_outline(inset=0)
        land = self.island_outline(inset=14)
        self.canvas.create_polygon(
            *shoreline,
            fill="#c6b37a",
            outline="",
            smooth=True,
            splinesteps=12,
            tags="terrain",
        )
        self.canvas.create_polygon(
            *land,
            fill="#526d3c",
            outline="#426038",
            width=2,
            smooth=True,
            splinesteps=12,
            tags="terrain",
        )

        for zone in self.terrain_zones:
            patch_width = zone["width"]
            patch_height = zone["height"]
            center_x = zone["x"]
            center_y = zone["y"]
            self.canvas.create_oval(
                center_x - patch_width / 2,
                center_y - patch_height / 2,
                center_x + patch_width / 2,
                center_y + patch_height / 2,
                fill=zone["color"],
                outline="",
                tags="terrain",
            )

        self.help_item = self.canvas.create_text(
            16,
            16,
            anchor="nw",
            text="W/S: move    A/D: turn    Space/Left click: fire    Camera follows",
            fill="#edf2df",
            font=("TkDefaultFont", 12, "bold"),
            tags="hud",
        )
        self.fps_item = self.canvas.create_text(
            16,
            40,
            anchor="nw",
            text="FPS: --",
            fill="#edf2df",
            font=("TkDefaultFont", 11, "bold"),
            tags="hud",
        )

    @staticmethod
    def island_radius_scale(angle):
        return (
            1
            + 0.045 * math.sin(3 * angle + 0.4)
            + 0.025 * math.cos(5 * angle - 0.6)
            + 0.015 * math.sin(8 * angle + 1.0)
        )

    def island_outline(self, inset=0):
        center_x = self.width / 2
        center_y = self.height / 2
        radius_x = self.width * ISLAND_RADIUS_FRACTION - inset
        radius_y = self.height * ISLAND_RADIUS_FRACTION - inset
        points = []
        for index in range(96):
            angle = math.tau * index / 96
            radius = self.island_radius_scale(angle)
            points.extend(
                (
                    center_x + math.cos(angle) * radius_x * radius,
                    center_y + math.sin(angle) * radius_y * radius,
                )
            )
        return points

    def update_camera(self):
        left = max(
            0,
            min(self.width - self.view_width, self.x - self.view_width / 2),
        )
        top = max(
            0,
            min(self.height - self.view_height, self.y - self.view_height / 2),
        )
        self.canvas.xview_moveto(left / self.width)
        self.canvas.yview_moveto(top / self.height)
        self.camera_x = self.canvas.canvasx(0)
        self.camera_y = self.canvas.canvasy(0)
        self.canvas.coords(
            self.help_item, self.camera_x + 16, self.camera_y + 16
        )
        self.canvas.coords(
            self.fps_item, self.camera_x + 16, self.camera_y + 40
        )
        self.canvas.coords(
            self.death_item,
            self.camera_x + self.view_width / 2,
            self.camera_y + self.view_height / 2,
        )

    def create_terrain_zones(self):
        return [
            {
                "kind": "grass",
                "x": self.width * 0.18,
                "y": self.height * 0.22,
                "width": self.base_width * 0.10,
                "height": self.base_height * 0.07,
                "speed": 1.0,
                "color": "#586f3e",
            },
            {
                "kind": "rough",
                "x": self.width * 0.82,
                "y": self.height * 0.20,
                "width": self.base_width * 0.12,
                "height": self.base_height * 0.08,
                "speed": 0.78,
                "color": "#5b7140",
            },
            {
                "kind": "mud",
                "x": self.width * 0.48,
                "y": self.height * 0.52,
                "width": self.base_width * 0.18,
                "height": self.base_height * 0.12,
                "speed": 0.55,
                "color": "#665b3c",
            },
            {
                "kind": "grass",
                "x": self.width * 0.24,
                "y": self.height * 0.82,
                "width": self.base_width * 0.14,
                "height": self.base_height * 0.08,
                "speed": 1.0,
                "color": "#4e6738",
            },
            {
                "kind": "rough",
                "x": self.width * 0.82,
                "y": self.height * 0.82,
                "width": self.base_width * 0.11,
                "height": self.base_height * 0.07,
                "speed": 0.78,
                "color": "#596f3d",
            },
            {
                "kind": "grass",
                "x": self.width * 0.51,
                "y": self.height * 0.13,
                "width": self.base_width * 0.08,
                "height": self.base_height * 0.05,
                "speed": 1.0,
                "color": "#5b7140",
            },
        ]

    def create_obstacles(self):
        center_x = self.width / 2
        center_y = self.height / 2
        return [
            {
                "kind": "blockade",
                "x": center_x + self.base_width * (0.59 - 0.5),
                "y": center_y + self.base_height * (0.35 - 0.5),
                "width": self.base_width * 0.20,
                "height": 24,
            },
            {
                "kind": "blockade",
                "x": center_x + self.base_width * (0.23 - 0.5),
                "y": center_y + self.base_height * (0.72 - 0.5),
                "width": 24,
                "height": self.base_height * 0.20,
            },
            {
                "kind": "sandbag",
                "x": center_x + self.base_width * (0.34 - 0.5),
                "y": center_y + self.base_height * (0.57 - 0.5),
                "width": self.base_width * 0.18,
                "height": 18,
            },
            {
                "kind": "sandbag",
                "x": center_x + self.base_width * (0.79 - 0.5),
                "y": center_y + self.base_height * (0.66 - 0.5),
                "width": 18,
                "height": self.base_height * 0.18,
            },
        ]

    def draw_obstacles(self):
        for obstacle in self.obstacles:
            center_x = obstacle["x"]
            center_y = obstacle["y"]
            width = obstacle["width"]
            height = obstacle["height"]
            left = center_x - width / 2
            top = center_y - height / 2
            right = center_x + width / 2
            bottom = center_y + height / 2
            if obstacle["kind"] == "blockade":
                self.canvas.create_rectangle(
                    left,
                    top,
                    right,
                    bottom,
                    fill="#765331",
                    outline="#38291c",
                    width=2,
                    tags="obstacles",
                )
                self.canvas.create_line(
                    left + 4,
                    top + height * 0.3,
                    right - 4,
                    top + height * 0.3,
                    fill="#a27a4d",
                    width=2,
                    tags="obstacles",
                )
                self.canvas.create_line(
                    left + 4,
                    top + height * 0.7,
                    right - 4,
                    top + height * 0.7,
                    fill="#543b25",
                    width=2,
                    tags="obstacles",
                )
                continue

            bag_count = max(2, int(max(width, height) // 18))
            for index in range(bag_count):
                offset = (index + 0.5) / bag_count - 0.5
                if width >= height:
                    bag_x = center_x + offset * width
                    bag_y = center_y
                    bag_width = min(20, width / bag_count + 2)
                    bag_height = height
                else:
                    bag_x = center_x
                    bag_y = center_y + offset * height
                    bag_width = width
                    bag_height = min(20, height / bag_count + 2)
                self.canvas.create_oval(
                    bag_x - bag_width / 2,
                    bag_y - bag_height / 2,
                    bag_x + bag_width / 2,
                    bag_y + bag_height / 2,
                    fill="#b9a477",
                    outline="#756443",
                    width=1,
                    tags="obstacles",
                )

    def obstacle_shadow_polygon(self, obstacle):
        half_width = obstacle["width"] / 2
        half_height = obstacle["height"] / 2
        corners = (
            (obstacle["x"] - half_width, obstacle["y"] - half_height),
            (obstacle["x"] + half_width, obstacle["y"] - half_height),
            (obstacle["x"] + half_width, obstacle["y"] + half_height),
            (obstacle["x"] - half_width, obstacle["y"] + half_height),
        )
        corner_angles = sorted(
            (
                math.atan2(y - self.y, x - self.x),
                (x, y),
            )
            for x, y in corners
        )
        gaps = []
        for index, (angle, _) in enumerate(corner_angles):
            next_index = (index + 1) % len(corner_angles)
            next_angle = corner_angles[next_index][0]
            if next_index == 0:
                next_angle += math.tau
            gaps.append((next_angle - angle, index, next_index))

        _, gap_start, gap_end = max(gaps)
        near_start = corner_angles[gap_start][1]
        near_end = corner_angles[gap_end][1]
        shadow_length = math.hypot(self.width, self.height) * SHADOW_LENGTH_MULTIPLIER

        def project(corner):
            dx = corner[0] - self.x
            dy = corner[1] - self.y
            distance = math.hypot(dx, dy)
            if distance == 0:
                return corner
            scale = (distance + shadow_length) / distance
            return self.x + dx * scale, self.y + dy * scale

        far_start = project(near_start)
        far_end = project(near_end)

        polygon = [near_start, near_end, far_end, far_start]
        boundaries = (
            ("left", 0),
            ("right", self.width),
            ("top", 0),
            ("bottom", self.height),
        )
        for boundary, value in boundaries:
            if not polygon:
                break

            def inside(point):
                if boundary == "left":
                    return point[0] >= value
                if boundary == "right":
                    return point[0] <= value
                if boundary == "top":
                    return point[1] >= value
                return point[1] <= value

            def intersection(start, end):
                if boundary in ("left", "right"):
                    fraction = (value - start[0]) / (end[0] - start[0])
                    return (value, start[1] + fraction * (end[1] - start[1]))
                fraction = (value - start[1]) / (end[1] - start[1])
                return (start[0] + fraction * (end[0] - start[0]), value)

            clipped = []
            previous = polygon[-1]
            for point in polygon:
                if inside(point):
                    if not inside(previous):
                        clipped.append(intersection(previous, point))
                    clipped.append(point)
                elif inside(previous):
                    clipped.append(intersection(previous, point))
                previous = point
            polygon = clipped
        return tuple(coord for point in polygon for coord in point)

    def raise_render_layers(self):
        self.canvas.tag_raise("vision_shadow")
        self.canvas.tag_raise("player")
        self.canvas.tag_raise("projectile")
        self.canvas.tag_raise("hud")

    def update_shadows(self, force=False):
        created_items = False
        while len(self.shadow_items) < len(self.obstacles):
            self.shadow_items.append(
                self.canvas.create_polygon(
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                    0,
                    fill="#172019",
                    stipple="gray25",
                    outline="",
                    tags="vision_shadow",
                )
            )
            created_items = True

        if (
            not force
            and self.shadow_origin is not None
            and math.hypot(
                self.x - self.shadow_origin[0],
                self.y - self.shadow_origin[1],
            )
            < SHADOW_UPDATE_DISTANCE
        ):
            return

        for item, obstacle in zip(self.shadow_items, self.obstacles):
            coords = self.obstacle_shadow_polygon(obstacle)
            self.canvas.coords(item, *coords)

        self.shadow_origin = (self.x, self.y)
        if created_items or force:
            self.raise_render_layers()

    def navigation_cell(self, x, y):
        columns = max(1, math.ceil(self.width / NAV_CELL_SIZE))
        rows = max(1, math.ceil(self.height / NAV_CELL_SIZE))
        return (
            max(0, min(columns - 1, int(x // NAV_CELL_SIZE))),
            max(0, min(rows - 1, int(y // NAV_CELL_SIZE))),
        )

    def cell_center(self, cell):
        return (
            cell[0] * NAV_CELL_SIZE + NAV_CELL_SIZE / 2,
            cell[1] * NAV_CELL_SIZE + NAV_CELL_SIZE / 2,
        )

    def is_position_blocked(self, x, y, radius=0):
        if not self.is_on_island(x, y, radius):
            return True
        for obstacle in self.obstacles:
            half_width = obstacle["width"] / 2 + radius
            half_height = obstacle["height"] / 2 + radius
            if (
                abs(x - obstacle["x"]) <= half_width
                and abs(y - obstacle["y"]) <= half_height
            ):
                return True
        return False

    def is_on_island(self, x, y, margin=0):
        normalized_x = (x - self.width / 2) / (
            self.width * ISLAND_RADIUS_FRACTION
        )
        normalized_y = (y - self.height / 2) / (
            self.height * ISLAND_RADIUS_FRACTION
        )
        angle = math.atan2(normalized_y, normalized_x)
        pixels_per_radius = math.hypot(
            math.cos(angle) * self.width * ISLAND_RADIUS_FRACTION,
            math.sin(angle) * self.height * ISLAND_RADIUS_FRACTION,
        )
        max_radius = self.island_radius_scale(angle) - margin / pixels_per_radius
        return math.hypot(normalized_x, normalized_y) <= max_radius

    def terrain_speed_multiplier(self, x, y):
        multiplier = 1.0
        for zone in self.terrain_zones:
            normalized_x = (x - zone["x"]) / (zone["width"] / 2)
            normalized_y = (y - zone["y"]) / (zone["height"] / 2)
            if normalized_x**2 + normalized_y**2 <= 1:
                multiplier = min(multiplier, zone["speed"])
        return multiplier

    def unit_move_speed(self, class_name, x, y):
        return CLASS_MOVE_SPEED[class_name] * self.terrain_speed_multiplier(x, y)

    def is_cell_walkable(self, cell):
        x, y = self.cell_center(cell)
        return not self.is_position_blocked(x, y, BOT_RADIUS)

    def nearest_walkable_cell(self, origin):
        columns = max(1, math.ceil(self.width / NAV_CELL_SIZE))
        rows = max(1, math.ceil(self.height / NAV_CELL_SIZE))
        frontier = deque([origin])
        visited = {origin}
        neighbors = (
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1),
        )
        while frontier:
            cell = frontier.popleft()
            if self.is_cell_walkable(cell):
                return cell
            for dx, dy in neighbors:
                next_cell = (cell[0] + dx, cell[1] + dy)
                if (
                    0 <= next_cell[0] < columns
                    and 0 <= next_cell[1] < rows
                    and next_cell not in visited
                ):
                    visited.add(next_cell)
                    frontier.append(next_cell)
        return None

    def find_path(self, start, goal):
        start_cell = self.nearest_walkable_cell(
            self.navigation_cell(*start)
        )
        goal_cell = self.nearest_walkable_cell(
            self.navigation_cell(*goal)
        )
        if start_cell is None or goal_cell is None or start_cell == goal_cell:
            return []

        neighbors = (
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1),
        )

        def distance(first, second):
            return math.hypot(first[0] - second[0], first[1] - second[1])

        frontier = [(distance(start_cell, goal_cell), 0, start_cell)]
        came_from = {start_cell: None}
        costs = {start_cell: 0}
        while frontier:
            _, cost, current = heapq.heappop(frontier)
            if cost != costs[current]:
                continue
            if current == goal_cell:
                break

            for dx, dy in neighbors:
                next_cell = (current[0] + dx, current[1] + dy)
                if not self.is_cell_walkable(next_cell):
                    continue
                if dx and dy and (
                    not self.is_cell_walkable((current[0] + dx, current[1]))
                    or not self.is_cell_walkable((current[0], current[1] + dy))
                ):
                    continue

                step_cost = math.sqrt(2) if dx and dy else 1
                terrain_cost = 1 / self.terrain_speed_multiplier(
                    *self.cell_center(next_cell)
                )
                next_cost = cost + step_cost * terrain_cost
                if next_cost >= costs.get(next_cell, float("inf")):
                    continue
                costs[next_cell] = next_cost
                came_from[next_cell] = current
                priority = next_cost + distance(next_cell, goal_cell)
                heapq.heappush(frontier, (priority, next_cost, next_cell))

        if goal_cell not in came_from:
            return []
        path = []
        current = goal_cell
        while current != start_cell:
            path.append(self.cell_center(current))
            current = came_from[current]
        path.reverse()
        return path

    def segment_is_clear(self, x1, y1, x2, y2, radius=0):
        distance = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, math.ceil(distance / 8))
        for step in range(1, steps + 1):
            fraction = step / steps
            x = x1 + (x2 - x1) * fraction
            y = y1 + (y2 - y1) * fraction
            if self.is_position_blocked(x, y, radius):
                return False
        return True

    @staticmethod
    def segment_intersects_rectangle(x1, y1, x2, y2, left, top, right, bottom):
        delta_x = x2 - x1
        delta_y = y2 - y1
        lower_bound = 0.0
        upper_bound = 1.0
        for direction, offset in (
            (-delta_x, x1 - left),
            (delta_x, right - x1),
            (-delta_y, y1 - top),
            (delta_y, bottom - y1),
        ):
            if direction == 0:
                if offset < 0:
                    return False
                continue
            fraction = offset / direction
            if direction < 0:
                lower_bound = max(lower_bound, fraction)
            else:
                upper_bound = min(upper_bound, fraction)
            if lower_bound > upper_bound:
                return False
        return True

    def has_line_of_sight(self, x1, y1, x2, y2):
        for obstacle in self.obstacles:
            left = obstacle["x"] - obstacle["width"] / 2
            top = obstacle["y"] - obstacle["height"] / 2
            right = obstacle["x"] + obstacle["width"] / 2
            bottom = obstacle["y"] + obstacle["height"] / 2
            if (
                max(x1, x2) < left
                or min(x1, x2) > right
                or max(y1, y2) < top
                or min(y1, y2) > bottom
            ):
                continue
            if self.segment_intersects_rectangle(
                x1, y1, x2, y2, left, top, right, bottom
            ):
                return False
        return True

    def on_key_press(self, event):
        key = event.keysym.lower()
        if key == "f11":
            self.set_fullscreen(not self.fullscreen)
        elif key == "escape" and self.fullscreen:
            self.set_fullscreen(False)
        else:
            self.keys_down.add(key)

    def on_key_release(self, event):
        self.keys_down.discard(event.keysym.lower())

    def on_mouse_press(self, _event):
        self.keys_down.add("button-1")

    def on_mouse_release(self, _event):
        self.keys_down.discard("button-1")

    def player_point(self, local_x, local_y):
        return self.unit_point(self.x, self.y, self.angle, local_x, local_y)

    def unit_point(self, x, y, angle, local_x, local_y):
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)
        return (
            x + local_x * cos_angle - local_y * sin_angle,
            y + local_x * sin_angle + local_y * cos_angle,
        )

    def draw_canvas_item(self, tag, name, kind, coords, **options):
        coords = tuple(coords)
        items = self.unit_items.setdefault(tag, {})
        item_coords = self.unit_item_coords.setdefault(tag, {})
        item_options = self.unit_item_options.setdefault(tag, {})
        item = items.get(name)
        desired_options = {**options, "state": tk.NORMAL}
        if item is None:
            create_item = getattr(self.canvas, f"create_{kind}")
            item = create_item(*coords, tags=(tag,), **options)
            items[name] = item
            item_coords[name] = coords
            item_options[name] = desired_options
        else:
            if item_coords[name] != coords:
                self.canvas.coords(item, *coords)
                item_coords[name] = coords
            if item_options[name] != desired_options:
                self.canvas.itemconfigure(item, **desired_options)
                item_options[name] = desired_options
        self.visible_unit_items[tag].add(name)

    def unit_polygon(self, tag, name, points, fill, outline, x, y, angle):
        coords = [
            coord
            for point in points
            for coord in self.unit_point(x, y, angle, *point)
        ]
        self.draw_canvas_item(
            tag, name, "polygon", coords, fill=fill, outline=outline, width=1
        )

    def draw_player(self):
        if self.player_health <= 0:
            self.hide_unit("player")
            return
        self.draw_unit(
            self.x,
            self.y,
            self.angle,
            self.team_var.get(),
            self.class_var.get().lower(),
            "player",
            self.player_health,
        )

    def draw_bots(self):
        for bot in self.bots:
            tag = self.bot_canvas_tag(bot)
            if not self.has_line_of_sight(self.x, self.y, bot.x, bot.y):
                self.hide_unit(tag)
                continue
            self.draw_unit(
                bot.x,
                bot.y,
                bot.angle,
                bot.team,
                bot.class_name,
                tag,
                bot.health,
            )

    @staticmethod
    def bot_canvas_tag(bot):
        return f"bot-{id(bot)}"

    def draw_unit(self, x, y, angle, team, class_name, tag, health):
        self.visible_unit_items[tag] = set()
        palette = TEAM_PALETTES[team]
        shape = CLASS_SHAPES[class_name]
        shadow_width, shadow_height = shape["shadow"]
        self.draw_canvas_item(
            tag,
            "shadow",
            "oval",
            (
                x - shadow_width,
                y - shadow_height,
                x + shadow_width,
                y + shadow_height,
            ),
            fill=palette["shadow"],
            outline="",
        )
        self.draw_canvas_item(
            tag,
            "ring",
            "oval",
            (x - 20, y - 20, x + 20, y + 20),
            outline=palette["ring"],
            width=1,
        )

        for index, track in enumerate(shape["tracks"]):
            self.unit_polygon(
                tag, f"track-{index}", track, palette["track"],
                palette["track_outline"], x, y, angle
            )
        self.unit_polygon(
            tag,
            "side",
            shape["side"],
            palette["side"],
            palette["outline"],
            x,
            y,
            angle,
        )
        self.unit_polygon(
            tag,
            "body",
            shape["body"],
            palette["body"],
            palette["outline"],
            x,
            y,
            angle,
        )
        for index, detail in enumerate(shape["details"]):
            self.unit_polygon(
                tag,
                f"detail-{index}",
                detail,
                palette["detail"],
                palette["detail_outline"],
                x,
                y,
                angle,
            )

        gun_start = self.unit_point(x, y, angle, 5, 0)
        gun_end = self.unit_point(x, y, angle, shape["gun_end"], 0)
        barrel_end = self.unit_point(x, y, angle, shape["barrel_end"], 0)
        self.draw_canvas_item(
            tag,
            "gun",
            "line",
            (*gun_start, *gun_end),
            fill=palette["gun"],
            width=shape["gun_width"],
            capstyle=tk.ROUND,
        )
        self.draw_canvas_item(
            tag,
            "barrel",
            "line",
            (*gun_end, *barrel_end),
            fill=palette["track_outline"],
            width=2,
        )

        helmet_x, helmet_y = self.unit_point(x, y, angle, 5, 0)
        helmet_radius = shape["helmet_radius"]
        self.draw_canvas_item(
            tag,
            "helmet",
            "oval",
            (
                helmet_x - helmet_radius,
                helmet_y - helmet_radius,
                helmet_x + helmet_radius,
                helmet_y + helmet_radius,
            ),
            fill=palette["helmet"],
            outline=palette["outline"],
            width=1,
        )
        if class_name == "medic":
            center_x, center_y = self.unit_point(x, y, angle, -4, 0)
            for name, start, end in (
                (
                    "medic-mark-horizontal",
                    (center_x - 3, center_y),
                    (center_x + 3, center_y),
                ),
                (
                    "medic-mark-vertical",
                    (center_x, center_y - 3),
                    (center_x, center_y + 3),
                ),
            ):
                self.draw_canvas_item(
                    tag,
                    name,
                    "line",
                    (*start, *end),
                    fill=palette["mark"],
                    width=1.5,
                )
        else:
            patch_x, patch_y = self.unit_point(x, y, angle, -4, 0)
            self.draw_canvas_item(
                tag,
                "mark",
                "oval",
                (patch_x - 2, patch_y - 2, patch_x + 2, patch_y + 2),
                fill=palette["mark"],
                outline="",
            )

        health_ratio = max(0.0, health / UNIT_MAX_HEALTH)
        bar_width = 24
        bar_y = y - shadow_height - 8
        self.draw_canvas_item(
            tag,
            "health-background",
            "rectangle",
            (
                x - bar_width / 2,
                bar_y - 2,
                x + bar_width / 2,
                bar_y + 2,
            ),
            fill="#20251d",
            outline="",
        )
        self.draw_canvas_item(
            tag,
            "health-fill",
            "rectangle",
            (
                x - bar_width / 2,
                bar_y - 2,
                x - bar_width / 2 + bar_width * health_ratio,
                bar_y + 2,
            ),
            fill="#8bc66b" if health_ratio > 0.35 else "#d96d59",
            outline="",
        )

        visible_items = self.visible_unit_items[tag]
        for name, item in self.unit_items[tag].items():
            options = self.unit_item_options[tag][name]
            if name not in visible_items and options["state"] != tk.HIDDEN:
                self.canvas.itemconfigure(item, state=tk.HIDDEN)
                options["state"] = tk.HIDDEN

    def hide_unit(self, tag):
        for name, item in self.unit_items.get(tag, {}).items():
            options = self.unit_item_options[tag][name]
            if options["state"] != tk.HIDDEN:
                self.canvas.itemconfigure(item, state=tk.HIDDEN)
                options["state"] = tk.HIDDEN

    def shoot(self, now):
        if now - self.last_shot < PROJECTILE_COOLDOWN:
            return

        self.spawn_projectile(
            self.x,
            self.y,
            self.angle,
            self.class_var.get().lower(),
            self.team_var.get(),
        )
        self.last_shot = now

    def spawn_projectile(self, x, y, angle, class_name, team):
        shape = CLASS_SHAPES[class_name]
        muzzle_x, muzzle_y = self.unit_point(
            x, y, angle, shape["barrel_end"], 0
        )
        projectile = self.canvas.create_oval(
            muzzle_x - PROJECTILE_RADIUS,
            muzzle_y - PROJECTILE_RADIUS,
            muzzle_x + PROJECTILE_RADIUS,
            muzzle_y + PROJECTILE_RADIUS,
            fill="#f5df74",
            outline="#fff4b0",
            width=1,
            tags="projectile",
        )
        self.projectiles.append(
            {
                "item": projectile,
                "x": muzzle_x,
                "y": muzzle_y,
                "vx": math.cos(angle) * PROJECTILE_SPEED,
                "vy": math.sin(angle) * PROJECTILE_SPEED,
                "life": 3.0,
                "team": team,
                "damage": CLASS_DAMAGE[class_name],
            }
        )

    def find_visible_enemy(self, bot, now):
        targets = []
        if self.player_health > 0 and self.team_var.get() != bot.team:
            targets.append(("player", self.x, self.y))
        targets.extend(
            (("bot", id(other)), other.x, other.y)
            for other in self.bots
            if other is not bot and other.health > 0 and other.team != bot.team
        )

        visible_targets = []
        for target_key, target_x, target_y in targets:
            dx = target_x - bot.x
            dy = target_y - bot.y
            distance = math.hypot(dx, dy)
            if distance > BOT_SIGHT_RANGE:
                continue
            if distance > 0:
                target_angle = math.atan2(dy, dx)
                angle_difference = abs(
                    (target_angle - bot.angle + math.pi) % math.tau - math.pi
                )
                if angle_difference > BOT_VISION_HALF_ANGLE:
                    continue
            if self.has_line_of_sight(bot.x, bot.y, target_x, target_y):
                visible_targets.append(
                    (distance, target_key, (target_x, target_y))
                )

        if not visible_targets:
            bot.detection_target = None
            return None
        distance, target_key, target_position = min(
            visible_targets, key=lambda target: target[0]
        )
        if bot.detection_target != target_key:
            bot.detection_target = target_key
            bot.detection_started = now
            distance_ratio = min(distance / BOT_SIGHT_RANGE, 1.0)
            bot.detection_delay = (
                BOT_DETECTION_MIN_DELAY
                + (BOT_DETECTION_MAX_DELAY - BOT_DETECTION_MIN_DELAY)
                * distance_ratio
            )
        if now - bot.detection_started < bot.detection_delay:
            return None
        return target_position

    def find_projectile_hit(self, projectile, x1, y1, x2, y2):
        segment_x = x2 - x1
        segment_y = y2 - y1
        segment_length_squared = segment_x**2 + segment_y**2
        targets = []
        if self.player_health > 0 and self.team_var.get() != projectile["team"]:
            targets.append((self, self.x, self.y, PLAYER_RADIUS))
        targets.extend(
            (bot, bot.x, bot.y, BOT_RADIUS)
            for bot in self.bots
            if bot.health > 0 and bot.team != projectile["team"]
        )

        hits = []
        for unit, target_x, target_y, radius in targets:
            if segment_length_squared == 0:
                fraction = 0.0
            else:
                fraction = (
                    (target_x - x1) * segment_x + (target_y - y1) * segment_y
                ) / segment_length_squared
                fraction = max(0.0, min(1.0, fraction))
            closest_x = x1 + fraction * segment_x
            closest_y = y1 + fraction * segment_y
            hit_radius = radius + PROJECTILE_RADIUS
            if math.hypot(target_x - closest_x, target_y - closest_y) <= hit_radius:
                hits.append((fraction, unit))

        if not hits:
            return None
        _, unit = min(hits, key=lambda hit: hit[0])
        return unit

    def apply_damage(self, unit, damage):
        if unit is self:
            self.player_health = max(0, self.player_health - damage)
            if self.player_health == 0:
                self.hide_unit("player")
                self.canvas.itemconfigure(self.death_item, state=tk.NORMAL)
            return

        unit.health = max(0, unit.health - damage)
        if unit.health == 0:
            self.hide_unit(self.bot_canvas_tag(unit))
            self.bots.remove(unit)

    def update_projectiles(self, elapsed):
        remaining = []
        for projectile in self.projectiles:
            old_x = projectile["x"]
            old_y = projectile["y"]
            next_x = old_x + projectile["vx"] * elapsed
            next_y = old_y + projectile["vy"] * elapsed
            projectile["life"] -= elapsed

            if (
                projectile["life"] <= 0
                or next_x < -PROJECTILE_RADIUS
                or next_x > self.width + PROJECTILE_RADIUS
                or next_y < -PROJECTILE_RADIUS
                or next_y > self.height + PROJECTILE_RADIUS
                or not self.segment_is_clear(
                    old_x, old_y, next_x, next_y, PROJECTILE_RADIUS
                )
            ):
                self.canvas.delete(projectile["item"])
                continue

            hit = self.find_projectile_hit(
                projectile, old_x, old_y, next_x, next_y
            )
            if hit is not None:
                self.apply_damage(hit, projectile["damage"])
                self.canvas.delete(projectile["item"])
                continue

            projectile["x"] = next_x
            projectile["y"] = next_y
            self.canvas.coords(
                projectile["item"],
                next_x - PROJECTILE_RADIUS,
                next_y - PROJECTILE_RADIUS,
                next_x + PROJECTILE_RADIUS,
                next_y + PROJECTILE_RADIUS,
            )
            remaining.append(projectile)
        self.projectiles = remaining

    def update(self):
        now = time.perf_counter()
        elapsed = min(now - self.last_frame, 0.05)
        self.last_frame = now
        self.fps_frame_count += 1
        fps_elapsed = now - self.fps_last_update
        if fps_elapsed >= 0.5:
            self.fps_value = self.fps_frame_count / fps_elapsed
            self.fps_frame_count = 0
            self.fps_last_update = now
            self.canvas.itemconfigure(self.fps_item, text=f"FPS: {self.fps_value:.0f}")

        if self.player_health > 0:
            if "a" in self.keys_down:
                self.angle -= TURN_SPEED * elapsed
            if "d" in self.keys_down:
                self.angle += TURN_SPEED * elapsed

            movement = 0
            player_speed = self.unit_move_speed(
                self.class_var.get().lower(), self.x, self.y
            )
            if "w" in self.keys_down:
                movement += player_speed * elapsed
            if "s" in self.keys_down:
                movement -= player_speed * elapsed
            next_x = self.x + math.cos(self.angle) * movement
            next_y = self.y + math.sin(self.angle) * movement
            if self.segment_is_clear(
                self.x, self.y, next_x, next_y, PLAYER_RADIUS
            ):
                self.x = next_x
                self.y = next_y
            else:
                if self.segment_is_clear(
                    self.x, self.y, next_x, self.y, PLAYER_RADIUS
                ):
                    self.x = next_x
                if self.segment_is_clear(
                    self.x, self.y, self.x, next_y, PLAYER_RADIUS
                ):
                    self.y = next_y
            self.x = max(14, min(self.width - 14, self.x))
            self.y = max(14, min(self.height - 14, self.y))

            if "space" in self.keys_down or "button-1" in self.keys_down:
                self.shoot(now)

        for bot in self.bots:
            bot.ai.update(bot, self, elapsed, now)
        self.draw_bots()
        self.draw_player()
        self.update_projectiles(elapsed)
        self.update_shadows()
        self.update_camera()
        self.root.after(FRAME_INTERVAL_MS, self.update)


class MainMenu:
    BACKGROUND = "#263522"
    PANEL = "#34452a"
    FOREGROUND = "#edf2df"
    BUTTON = "#526d3c"

    def __init__(self, root):
        self.root = root
        self.enemy_count_var = tk.IntVar(master=root, value=1)
        self.root.title("RTS")
        self.root.attributes("-fullscreen", False)
        self.root.resizable(False, False)
        screen_x = (root.winfo_screenwidth() - WINDOW_WIDTH) // 2
        screen_y = (root.winfo_screenheight() - WINDOW_HEIGHT) // 2
        self.root.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{screen_x}+{screen_y}"
        )
        self.show_main_menu()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_page(self, title, description):
        self.clear()
        self.root.configure(background=self.BACKGROUND)
        panel = tk.Frame(
            self.root,
            background=self.PANEL,
            padx=64,
            pady=48,
        )
        panel.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(
            panel,
            text=title,
            background=self.PANEL,
            foreground=self.FOREGROUND,
            font=("TkDefaultFont", 30, "bold"),
        ).pack(pady=(0, 12))
        tk.Label(
            panel,
            text=description,
            background=self.PANEL,
            foreground=self.FOREGROUND,
            font=("TkDefaultFont", 12),
        ).pack(pady=(0, 24))
        return panel

    def create_button(self, parent, text, command):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            background=self.BUTTON,
            foreground=self.FOREGROUND,
            activebackground="#607b47",
            activeforeground="#ffffff",
            font=("TkDefaultFont", 14, "bold"),
            width=20,
            padx=12,
            pady=8,
            highlightthickness=0,
            borderwidth=0,
        )
        button.pack(pady=6)

    def show_main_menu(self):
        panel = self.create_page("RTS", "Island battlefield")
        self.create_button(panel, "Start", self.start_game)
        self.create_button(panel, "Settings", self.show_settings)

    def show_settings(self):
        panel = self.create_page("Settings", "Choose game options.")
        self.create_enemy_count_option(panel)
        for option_name in ("Game option 2", "Game option 3"):
            self.create_placeholder_option(panel, option_name)
        self.create_button(panel, "Back", self.show_main_menu)

    def create_enemy_count_option(self, parent):
        row = tk.Frame(parent, background=self.PANEL)
        row.pack(fill="x", pady=6)
        tk.Label(
            row,
            text="Number of enemies",
            width=20,
            anchor="w",
            background=self.PANEL,
            foreground=self.FOREGROUND,
            font=("TkDefaultFont", 12),
        ).pack(side="left", padx=(0, 20))
        menu = tk.OptionMenu(
            row,
            self.enemy_count_var,
            *range(1, len(BOT_SPAWN_POSITIONS) + 1),
        )
        menu.config(
            background=self.BUTTON,
            foreground=self.FOREGROUND,
            activebackground="#607b47",
            activeforeground="#ffffff",
            highlightthickness=0,
            width=8,
        )
        menu["menu"].config(
            background=self.BUTTON,
            foreground=self.FOREGROUND,
            activebackground="#607b47",
            activeforeground="#ffffff",
        )
        menu.pack(side="right")

    def create_placeholder_option(self, parent, option_name):
        row = tk.Frame(parent, background=self.PANEL)
        row.pack(fill="x", pady=6)
        tk.Label(
            row,
            text=option_name,
            width=20,
            anchor="w",
            background=self.PANEL,
            foreground=self.FOREGROUND,
            font=("TkDefaultFont", 12),
        ).pack(side="left", padx=(0, 20))
        tk.Label(
            row,
            text="Coming soon",
            background=self.PANEL,
            foreground="#b7c1aa",
            font=("TkDefaultFont", 11, "italic"),
        ).pack(side="right")

    def start_game(self):
        self.clear()
        Battlefield(self.root, enemy_count=self.enemy_count_var.get())


def main():
    root = tk.Tk()
    MainMenu(root)
    root.mainloop()


if __name__ == "__main__":
    main()
