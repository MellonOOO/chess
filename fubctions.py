import copy
import json
import os



# сохраняет игру
def save_game(board, turn, filename="chess_save.json"):
	data = {"board": board, "turn": turn}
	with open(filename, "w", encoding="utf-8") as file:
		json.dump(data, file, ensure_ascii=False, indent=2)


# загрузка сейва
def load_game(filename="chess_save.json"):
	if not os.path.exists(filename):
		return None
	try:
		with open(filename, "r", encoding="utf-8") as file:
			data = json.load(file)
		board = data.get("board")
		turn = data.get("turn")
		if isinstance(board, list) and len(board) == 8 and turn in ("w", "b"):
			return board, turn
	except Exception:
		pass
	return None

# пусто ли поле
def is_path_clear(board, r1, c1, r2, c2):
# направление
	dr = (r2 > r1) - (r2 < r1)
	dc = (c2 > c1) - (c2 < c1)
	r, c = r1 + dr, c1 + dc
# проверка
	while (r, c) != (r2, c2):
		if board[r][c] != "":
			return False
		r += dr
		c += dc
	return True

# проверка возможности хода
def is_pseudo_valid_move(board, r1, c1, r2, c2, turn):
	piece = board[r1][c1]
	target = board[r2][c2]
# запрет ходить пустой клеткой
	if not piece or piece[0] != turn:
		return False
# запрет на поедание своих
	if target and target[0] == turn:
		return False
	p_type = piece[1]
# расчет пермещения фигуры в 2 плоскосиях
	dr, dc = r2 - r1, c2 - c1
	adr, adc = abs(dr), abs(dc)
# проверка хода взависимости от фигуры
	if p_type == "P":
# пешка ( белые -1, черные 1)
		direction = -1 if turn == "w" else 1
		start_row = 6 if turn == "w" else 1
		if dc == 0 and target == "":
			if dr == direction:
				return True
# ход из стартовой позиции
			if r1 == start_row and dr == 2 * direction and board[r1 + direction][c1] == "":
				return True
		if adc == 1 and dr == direction and target != "":
			return True
		return False
# ладья
	elif p_type == "R":
		return (dr == 0 or dc == 0) and is_path_clear(board, r1, c1, r2, c2)
# слон
	elif p_type == "B":
		return adr == adc and is_path_clear(board, r1, c1, r2, c2)
# ферзь
	elif p_type == "Q":
		return (dr == 0 or dc == 0 or adr == adc) and is_path_clear(board, r1, c1, r2, c2)
# конь
	elif p_type == "N":
		return (adr, adc) in [(1, 2), (2, 1)]
# король
	elif p_type == "K":
		return adr <= 1 and adc <= 1
	return False

# находит координаты нужного короля
def find_king(board, turn):
	king = turn + "K"
	for r in range(8):
		for c in range(8):
			if board[r][c] == king:
				return (r, c)
	return None


# проыерка шаха
def is_in_check(board, turn):
	king_pos = find_king(board, turn)
	if not king_pos:
		return False
	kr, kc = king_pos
	enemy = "b" if turn == "w" else "w"
	for r in range(8):
		for c in range(8):
# проверка угрозы королю
			if board[r][c] and board[r][c][0] == enemy:
				if is_pseudo_valid_move(board, r, c, kr, kc, enemy):
					return True
	return False

# только допустимые ходы, исключая мат
def get_valid_moves(board, r1, c1, turn):
	moves = []
	for r2 in range(8):
		for c2 in range(8):
			if is_pseudo_valid_move(board, r1, c1, r2, c2, turn):
# сщздает копии доски
				temp_board = copy.deepcopy(board)
				temp_board[r2][c2] = temp_board[r1][c1]
				temp_board[r1][c1] = ""
				if not is_in_check(temp_board, turn):
# проверка угрозы королю
					moves.append((r2, c2))
	return moves

# состояние игры
def get_game_status(board, turn):
	has_moves = False
	for r in range(8):
		for c in range(8):
			if board[r][c] and board[r][c][0] == turn:
				if len(get_valid_moves(board, r, c, turn)) > 0:
					has_moves = True
					break
		if has_moves:
			break
	if has_moves:
		return "playing"
	elif is_in_check(board, turn):
		return "checkmate"
	else:
		return "stalemate"