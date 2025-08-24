generate requirements.txt for a game with physics, panda3d, pygame and support for space simulations.

using modern python 3.12 features and opengl features, create a title screen called Kessler Run, with tiny pixel-art satellites bouncing around and colliding, and a spaceship that the player can control to avoid the debris. The game should have a scoring system based on how long the player can survive without colliding with any debris. Include sound effects for collisions and background music for the title screen.# It can make the Kessler Run in less than 12 parsecs!

The music can use modern music dependencies like pydub or similar, and simulate collision effects.

It should be simulated asethetically after The Drednaught Factor, a classic space game from the 1980s for the Intellivision.

A Kessler Syndrome simulation.

# Requirements

panda3d
pygame
pydub
numpy
scipy
PyOpenGL
PyOpenGL_accelerate
Pillow
httpx
uvloop
async-timeout
aiofiles
python-dotenv
uv
ruff
ty
debugpy

## Point System

The player earns points based on the time survived without collisions. The longer the player avoids debris, the higher the score.

## Sound Effects

Use pydub to create sound effects for collisions and background music for the title screen. The music should be reminiscent of classic space games but with a modern twist.

## Game Features

- Title screen with pixel-art satellites and a spaceship.
- Player controls to navigate the spaceship and avoid debris.
- Scoring system based on survival time.
- Sound effects for collisions and background music.
- Aesthetic inspired by The Drednaught Factor.
- Physics simulation for realistic movement and collisions.
- Use modern Python 3.12 features for better performance and code readability.
- OpenGL features for enhanced graphics and rendering.
- Async programming for smoother gameplay and responsiveness.
- Modular code structure for easy maintenance and updates.

## Compilation

To compile the game, use PyInstaller or a similar tool to package the Python code and dependencies into a standalone executable. Ensure that all assets (images, sounds) are included in the package.

# Example command to compile with PyInstaller

pyinstaller --onefile --windowed --add-data "assets:assets" kessler_run.py

# Example command to run the game

python kessler_run.py

# With uv

uv run kessler_run:app --host 0.0.0.0 --port 80000 --reload0 --log-level debug

# It can make the Kessler Run in less than 12 parsecs!