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

The bot uses a replaceable AI behavior. The default rifleman behavior seeks the
nearest unit on another team, plans around blockades and sandbags, and fires
only when it has a clear line of sight. Units collide with obstacles, and
projectiles stop at them. It ignores units on its own team. Bot fire intervals
vary by class: scouts fire fastest, while heavy units fire slowest.
