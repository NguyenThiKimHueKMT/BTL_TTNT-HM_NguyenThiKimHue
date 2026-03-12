import pygame
import chess
from AIEngine import get_ai_move
import os
import wave
import struct
import math

BOARD_SIZE = 640
PANEL_WIDTH = 160
WIDTH = BOARD_SIZE + PANEL_WIDTH
HEIGHT = BOARD_SIZE
SQ_SIZE = BOARD_SIZE // 8

LIGHT = (240,217,181)
DARK = (181,136,99)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CỜ VUA – NGUYỄN THỊ KIM HUỆ")

clock = pygame.time.Clock()
board = chess.Board()

# --- SOUND SETUP ---
# ensure mixer is initialized
try:
    pygame.mixer.init()
except Exception:
    pass

SOUNDS_DIR = 'sounds'
os.makedirs(SOUNDS_DIR, exist_ok=True)

def _generate_tone(path, freq, duration=0.12, volume=0.5, samp_rate=44100):
    n_samples = int(samp_rate * duration)
    frames = bytearray()
    for i in range(n_samples):
        t = i / samp_rate
        val = int(volume * 32767.0 * math.sin(2 * math.pi * freq * t))
        frames += struct.pack('<h', val)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(samp_rate)
        wf.writeframes(frames)

# simple chord for win
def _generate_chord(path, freqs, duration=0.25, volume=0.4, samp_rate=44100):
    n_samples = int(samp_rate * duration)
    frames = bytearray()
    for i in range(n_samples):
        t = i / samp_rate
        valf = 0.0
        for fq in freqs:
            valf += math.sin(2 * math.pi * fq * t)
        valf = valf / len(freqs)
        val = int(volume * 32767.0 * valf)
        frames += struct.pack('<h', val)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(samp_rate)
        wf.writeframes(frames)

# generate sounds if missing 
if not os.path.exists(os.path.join(SOUNDS_DIR, 'move.wav')):
    _generate_tone(os.path.join(SOUNDS_DIR, 'move.wav'), 800, 0.06, 0.3)
if not os.path.exists(os.path.join(SOUNDS_DIR, 'capture.wav')):
    _generate_tone(os.path.join(SOUNDS_DIR, 'capture.wav'), 420, 0.10, 0.45)
if not os.path.exists(os.path.join(SOUNDS_DIR, 'click.wav')):
    _generate_tone(os.path.join(SOUNDS_DIR, 'click.wav'), 1000, 0.04, 0.25)
if not os.path.exists(os.path.join(SOUNDS_DIR, 'pick.wav')):
    _generate_tone(os.path.join(SOUNDS_DIR, 'pick.wav'), 600, 0.05, 0.35)
if not os.path.exists(os.path.join(SOUNDS_DIR, 'win.wav')):
    _generate_chord(os.path.join(SOUNDS_DIR, 'win.wav'), [880, 1320], 0.25, 0.5)

# load sounds (fallback to None)
try:
    move_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, 'move.wav'))
    capture_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, 'capture.wav'))
    click_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, 'click.wav'))
    pick_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, 'pick.wav'))
    win_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, 'win.wav'))
    move_sound.set_volume(0.3)
    capture_sound.set_volume(0.45)
    click_sound.set_volume(0.25)
    pick_sound.set_volume(0.35)
    win_sound.set_volume(0.6)
except Exception:
    move_sound = capture_sound = click_sound = pick_sound = win_sound = None

# LOAD ẢNH
pieces = {}
for p in ["p","r","n","b","q","k","P","R","N","B","Q","K"]:
    # filenames in `hinhanh/` use color prefix: e.g. 'wp.png' or 'bp.png'
    color = 'w' if p.isupper() else 'b'
    pieces[p] = pygame.transform.scale(
        pygame.image.load(f"hinhanh/{color}{p.lower()}.png"),
        (SQ_SIZE, SQ_SIZE)
    )

selected = None
moves = []

game_over = False
result_text = None
fade_alpha = 0
FADE_SPEED = 6
result_font = pygame.font.SysFont('Segoe UI', 32, bold=True)

# SIDE PANEL
font = pygame.font.SysFont('Segoe UI', 22)
header_font = pygame.font.SysFont('Segoe UI', 26, bold=True)
PANEL_PADDING = 20
BTN_WIDTH = PANEL_WIDTH - 2*PANEL_PADDING
BTN_HEIGHT = 48
BTN_SPACING = 15
btn_play = pygame.Rect(BOARD_SIZE + PANEL_PADDING, PANEL_PADDING + 60, BTN_WIDTH, BTN_HEIGHT)
btn_exit = pygame.Rect(BOARD_SIZE + PANEL_PADDING, PANEL_PADDING + 60 + BTN_HEIGHT + BTN_SPACING, BTN_WIDTH, BTN_HEIGHT)
panel_rect = pygame.Rect(BOARD_SIZE, 0, PANEL_WIDTH, HEIGHT)

def draw_board():
    for r in range(8):
        for c in range(8):
            color = LIGHT if (r+c)%2==0 else DARK
            pygame.draw.rect(screen, color,
                (c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

def draw_highlights():
    # highlight selected square and possible moves
    if selected is None or not moves:
        return
    # selected square highlight
    sel_r = 7 - chess.square_rank(selected)
    sel_c = chess.square_file(selected)
    sel_surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
    sel_surf.fill((255, 255, 0, 80))
    screen.blit(sel_surf, (sel_c*SQ_SIZE, sel_r*SQ_SIZE))

    # moves
    for m in moves:
        dest = m.to_square
        r = 7 - chess.square_rank(dest)
        c = chess.square_file(dest)
        s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
        if board.piece_at(dest):
            # capture - red overlay
            pygame.draw.rect(s, (200, 50, 50, 140), (0,0,SQ_SIZE,SQ_SIZE))
        else:
            # normal move - green dot
            pygame.draw.circle(s, (50, 180, 50, 160), (SQ_SIZE//2, SQ_SIZE//2), SQ_SIZE//5)
        screen.blit(s, (c*SQ_SIZE, r*SQ_SIZE))

def draw_panel():
    # panel background
    pygame.draw.rect(screen, (240,240,240), panel_rect)
    pygame.draw.rect(screen, (0,0,0), panel_rect, 2)
    # header
    header = header_font.render("Menu", True, (0,0,0))
    screen.blit(header, (panel_rect.x + (PANEL_WIDTH - header.get_width())//2, PANEL_PADDING))

    # draw buttons and hover effect
    mouse_pos = pygame.mouse.get_pos()
    bg_play = (180, 230, 180) if btn_play.collidepoint(mouse_pos) else (200, 200, 200)
    bg_exit = (230, 180, 180) if btn_exit.collidepoint(mouse_pos) else (200, 200, 200)
    pygame.draw.rect(screen, bg_play, btn_play)
    pygame.draw.rect(screen, bg_exit, btn_exit)
    pygame.draw.rect(screen, (0,0,0), btn_play, 2)
    pygame.draw.rect(screen, (0,0,0), btn_exit, 2)
    txt1 = font.render("Chơi lại", True, (0,0,0))
    txt2 = font.render("Thoát", True, (0,0,0))
    screen.blit(txt1, (btn_play.x + (BTN_WIDTH - txt1.get_width())//2, btn_play.y + (BTN_HEIGHT - txt1.get_height())//2))
    screen.blit(txt2, (btn_exit.x + (BTN_WIDTH - txt2.get_width())//2, btn_exit.y + (BTN_HEIGHT - txt2.get_height())//2))

def draw_pieces():
    for sq in chess.SQUARES:
        piece = board.piece_at(sq)
        if piece:
            r = 7 - chess.square_rank(sq)
            c = chess.square_file(sq)
            screen.blit(pieces[piece.symbol()], (c*SQ_SIZE, r*SQ_SIZE))

def mouse_to_square(pos):
    x,y = pos
    return chess.square(x//SQ_SIZE, 7 - y//SQ_SIZE)

running = True
while running:
    clock.tick(60)
    draw_board()
    draw_highlights()
    draw_pieces()
    draw_panel()

    # game over fade overlay
    if game_over:
        fade_alpha = min(180, fade_alpha + FADE_SPEED)
        overlay = pygame.Surface((BOARD_SIZE, BOARD_SIZE), pygame.SRCALPHA)
        overlay.fill((0,0,0,fade_alpha))
        screen.blit(overlay, (0,0))
        if result_text:
            txt = result_font.render(result_text, True, (255,255,255))
            screen.blit(txt, ((BOARD_SIZE - txt.get_width())//2, (BOARD_SIZE - txt.get_height())//2))

    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            # Buttons live in the side panel
            if btn_play.collidepoint(pos):
                if click_sound:
                    click_sound.play()
                board = chess.Board()
                selected = None
                moves = []
                game_over = False
                result_text = None
                fade_alpha = 0
                if pygame.mixer.get_init():
                    pygame.mixer.stop()
                continue
            if btn_exit.collidepoint(pos):
                if click_sound:
                    click_sound.play()
                running = False
                break

            # If click is in panel area (but not on a button), ignore it
            if pos[0] >= BOARD_SIZE:
                continue

            # Game board clicks only on player's turn and if game not over
            if board.turn == chess.WHITE and not game_over:
                sq = mouse_to_square(pos)

                if selected is None:
                    if board.piece_at(sq):
                        selected = sq
                        moves = [m for m in board.legal_moves if m.from_square == sq]
                        if pick_sound:
                            pick_sound.play()
                else:
                    move = chess.Move(selected, sq)
                    if move in board.legal_moves:
                        # play sound for player's move
                        try:
                            if board.is_capture(move):
                                if capture_sound: capture_sound.play()
                            else:
                                if move_sound: move_sound.play()
                        except Exception:
                            if move_sound: move_sound.play()

                        board.push(move)

                        # check for game end
                        if board.is_game_over():
                            game_over = True
                            if board.is_checkmate():
                                winner = 'Trắng' if board.turn == chess.BLACK else 'Đen'
                                result_text = f"{winner} thắng!"
                                if win_sound: win_sound.play()
                            else:
                                result_text = "Hòa!"
                                if click_sound: click_sound.play()

                        # ===== MÁY ĐI =====
                        if not game_over:
                            ai = get_ai_move(board)
                            if ai:
                                try:
                                    if board.is_capture(ai):
                                        if capture_sound: capture_sound.play()
                                    else:
                                        if move_sound: move_sound.play()
                                except Exception:
                                    if move_sound: move_sound.play()

                                board.push(ai)

                                if board.is_game_over():
                                    game_over = True
                                    if board.is_checkmate():
                                        winner = 'Trắng' if board.turn == chess.BLACK else 'Đen'
                                        result_text = f"{winner} thắng!"
                                        if win_sound: win_sound.play()
                                    else:
                                        result_text = "Hòa!"
                                        if click_sound: click_sound.play()

                    selected = None
                    moves = []

pygame.quit()

