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

Bots use a replaceable AI behavior. The default rifleman behavior seeks the
nearest unit on another team, moves toward it until in range, then stops and
fires. Bots on the same team ignore each other.
