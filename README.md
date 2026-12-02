# Self-driving 2D car

A 2D car that follows a dark line around an oval track using simple sensors.
Built with Python and Pygame for "Assignment 1: Make a Car Drive Itself".

## What it does
The car repeats the loop **sense → think → act** 60 times per second:
- **Sense:** 5 sensors ahead of the car check if the floor is dark (on the line) or light.
- **Think:** a "brain" turns the readings into a steering value from -1 to +1.
  Two brains are included: bang-bang (full left / right / straight) and proportional (steering grows with the error).
- **Act:** the car turns and moves forward.

Extra features: wobble meter, safe stop when the line is lost (30 frames), lap timer.

## How to run
```
python3 -m venv venv
source venv/bin/activate
pip install pygame-ce
python main.py
```

## Keys
| Key | Action |
|---|---|
| Left / Right | steer (manual mode) |
| Up / Down | speed +0.5 / -0.5 |
| A | autopilot on/off |
| B | switch brain (bang-bang / proportional) |
| R | reset |
| Esc | quit |

## KP tuning (proportional brain, 3 laps each)
| KP | Speed 5: frames off line | Speed 5: wobble | Speed 8: frames off line | Speed 8: wobble |
KP	Speed 5: frames off line	Speed 5: wobble	Speed 8: frames off line	Speed 8: wobble
0.01	37 (lost line)	0.004	47 (lost line)	0.006
0.03	0	0.105 	121	0.049
0.05	0	0.214	0	0.195
0.08	0	0.358	0	0.311
0.15	0	0.666	0	0.627

Chosen value: **KP = 0.05**. Too small and the car reacts too late and leaves the line;
too big and it overcorrects and wobbles. 0.05 stays on the line at both speeds with moderate wobble.

