import chess
import random

def get_ai_move(board):
    """
    Nhận bàn cờ hiện tại từ giao diện
    Trả về 1 nước đi hợp lệ cho máy
    """
    if board.is_game_over():
        return None

    legal_moves = list(board.legal_moves)
    if not legal_moves:
        return None

    return random.choice(legal_moves)
