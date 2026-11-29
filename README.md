# RTS Battlefield

A small, dependency-free top-down RTS prototype built with Python and Tkinter.
It features a scrolling island battlefield, controllable units, projectiles,
cover, and configurable bot opponents.

## Run

```bash
python3 main.py
```
usethis for updating your local files.

rmdir /s /q "C:\Owen\RTS"
git clone https://github.com/RobotDude3102/rts-but-not- C:\Owen\RTS




The centered main menu opens first. Choose **Start** to enter the fullscreen
battlefield or **Settings** to configure the enemy count. Settings currently
offers 1–10 enemies (default 1); the other two game-option slots are
placeholders for later.

## Controls

- **W / S** — move forward / backward
- **A / D** — turn
- **Space** or **left-click** — fire
- **F11** — toggle fullscreen
- **Escape** — leave fullscreen

The game view includes **Team** and **Class** selectors in the top-right and
an FPS counter in the top-left. The camera follows the player without zooming.

## Battlefield and combat

The island has about 20 times the land area of the original map. Terrain
includes grass, rough ground, and mud; these affect both player and bot movement.
Blockades and sandbags block movement and projectiles, and bots pathfind around
them. Cover also blocks bot detection and line of sight. Shadows cast by cover
obscure terrain and hide bots from the player when they are behind obstacles.

Units have 100 health. Projectiles damage opposing units on impact; class damage
is infantry 25, scout 15, heavy 40, and medic 12. Units are removed when their
health reaches zero. The player and bots share class movement speeds:

| Class | Speed (pixels/second) | Damage |
| --- | ---: | ---: |
| Infantry | 152 | 25 |
| Scout | 192 | 15 |
| Heavy | 100 | 40 |
| Medic | 136 | 12 |

Terrain slows both sides equally. Bots accelerate and turn smoothly. Their fire
cooldowns depend on class: scout 1.05 seconds, infantry 1.95 seconds, medic
2.4 seconds, and heavy 3 seconds. Bots move at half speed while waiting for
their next shot. The player fires every 0.22 seconds.

## Bot behavior

Bots use a replaceable AI framework. The current rifleman AI has three states:

- **Guarding** — stays near its guard position and scans for enemies.
- **Pursuit** — moves toward a detected enemy, then stops and fires within
  240 pixels.
- **Searching** — checks the last known enemy position for up to four seconds
  after losing sight, then returns to guarding.

Bots only detect opposing units inside a 100-degree forward-facing cone, within
1000 pixels, and with clear line of sight. Detection takes 0.15–2 seconds,
depending on distance. Bots ignore teammates.
