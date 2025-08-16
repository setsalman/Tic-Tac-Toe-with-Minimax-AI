import sys   # specifically for sys.exit
import pygame
import numpy as np

pygame.init()

WHITE = (255, 255, 255)
GREY  = (180, 180, 180)
RED   = (255,   0,   0)
GREEN = (  0, 255,   0)
BLACK = (  0,   0,   0)

WIDTH = 300
HEIGHT = 300
LINE_WIDTH = 5
BOARD_ROWS = 3
BOARD_COLUMNS = 3
SQUARE_SIZE = WIDTH // BOARD_COLUMNS
CIRCLE_RADIUS = SQUARE_SIZE // 3
CIRCLE_WIDTH = 15
CROSS_WIDTH = 15
PADDING = 15  # padding for drawing crosses

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Tic Tac Toe AI')
screen.fill(BLACK)

# "zeros" mean that we are constructing a board from an empty space
board = np.zeros((BOARD_ROWS, BOARD_COLUMNS), dtype = int) 

def draw_lines(color = WHITE): # Grid lines of the board
    for i in range(1, BOARD_ROWS):
        pygame.draw.line(screen, color, (0, SQUARE_SIZE * i), (WIDTH, SQUARE_SIZE * i), LINE_WIDTH)

    for i in range(1, BOARD_COLUMNS):
        pygame.draw.line(screen, color, (SQUARE_SIZE * i, 0), (SQUARE_SIZE * i, HEIGHT), LINE_WIDTH)

def draw_circle(center_x, center_y, color=WHITE):
    pygame.draw.circle(screen, color, (center_x, center_y), CIRCLE_RADIUS, CIRCLE_WIDTH)

def draw_cross(row, col, color = WHITE):
    x1 = col * SQUARE_SIZE + PADDING
    y1 = row * SQUARE_SIZE + PADDING
    x2 = (col + 1) * SQUARE_SIZE - PADDING
    y2 = (row + 1) * SQUARE_SIZE - PADDING
    pygame.draw.line(screen, color, (x1, y1), (x2, y2), CROSS_WIDTH)
    pygame.draw.line(screen, color, (x1, y2), (x2, y1), CROSS_WIDTH)

def draw_figures(color = WHITE):
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLUMNS):
            cx = col * SQUARE_SIZE + SQUARE_SIZE // 2
            cy = row * SQUARE_SIZE + SQUARE_SIZE // 2

            # For the user
            if board[row][col] == 1:
                draw_circle(cx, cy, color)

            # For the computer
            elif board[row][col] == 2:
                draw_cross(row, col, color)

def mark_square(row, col, player):
    board[row][col] = player

def available_square(row, col):
    return board[row][col] == 0

def is_board_full(check_board = None):
    if check_board is None:
        check_board = board
    return not np.any(check_board == 0)

def check_win(player, check_board = None):
    if check_board is None:
        check_board = board

    # Columns
    for col in range(BOARD_COLUMNS):
        if all(check_board[row][col] == player for row in range(BOARD_ROWS)):
            return True
        
    # Rows
    for row in range(BOARD_ROWS):
        if all(check_board[row][col] == player for col in range(BOARD_COLUMNS)):
            return True
        
    # Diagonal \
    if all(check_board[i][i] == player for i in range(BOARD_ROWS)):
        return True
    
    # Diagonal /
    if all(check_board[i][BOARD_ROWS-1-i] == player for i in range(BOARD_ROWS)):
        return True

    return False

def minimax(minimax_board, depth, is_maximizing):
    """Recursive Minimax algorithm to evaluate the best possible move."""

    if check_win(2, minimax_board):   # AI wins
        return float('inf')
    elif check_win(1, minimax_board): # Human wins
        return float('-inf')
    elif is_board_full(minimax_board):
        return 0

    if is_maximizing:  # AI's turn
        best_score = float('-inf')
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLUMNS):
                if minimax_board[row][col] == 0:
                    minimax_board[row][col] = 2
                    score = minimax(minimax_board, depth + 1, False)
                    minimax_board[row][col] = 0
                    best_score = max(best_score, score)
        return best_score
    
    else:  # Human's turn
        best_score = float('inf')
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLUMNS):
                if minimax_board[row][col] == 0:
                    minimax_board[row][col] = 1
                    score = minimax(minimax_board, depth + 1, True)
                    minimax_board[row][col] = 0
                    best_score = min(best_score, score)
        return best_score

def best_move():
    best_score = float('-inf')
    move = (-1, -1)

    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLUMNS):
            if board[row][col] == 0:
                board[row][col] = 2
                score = minimax(board, 0, False)
                board[row][col] = 0
                if score > best_score:
                    best_score = score
                    move = (row, col)

    if move != (-1, -1):
        mark_square(move[0], move[1], 2)
        return True
    
    return False

def restart_game():

    screen.fill(BLACK)
    draw_lines()
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLUMNS):
            board[row][col] = 0

def draw_result(player):
    if player == 1:
        screen.fill(BLACK)
        draw_lines(GREEN)
        draw_figures(GREEN)

    elif player == 2:
        screen.fill(BLACK)
        draw_lines(RED)
        draw_figures(RED)

    else:  
        screen.fill(BLACK)
        draw_lines(GREY)
        draw_figures(GREY)

def main():
    draw_lines()
    player = 1
    game_over = False
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                mouseX = event.pos[0] // SQUARE_SIZE  # column
                mouseY = event.pos[1] // SQUARE_SIZE  # row

                if available_square(mouseY, mouseX):
                    mark_square(mouseY, mouseX, player)
                    if check_win(player):
                        game_over = True
                    else:
                        player = 2  # AI’s turn
                        if best_move():
                            if check_win(2):
                                game_over = True
                            else:
                                player = 1

                    if not game_over and is_board_full():
                        game_over = True

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    restart_game()
                    game_over = False
                    player = 1

        # Drawing
        if not game_over:
            screen.fill(BLACK)
            draw_lines()
            draw_figures()
        else:
            if check_win(1):
                draw_result(1)
            elif check_win(2):
                draw_result(2)
            else:
                draw_result(0)  # Draw

        pygame.display.update()
        clock.tick(60)


if __name__ == "__main__":
    main()


