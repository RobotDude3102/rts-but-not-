import math
import time
import tkinter as tk


WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640
PLAYER_SPEED = 190
TURN_SPEED = 2.8
FRAME_INTERVAL_MS = 16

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


class Battlefield:
    def __init__(self, root):
        self.root = root
        self.root.title("rts")
        self.fullscreen = True
        self.width = root.winfo_screenwidth()
        self.height = root.winfo_screenheight()
        self.root.resizable(True, True)

        self.canvas = tk.Canvas(
            root,
            width=self.width,
            height=self.height,
            background="#526d3c",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.x = self.width / 2
        self.y = self.height / 2
        self.angle = -math.pi / 2
        self.keys_down = set()
        self.last_frame = time.perf_counter()

        self.team_var = tk.StringVar(value="Team 1")
        self.class_var = tk.StringVar(value="Infantry")
        self.create_selection_menus()

        self.draw_terrain()
        self.draw_player()

        root.bind("<KeyPress>", self.on_key_press)
        root.bind("<KeyRelease>", self.on_key_release)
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

        self.width = width
        self.height = height
        self.canvas.config(width=width, height=height)
        self.x = max(14, min(width - 14, self.x))
        self.y = max(14, min(height - 14, self.y))
        self.canvas.delete("terrain")
        self.draw_terrain()
        self.draw_player()

    def draw_terrain(self):
        for x in range(0, self.width, 48):
            self.canvas.create_line(
                x, 0, x, self.height, fill="#607b47", width=1, tags="terrain"
            )
        for y in range(0, self.height, 48):
            self.canvas.create_line(
                0, y, self.width, y, fill="#607b47", width=1, tags="terrain"
            )

        self.canvas.create_text(
            16,
            16,
            anchor="nw",
            text="W/S: move    A/D: turn",
            fill="#edf2df",
            font=("TkDefaultFont", 12, "bold"),
            tags="terrain",
        )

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

    def player_point(self, local_x, local_y):
        cos_angle = math.cos(self.angle)
        sin_angle = math.sin(self.angle)
        return (
            self.x + local_x * cos_angle - local_y * sin_angle,
            self.y + local_x * sin_angle + local_y * cos_angle,
        )

    def player_polygon(self, points, fill, outline):
        coords = [
            coord
            for point in points
            for coord in self.player_point(*point)
        ]
        self.canvas.create_polygon(
            *coords, fill=fill, outline=outline, width=1, tags="player"
        )

    def draw_player(self):
        self.canvas.delete("player")
        palette = TEAM_PALETTES[self.team_var.get()]
        shape = CLASS_SHAPES[self.class_var.get().lower()]
        shadow_width, shadow_height = shape["shadow"]
        self.canvas.create_oval(
            self.x - shadow_width,
            self.y - shadow_height,
            self.x + shadow_width,
            self.y + shadow_height,
            fill=palette["shadow"],
            outline="",
            tags="player",
        )
        self.canvas.create_oval(
            self.x - 20,
            self.y - 20,
            self.x + 20,
            self.y + 20,
            outline=palette["ring"],
            width=1,
            tags="player",
        )

        for track in shape["tracks"]:
            self.player_polygon(track, palette["track"], palette["track_outline"])
        self.player_polygon(shape["side"], palette["side"], palette["outline"])
        self.player_polygon(shape["body"], palette["body"], palette["outline"])
        for detail in shape["details"]:
            self.player_polygon(
                detail, palette["detail"], palette["detail_outline"]
            )

        gun_start = self.player_point(5, 0)
        gun_end = self.player_point(shape["gun_end"], 0)
        barrel_end = self.player_point(shape["barrel_end"], 0)
        self.canvas.create_line(
            *gun_start,
            *gun_end,
            fill=palette["gun"],
            width=shape["gun_width"],
            capstyle=tk.ROUND,
            tags="player",
        )
        self.canvas.create_line(
            *gun_end,
            *barrel_end,
            fill=palette["track_outline"],
            width=2,
            tags="player",
        )

        helmet_x, helmet_y = self.player_point(5, 0)
        helmet_radius = shape["helmet_radius"]
        self.canvas.create_oval(
            helmet_x - helmet_radius,
            helmet_y - helmet_radius,
            helmet_x + helmet_radius,
            helmet_y + helmet_radius,
            fill=palette["helmet"],
            outline=palette["outline"],
            width=1,
            tags="player",
        )
        if self.class_var.get().lower() == "medic":
            center_x, center_y = self.player_point(-4, 0)
            for start, end in (
                ((center_x - 3, center_y), (center_x + 3, center_y)),
                ((center_x, center_y - 3), (center_x, center_y + 3)),
            ):
                self.canvas.create_line(
                    *start,
                    *end,
                    fill=palette["mark"],
                    width=1.5,
                    tags="player",
                )
        else:
            patch_x, patch_y = self.player_point(-4, 0)
            self.canvas.create_oval(
                patch_x - 2,
                patch_y - 2,
                patch_x + 2,
                patch_y + 2,
                fill=palette["mark"],
                outline="",
                tags="player",
            )

    def update(self):
        now = time.perf_counter()
        elapsed = min(now - self.last_frame, 0.05)
        self.last_frame = now

        if "a" in self.keys_down:
            self.angle -= TURN_SPEED * elapsed
        if "d" in self.keys_down:
            self.angle += TURN_SPEED * elapsed

        movement = 0
        if "w" in self.keys_down:
            movement += PLAYER_SPEED * elapsed
        if "s" in self.keys_down:
            movement -= PLAYER_SPEED * elapsed

        self.x += math.cos(self.angle) * movement
        self.y += math.sin(self.angle) * movement
        self.x = max(14, min(self.width - 14, self.x))
        self.y = max(14, min(self.height - 14, self.y))

        self.draw_player()
        self.root.after(FRAME_INTERVAL_MS, self.update)


def main():
    root = tk.Tk()
    Battlefield(root)
    root.mainloop()


if __name__ == "__main__":
    main()
