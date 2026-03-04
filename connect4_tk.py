import tkinter as tk
from tkinter import messagebox
import math

# Import game logic from the AI-enabled module (safe because that module's runnable code
# is now guarded by if __name__ == '__main__')
import game_core as core

ROW_COUNT = core.ROW_COUNT
COLUMN_COUNT = core.COLUMN_COUNT

SQUARESIZE = 80
WIDTH = COLUMN_COUNT * SQUARESIZE
HEIGHT = (ROW_COUNT + 1) * SQUARESIZE

class Connect4Tk:
    def __init__(self, root, ai_depth=4):
        self.root = root
        self.ai_depth = ai_depth
        root.title("Connect4 - Tkinter UI")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg='black', highlightthickness=0)
        self.canvas.pack()

        ctrl = tk.Frame(root)
        ctrl.pack(fill='x')
        self.status = tk.Label(ctrl, text='Turn: Player', anchor='w')
        self.status.pack(side='left')
        tk.Button(ctrl, text='Restart', command=self.restart).pack(side='right')

        # AI depth slider
        tk.Label(ctrl, text='AI depth:').pack(side='left', padx=(8,0))
        self.depth_var = tk.IntVar(value=self.ai_depth)
        self.depth_scale = tk.Scale(ctrl, from_=1, to=6, orient='horizontal', variable=self.depth_var)
        self.depth_scale.pack(side='left')

        self.canvas.bind('<Button-1>', self.on_click)

        self.board = core.create_board()
        self.game_over = False
        self.turn = core.PLAYER  # PLAYER (0) starts

        # animation and performance settings
        self.animating = False
        self.shading = tk.BooleanVar(value=True)
        self.anim_var = tk.BooleanVar(value=True)
        tk.Checkbutton(ctrl, text='Shading', variable=self.shading).pack(side='left', padx=(6,0))
        tk.Checkbutton(ctrl, text='Animate', variable=self.anim_var).pack(side='left')
        tk.Label(ctrl, text='Speed:').pack(side='left', padx=(8,0))
        self.speed_var = tk.IntVar(value=20)  # milliseconds per animation frame
        self.speed_scale = tk.Scale(ctrl, from_=5, to=80, orient='horizontal', variable=self.speed_var)
        self.speed_scale.pack(side='left')

        # prepare static board items once to avoid full redraws
        self._built = False
        self.pieces_tag = 'piece'
        self.build_static_board()
        self.draw_board()

    def restart(self):
        self.board = core.create_board()
        self.game_over = False
        self.turn = core.PLAYER
        self.status.config(text='Turn: Player')
        # remove any piece items and redraw pieces layer (board static remains)
        self.canvas.delete(self.pieces_tag)
        self.draw_board()

    def build_static_board(self):
        """Create the static board background and holes once."""
        if self._built:
            return
        # board background
        self.canvas.create_rectangle(0, SQUARESIZE, WIDTH, HEIGHT, fill='#0b61d8', outline='', tags=('board',))

        for c in range(COLUMN_COUNT):
            for r in range(ROW_COUNT):
                cx = int(c * SQUARESIZE + SQUARESIZE/2)
                cy = int(HEIGHT - (r * SQUARESIZE + SQUARESIZE/2))
                outer = (cx - SQUARESIZE/2 + 5, cy - SQUARESIZE/2 + 5,
                         cx + SQUARESIZE/2 - 5, cy + SQUARESIZE/2 - 5)
                # hole shadow and rim
                self.canvas.create_oval(outer, fill='#03213a', outline='', tags=('hole',))
                self.canvas.create_oval(outer[0]+4, outer[1]+4, outer[2]-4, outer[3]-4, fill='black', outline='', tags=('hole_inner',))

        self._built = True

    def create_piece_item(self, col, row, piece):
        """Create a piece graphic at (col,row). Does not modify board state.
        Tags the item with `self.pieces_tag` and a cell-specific tag.
        """
        cx = int(col * SQUARESIZE + SQUARESIZE/2)
        cy = int(HEIGHT - (row * SQUARESIZE + SQUARESIZE/2))
        tag_cell = f'piece_{row}_{col}'
        color = '#d72631' if piece == core.PLAYER_PIECE else '#ffd24a'
        dark = '#8b0f14' if piece == core.PLAYER_PIECE else '#c9a92a'

        if self.shading.get():
            # shadow
            shadow_off = 6
            disc_radius = SQUARESIZE//2 - 10
            self.canvas.create_oval(cx - disc_radius + 8 + shadow_off, cy - disc_radius + 10 + shadow_off,
                                    cx + disc_radius - 8 + shadow_off, cy + disc_radius - 8 + shadow_off,
                                    fill='#111111', outline='', tags=(self.pieces_tag, tag_cell))
            # main rim darker
            self.canvas.create_oval(cx - disc_radius + 8, cy - disc_radius + 8,
                                    cx + disc_radius - 8, cy + disc_radius - 8,
                                    fill=dark, outline='', tags=(self.pieces_tag, tag_cell))
            # highlight
            self.canvas.create_oval(cx - disc_radius + 18, cy - disc_radius + 12,
                                    cx + disc_radius - 18, cy + disc_radius - 18,
                                    fill=color, outline='', tags=(self.pieces_tag, tag_cell))
            # small specular
            self.canvas.create_oval(cx + SQUARESIZE//6, cy - SQUARESIZE//6,
                                    cx + SQUARESIZE//6 + 10, cy - SQUARESIZE//6 + 6,
                                    fill='white', outline='', tags=(self.pieces_tag, tag_cell))
        else:
            r = SQUARESIZE//2 - 12
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline='', tags=(self.pieces_tag, tag_cell))

    def draw_board(self):
        """Redraw only pieces; static board already built."""
        # remove previous piece items
        self.canvas.delete(self.pieces_tag)

        # draw current pieces only
        for c in range(COLUMN_COUNT):
            for r in range(ROW_COUNT):
                piece = int(self.board[r][c])
                if piece != core.EMPTY:
                    self.create_piece_item(c, r, piece)

    def on_click(self, event):
        if self.game_over:
            return

        if self.animating:
            return

        col = int(math.floor(event.x / SQUARESIZE))
        if col < 0 or col >= COLUMN_COUNT:
            return

        if core.is_valid_location(self.board, col):
            target_row = core.get_next_open_row(self.board, col)
            # animate drop for player's piece then set board and let AI respond
            if self.anim_var.get():
                self.animating = True
                self.animate_drop(col, target_row, core.PLAYER_PIECE, lambda: self.after_player_move(col, target_row))
            else:
                # direct place without animation (faster)
                core.drop_piece(self.board, target_row, col, core.PLAYER_PIECE)
                self.create_piece_item(col, target_row, core.PLAYER_PIECE)
                self.after_player_move(col, target_row)

    def after_player_move(self, col, row):
        # set the board state after animation finished
        core.drop_piece(self.board, row, col, core.PLAYER_PIECE)
        if core.winning_move(self.board, core.PLAYER_PIECE):
            self.draw_board()
            self.game_over = True
            self.status.config(text='Player wins!')
            messagebox.showinfo('Game Over', 'Player wins!')
            self.animating = False
            return

        self.draw_board()
        self.turn = core.AI
        self.status.config(text='Turn: AI')
        self.root.update()

        # AI move (use selected depth)
        depth = int(self.depth_var.get())
        col_choice, score = core.minimax(self.board.copy(), depth, -math.inf, math.inf, True)
        if col_choice is None:
            valid = core.get_valid_locations(self.board)
            if len(valid) == 0:
                messagebox.showinfo('Game Over', 'Draw!')
                self.game_over = True
                self.animating = False
                return
            col_choice = valid[0]

        if core.is_valid_location(self.board, col_choice):
            target_row = core.get_next_open_row(self.board, col_choice)
            # animate AI drop
            self.animate_drop(col_choice, target_row, core.AI_PIECE, lambda: self.after_ai_move(col_choice, target_row))

    def after_ai_move(self, col, row):
        core.drop_piece(self.board, row, col, core.AI_PIECE)
        if core.winning_move(self.board, core.AI_PIECE):
            self.draw_board()
            self.game_over = True
            self.status.config(text='AI wins!')
            messagebox.showinfo('Game Over', 'AI wins!')
            self.animating = False
            return

        self.draw_board()
        self.turn = core.PLAYER
        self.status.config(text='Turn: Player')
        self.animating = False

    def animate_drop(self, col, target_row, piece, on_complete):
        """Animate a disc dropping into column `col` until target_row, then call on_complete()."""
        cx = int(col * SQUARESIZE + SQUARESIZE/2)
        start_y = SQUARESIZE//2
        end_y = int(HEIGHT - (target_row * SQUARESIZE + SQUARESIZE/2))
        disc_radius = SQUARESIZE//2 - 10
        color = '#d72631' if piece == core.PLAYER_PIECE else '#ffd24a'
        dark = '#8b0f14' if piece == core.PLAYER_PIECE else '#c9a92a'

        steps = max(6, int((end_y - start_y) / 10))
        dy = (end_y - start_y) / steps
        delay = max(5, int(self.speed_var.get()))

        # Create disc id
        disc_shadow = self.canvas.create_oval(cx - disc_radius + 6, start_y - disc_radius + 10,
                                              cx + disc_radius + 6, start_y + disc_radius + 10,
                                              fill='#111111', outline='')
        disc_main = self.canvas.create_oval(cx - disc_radius, start_y - disc_radius,
                                           cx + disc_radius, start_y + disc_radius,
                                           fill=dark, outline='')
        disc_high = self.canvas.create_oval(cx - disc_radius + 10, start_y - disc_radius + 6,
                                           cx + disc_radius - 10, start_y + disc_radius - 10,
                                           fill=color, outline='')

        step = 0

        def step_anim():
            nonlocal step
            if step >= steps:
                # finished animation
                self.canvas.delete(disc_shadow)
                self.canvas.delete(disc_main)
                self.canvas.delete(disc_high)
                on_complete()
                return
            # move shapes
            self.canvas.move(disc_shadow, 0, dy)
            self.canvas.move(disc_main, 0, dy)
            self.canvas.move(disc_high, 0, dy)
            step += 1
            self.root.after(delay, step_anim)

        step_anim()


if __name__ == '__main__':
    root = tk.Tk()
    app = Connect4Tk(root, ai_depth=4)
    root.mainloop()
