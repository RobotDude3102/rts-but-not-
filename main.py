import math
import time
import tkinter as tk


WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640
PLAYER_SPEED = 190
TURN_SPEED = 2.8
FRAME_INTERVAL_MS = 16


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

        self.draw_terrain()
        self.draw_player()

        root.bind("<KeyPress>", self.on_key_press)
        root.bind("<KeyRelease>", self.on_key_release)
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        root.attributes("-fullscreen", True)
        root.focus_set()
        self.update()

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
        self.canvas.create_oval(
            self.x - 18,
            self.y - 13,
            self.x + 18,
            self.y + 13,
            fill="#3c5030",
            outline="",
            tags="player",
        )
        self.canvas.create_oval(
            self.x - 20,
            self.y - 20,
            self.x + 20,
            self.y + 20,
            outline="#d8d69c",
            width=1,
            tags="player",
        )

        self.player_polygon(
            [(-12, -5), (-8, -6), (-6, -2), (-11, -1)],
            "#292a24",
            "#171915",
        )
        self.player_polygon(
            [(-12, 5), (-8, 6), (-6, 2), (-11, 1)],
            "#292a24",
            "#171915",
        )
        self.player_polygon(
            [(-12, -6), (-5, -7), (-3, 7), (-12, 6)],
            "#52613b",
            "#303b2b",
        )
        self.player_polygon(
            [
                (-8, -5),
                (-3, -8),
                (6, -7),
                (11, -3),
                (11, 3),
                (6, 7),
                (-3, 8),
                (-8, 5),
            ],
            "#87905a",
            "#303b2b",
        )
        self.player_polygon(
            [(-1, -7), (4, -6), (7, -3), (2, -2)],
            "#a3a16a",
            "#59613f",
        )
        self.player_polygon(
            [(-1, 7), (4, 6), (7, 3), (2, 2)],
            "#a3a16a",
            "#59613f",
        )

        gun_start = self.player_point(5, 0)
        gun_end = self.player_point(19, 0)
        barrel_end = self.player_point(23, 0)
        self.canvas.create_line(
            *gun_start,
            *gun_end,
            fill="#292a24",
            width=4,
            capstyle=tk.ROUND,
            tags="player",
        )
        self.canvas.create_line(
            *gun_end,
            *barrel_end,
            fill="#171915",
            width=2,
            tags="player",
        )

        helmet_x, helmet_y = self.player_point(5, 0)
        self.canvas.create_oval(
            helmet_x - 5,
            helmet_y - 5,
            helmet_x + 5,
            helmet_y + 5,
            fill="#c0b994",
            outline="#34382d",
            width=1,
            tags="player",
        )
        patch_x, patch_y = self.player_point(-4, 0)
        self.canvas.create_oval(
            patch_x - 2,
            patch_y - 2,
            patch_x + 2,
            patch_y + 2,
            fill="#91bbd0",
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
