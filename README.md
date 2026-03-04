# Connect4-Python


This repository contains a simple Connect Four implementation in Python. It includes both a Pygame-based GUI (two-player and AI) and a Tkinter-based UI that uses the same game logic.

Files
- `connect4.py`: Pygame-based two-player (local) version.
- `connect4_with_ai.py`: Pygame-based player vs AI version. The AI uses a minimax search with alpha-beta pruning and a heuristic evaluation.
- `connect4_tk.py`: Tkinter-based UI (Player vs AI) that reuses the game logic from `connect4_with_ai.py`.

Design notes
- The game logic (board representation, move application, win detection, AI minimax and evaluation) is implemented as functions so the logic can be reused by multiple frontends.
- The Pygame scripts have been structured so they can be imported safely by other modules (the main game loop and pygame initialization is guarded or checked before execution). This allows `connect4_tk.py` to import the AI functions without launching a Pygame window.

How the AI works (brief)
- Board representation: a NumPy array of shape `6x7` where `0` is empty, `1` is the player, `2` is the AI.
- The AI chooses moves with `minimax` (alpha-beta pruning). At depth 0 or terminal positions, a heuristic `score_position` is used to evaluate the board.
- The heuristic counts windows of length 4 and scores them based on the number of AI or player pieces, with a bonus for central column control.

Dependencies
- Python 3.8+ (you are already running Python 3.13 per workspace info)
- NumPy
- Pygame (for the Pygame GUIs)
- Tkinter (usually included with standard Python on Windows)

Install required packages (PowerShell):
```powershell
python -m pip install numpy pygame
```

Run
- Pygame two-player:
```powershell
python .\connect4.py
```
- Pygame player vs AI:
```powershell
python .\connect4_with_ai.py
```
- Tkinter Player vs AI UI (recommended for a lightweight UI):
```powershell
python .\connect4_tk.py
```

Tkinter UI features
- Uses the same `create_board`, `drop_piece`, `winning_move`, and `minimax` functions from `connect4_with_ai.py`.
- Includes a slider for AI depth (default 4) to trade off strength vs speed.
- Has toggles for `Shading` and `Animate` to adjust visuals and performance, and a `Speed` control for animation frame delay.



