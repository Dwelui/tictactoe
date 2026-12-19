# Tic Tac Toe

Play tic-tac-toe from the terminal while the board is mirrored on a breadboard with LEDs (Raspberry Pi + [gpiozero](https://gpiozero.readthedocs.io/)).

The game logic talks to **drivers** that render the same state in different ways:

- **CLI (`ConsoleDriver`)** — ASCII board in the terminal; you enter cell positions 1–9.
- **Breadboard (`LedDriver`)** — nine cell LEDs plus a turn indicator; blinking vs steady light distinguish X and O.

![Wired breadboard setup](20261219_205819.jpg)

Run on the Pi with the hardware wired as in the photo:

```bash
python main.py
```