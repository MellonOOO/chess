import copy
from fubctions import *
import pygame

pygame.init()
# высота и ширина отображаемого окна
WIDTH, HEIGHT = 640, 640
# размеры клетки
SQ_SIZE = WIDTH // 8
# назначение экрана
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# цвета
LIGHT_SQ = (240, 217, 181)
DARK_SQ = (181, 136, 99)
HIGHLIGHT = (186, 202, 68)
CHECK_COLOR = (220, 53, 69)
MOVE_DOT_COLOR = (100, 111, 64)

# словарь превращающий буквенное обозначение фигур в полноценные фигуры
SYMBOLS = {
	"wP": "♙",
	"wR": "♖",
	"wN": "♘",
	"wB": "♗",
	"wQ": "♕",
	"wK": "♔",
	"bP": "♟",
	"bR": "♜",
	"bN": "♞",
	"bB": "♝",
	"bQ": "♛",
	"bK": "♚",
}
# изменение размера отображаемых символов
font = pygame.font.SysFont("segoeuisymbol, dejavusans, arial", int(SQ_SIZE * 0.75))
end_font = pygame.font.SysFont("arial", 32, bold=True)
sub_font = pygame.font.SysFont("arial", 20)

# стартовая доска
INITIAL_BOARD = [
	["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
	["bP"] * 8,
	[""] * 8,
	[""] * 8,
	[""] * 8,
	[""] * 8,
	["wP"] * 8,
	["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],
]

# меняет заголовок на текущий ход и другое
def update_caption(board, turn, game_status, prefix=""):
	turn_name = "белых" if turn == "w" else "черных"
	controls = "[S-сохр | L-загр | R-новая]"
	if game_status == "checkmate":
		winner = "Белые" if turn == "b" else "Черные"
		text = f"МАТ! Победили {winner} {controls}"
	elif game_status == "stalemate":
		text = f"ПАТ! Ничья {controls}"
	elif is_in_check(board, turn):
		text = f"ШАХ! Ход {turn_name} {controls}"
	else:
		text = f"Ход {turn_name} {controls}"

	pygame.display.set_caption(f"{prefix}{text}")

# сброс
def reset_game():
	new_board = copy.deepcopy(INITIAL_BOARD)
	update_caption(new_board, "w", "playing")
	return new_board, None, [], "w", "playing"

# обнуляет все переменные
board, selected, valid_moves, turn, game_status = reset_game()
running = True

# сама игра
while running:
# проверка всех возможных действий (выход из игры, нажатие на финуру, нажатие на клетку, кароч - нажатие на любую клавишу или объект с которы можно взаимодействовать)
	for event in pygame.event.get():
# проверка закрытия окна
		if event.type == pygame.QUIT:
			if game_status == "playing":
				save_game(board, turn)
			running = False
# нажатие клавиши
		elif event.type == pygame.KEYDOWN:
			if event.key == pygame.K_r:
				board, selected, valid_moves, turn, game_status = reset_game()
			elif event.key == pygame.K_s:
				save_game(board, turn)
				update_caption(board, turn, game_status, prefix="[Сохранено!] ")
			elif event.key == pygame.K_l:
				loaded = load_game()
				if loaded:
					board, turn = loaded
					selected = None
					valid_moves = []
					game_status = get_game_status(board, turn)
					update_caption(board, turn, game_status, prefix="[Загружено!] ")
				else:
					update_caption(board, turn, game_status, prefix="[Нет сохранения] ")
# нажатие мышки
		elif event.type == pygame.MOUSEBUTTONDOWN and game_status == "playing":
			c, r = event.pos[0] // SQ_SIZE, event.pos[1] // SQ_SIZE
			if selected:
				r1, c1 = selected
				if (r, c) in valid_moves:
					board[r][c] = board[r1][c1]
					board[r1][c1] = ""
					if board[r][c] == "wP" and r == 0:
						board[r][c] = "wQ"
					if board[r][c] == "bP" and r == 7:
						board[r][c] = "bQ"
					turn = "b" if turn == "w" else "w"
					selected = None
					valid_moves = []
					game_status = get_game_status(board, turn)
					update_caption(board, turn, game_status)
				elif board[r][c] and board[r][c][0] == turn:
					selected = (r, c)
					valid_moves = get_valid_moves(board, r, c, turn)
				else:
					selected = None
					valid_moves = []
			elif board[r][c] and board[r][c][0] == turn:
				selected = (r, c)
				valid_moves = get_valid_moves(board, r, c, turn)
	checked_king_pos = find_king(board, turn) if is_in_check(board, turn) else None
# отрисовка
	for r in range(8):
		for c in range(8):
			color = LIGHT_SQ if (r + c) % 2 == 0 else DARK_SQ
			if (r, c) == checked_king_pos:
				color = CHECK_COLOR
			elif selected == (r, c):
				color = HIGHLIGHT
			pygame.draw.rect(screen, color, (c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

			if board[r][c]:
				p = board[r][c]
				txt_color = (255, 255, 255) if p[0] == "w" else (20, 20, 20)
				text = font.render(SYMBOLS[p], True, txt_color)
				rect = text.get_rect(center=(c * SQ_SIZE + SQ_SIZE // 2, r * SQ_SIZE + SQ_SIZE // 2))
				if p[0] == "w":
					shadow = font.render(SYMBOLS[p], True, (0, 0, 0))
					screen.blit(shadow, rect.move(2, 2))
				screen.blit(text, rect)

			if (r, c) in valid_moves and game_status == "playing":
				center = (c * SQ_SIZE + SQ_SIZE // 2, r * SQ_SIZE + SQ_SIZE // 2)
				if board[r][c] == "":
					pygame.draw.circle(screen, MOVE_DOT_COLOR, center, SQ_SIZE // 6)
				else:
					pygame.draw.circle(screen, MOVE_DOT_COLOR, center, SQ_SIZE // 2 - 4, 4)

	if game_status != "playing":
		overlay = pygame.Surface((WIDTH, 100))
		overlay.set_alpha(215)
		overlay.fill((30, 30, 30))
		screen.blit(overlay, (0, HEIGHT // 2 - 50))
# проверка победы и выведение победителя на экран
		if game_status == "checkmate":
			winner = "Белые победили!" if turn == "b" else "Черные победили!"
			msg = f"МАТ! {winner}"
		else:
			msg = "ПАТ! Ничья"
		end_text = end_font.render(msg, True, (255, 215, 0))
		end_rect = end_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 15))
		screen.blit(end_text, end_rect)
		hint_text = sub_font.render(
			"R — новая игра | L — загрузить сохранение", True, (220, 220, 220)
		)
		hint_rect = hint_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 22))
		screen.blit(hint_text, hint_rect)

	pygame.display.flip()

pygame.quit()