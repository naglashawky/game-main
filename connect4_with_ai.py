import random
import pygame
import sys
import math
import game_core as core

BLUE = (0,0,255)
BLACK = (0,0,0)
RED = (255,0,0)
YELLOW = (255,255,0)

# Note: board & game logic live in `game_core` (imported as `core`).
# This file keeps only the Pygame UI and uses the pure functions from core.

# Local aliases for constants and functions from core for convenience
COLUMN_COUNT = core.COLUMN_COUNT
ROW_COUNT = core.ROW_COUNT
PLAYER = core.PLAYER
AI = core.AI
PLAYER_PIECE = core.PLAYER_PIECE
AI_PIECE = core.AI_PIECE
EMPTY = core.EMPTY
WINDOW_LENGTH = core.WINDOW_LENGTH

create_board = core.create_board
drop_piece = core.drop_piece
is_valid_location = core.is_valid_location
get_next_open_row = core.get_next_open_row
print_board = core.print_board
winning_move = core.winning_move
minimax = core.minimax
get_valid_locations = core.get_valid_locations
pick_best_move = core.pick_best_move

def draw_board(board):
	# Ensure pygame screen and layout variables are initialized before drawing.
	required = ('screen', 'SQUARESIZE', 'RADIUS', 'height')
	for name in required:
		if name not in globals():
			# If display not initialized yet, skip drawing safely.
			return

	for c in range(COLUMN_COUNT):
		for r in range(ROW_COUNT):
			pygame.draw.rect(screen, BLUE, (c*SQUARESIZE, r*SQUARESIZE+SQUARESIZE, SQUARESIZE, SQUARESIZE))
			pygame.draw.circle(screen, BLACK, (int(c*SQUARESIZE+SQUARESIZE/2), int(r*SQUARESIZE+SQUARESIZE+SQUARESIZE/2)), RADIUS)
    
	for c in range(COLUMN_COUNT):
		for r in range(ROW_COUNT):        
			if board[r][c] == PLAYER_PIECE:
				pygame.draw.circle(screen, RED, (int(c*SQUARESIZE+SQUARESIZE/2), height-int(r*SQUARESIZE+SQUARESIZE/2)), RADIUS)
			elif board[r][c] == AI_PIECE: 
				pygame.draw.circle(screen, YELLOW, (int(c*SQUARESIZE+SQUARESIZE/2), height-int(r*SQUARESIZE+SQUARESIZE/2)), RADIUS)
	pygame.display.update()

def main():
	board = create_board()
	# don't print board on import; only when run as script
	print_board(board)
	game_over = False

	pygame.init()

	SQUARESIZE = 100
	width = COLUMN_COUNT * SQUARESIZE
	height = (ROW_COUNT+1) * SQUARESIZE
	size = (width, height)
	RADIUS = int(SQUARESIZE/2 - 5)

	# expose these in globals so draw_board can reference them
	globals()['SQUARESIZE'] = SQUARESIZE
	globals()['width'] = width
	globals()['height'] = height
	globals()['size'] = size
	globals()['RADIUS'] = RADIUS

	globals()['screen'] = pygame.display.set_mode(size)
	draw_board(board)
	pygame.display.update()

	myfont = pygame.font.SysFont("monospace", 75)

	turn = random.randint(PLAYER, AI)

	while not game_over:

		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				sys.exit()

			if event.type == pygame.MOUSEMOTION:
				pygame.draw.rect(screen, BLACK, (0,0, width, SQUARESIZE))
				posx = event.pos[0]
				if turn == PLAYER:
					pygame.draw.circle(screen, RED, (posx, int(SQUARESIZE/2)), RADIUS)

			pygame.display.update()

			if event.type == pygame.MOUSEBUTTONDOWN:
				pygame.draw.rect(screen, BLACK, (0,0, width, SQUARESIZE))
				# Ask for Player 1 Input
				if turn == PLAYER:
					posx = event.pos[0]
					col = int(math.floor(posx/SQUARESIZE))

					if is_valid_location(board, col):
						row = get_next_open_row(board, col)
						drop_piece(board, row, col, PLAYER_PIECE)

						if winning_move(board, PLAYER_PIECE):
							label = myfont.render("Player 1 wins!!", 1, RED)
							screen.blit(label, (40,10))
							game_over = True

						turn += 1
						turn = turn % 2

						print_board(board)
						draw_board(board)


		# Ask for Player 2 Input
		if turn == AI and not game_over:

			col, minimax_score = minimax(board, 5, -math.inf, math.inf, True)

			if is_valid_location(board, col):
				row = get_next_open_row(board, col)
				drop_piece(board, row, col, AI_PIECE)

				if winning_move(board, AI_PIECE):
					label = myfont.render("Player 2 wins!!", 1, YELLOW)
					screen.blit(label, (40,10))
					game_over = True

				print_board(board)
				draw_board(board)

				turn += 1
				turn = turn % 2

	if game_over:
		pygame.time.wait(3000)


if __name__ == '__main__':
	main()