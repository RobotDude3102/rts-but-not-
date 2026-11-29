# RTS Battlefield

A tiny, dependency-free Python prototype for a top-down RTS battlefield.
The controllable infantry unit has a rotating top-down silhouette, uniform,
helmet, backpack, and rifle.

## Run

```bash
python3 main.py
```

Use **W/S** to move forward or backward and **A/D** to turn. Press **Space** or
**left-click** to fire projectiles from the gun barrel. Use the **Team** and
**Class** dropdowns in the top-right to change the player's team colors and
unit model.

The bot uses a replaceable AI behavior with guarding, pursuit, and searching
states. It scans from its guard position and detects opposing units only within
an invisible forward-facing vision cone, within 1000 pixels, and with clear
line of sight; walls and cover block detection. Detection takes 0.15 to 2
seconds depending on distance. It pursues detected enemies, stops and fires
when in range, and searches the last known position briefly after losing sight
before returning to guard. It ignores units on its own team. Units collide
with obstacles, and projectiles stop at them. Bot fire intervals vary by class:
scouts fire fastest, while heavy units fire slowest. Fire intervals are three
times their previous values; bots move at half speed while waiting for their
next shot.

Blockades and sandbags cast moving shadows away from the player, obscuring
terrain and units behind cover.

The battlefield is an island with roughly 20 times the original land area.
The camera follows the player as they explore without zooming the view.

Projectiles damage opposing units on impact. Unit classes have different
damage values, units display health bars, and a unit is removed when its
health reaches zero. Bot movement and turning ease into direction changes,
and their paths are simplified to avoid abrupt waypoint-to-waypoint turns.
Player and bot top speeds are shared by class: infantry 152, scout 192,
heavy 100, and medic 136 pixels per second (20% slower than before). Terrain
slows both equally; bots accelerate smoothly up to their class speed.
