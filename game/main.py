import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import time
import json
import os
import sys

from rendering import setup_lighting, draw_scene, load_textures
from game_logic import GameState, check_collisions, handle_game_over

WINDOW_WIDTH, WINDOW_HEIGHT = 1024, 768
BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GAME_JSON_PATH = os.path.join(BASE_DIR, 'audio_analysis', 'marcacao_musica.json') 
MUSIC_PATH = os.path.join(BASE_DIR, 'assets', 'music', 'musica_eletronica.mp3')

is_paused = True
selected_mode = 'arcade' 
pause_menu_option = 0 
camera_params = {'angle_x': 15, 'angle_y': 0, 'zoom': -4.0, 'y_offset': -1.5} 

def init_opengl():
    glClearColor(0.05, 0.02, 0.15, 1.0) 
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    setup_lighting()
    load_textures() 
    
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, (WINDOW_WIDTH/WINDOW_HEIGHT), 0.1, 150.0) 
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
def draw_text(text, x, y, large=False):
    glDisable(GL_LIGHTING)
    glColor3f(0.0, 1.0, 1.0)
    glWindowPos2d(x, y)
    for char in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
    glEnable(GL_LIGHTING)

def display_menu():
    global selected_mode
    
    glLoadIdentity()
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    glDisable(GL_LIGHTING)
    glColor3f(1.0, 0.2, 0.8) 
    draw_text("    CYBERPUNK BEAT RUNNER", WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 + 140)
    
    glColor3f(0.0, 1.0, 1.0) 
    draw_text("Escolha um modo de jogo:", WINDOW_WIDTH//2 - 130, WINDOW_HEIGHT//2 + 60)
    
    if selected_mode == 'vida':
        glColor3f(1.0, 1.0, 0.0) 
        draw_text(">>> [1] MODO VIDA (10 erros = Game Over) <<<", WINDOW_WIDTH//2 - 220, WINDOW_HEIGHT//2 + 15)
    else:
        glColor3f(0.5, 1.0, 1.0) 
        draw_text("     [1] MODO VIDA (10 erros = Game Over)     ", WINDOW_WIDTH//2 - 220, WINDOW_HEIGHT//2 + 15)
    
    if selected_mode == 'arcade':
        glColor3f(1.0, 1.0, 0.0) 
        draw_text(">>> [2] MODO ARCADE (toca ate o final) <<<", WINDOW_WIDTH//2 - 220, WINDOW_HEIGHT//2 - 20)
    else:
        glColor3f(0.5, 1.0, 1.0) 
        draw_text("     [2] MODO ARCADE (toca ate o final)     ", WINDOW_WIDTH//2 - 220, WINDOW_HEIGHT//2 - 20)
    
    glColor3f(0.0, 1.0, 0.5) 
    draw_text("Use as teclas 1-2-3-4-5 ou clique na tela", WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 70)
    
    glColor3f(1.0, 0.6, 0.0) 
    draw_text(">>>> Pressione ESPACO para iniciar <<<<", WINDOW_WIDTH//2 - 190, WINDOW_HEIGHT//2 - 110)
    
    glEnable(GL_LIGHTING)
    pygame.display.flip()

def display_pause_menu():
    global pause_menu_option
    
    glLoadIdentity()
    
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.7)
    glBegin(GL_QUADS)
    glVertex3f(-10, -10, -1)
    glVertex3f(10, -10, -1)
    glVertex3f(10, 10, -1)
    glVertex3f(-10, 10, -1)
    glEnd()
    glDisable(GL_BLEND)
    
    glColor3f(1.0, 0.2, 0.8) 
    draw_text("JOGO PAUSADO", WINDOW_WIDTH//2 - 70, WINDOW_HEIGHT//2 + 80)
    
    glColor3f(0.0, 1.0, 1.0) 
    draw_text("=" * 40, WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 + 50)
    
    if pause_menu_option == 0:
        glColor3f(1.0, 1.0, 0.0) 
        draw_text(">>> [1] Voltar para o Menu <<<", WINDOW_WIDTH//2 - 150, WINDOW_HEIGHT//2 + 10)
    else:
        glColor3f(0.5, 1.0, 1.0) 
        draw_text("     [1] Voltar para o Menu     ", WINDOW_WIDTH//2 - 150, WINDOW_HEIGHT//2 + 10)
    
    if pause_menu_option == 1:
        glColor3f(1.0, 1.0, 0.0) 
        draw_text(">>> [2] Reiniciar a Partida <<<", WINDOW_WIDTH//2 - 150, WINDOW_HEIGHT//2 - 20)
    else:
        glColor3f(0.5, 1.0, 1.0) 
        draw_text("     [2] Reiniciar a Partida     ", WINDOW_WIDTH//2 - 150, WINDOW_HEIGHT//2 - 20)
    
    glColor3f(0.0, 1.0, 0.5) 
    draw_text("Pressione ESPACO para continuar", WINDOW_WIDTH//2 - 160, WINDOW_HEIGHT//2 - 70)
    
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    pygame.display.flip()

def main():
    global is_paused, camera_params, selected_mode, pause_menu_option
    
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Cyberpunk Beat Runner")
    
    init_opengl()
    
    try:
        with open(GAME_JSON_PATH, 'r') as f:
            all_events = json.load(f)
    except FileNotFoundError:
        print(f"Erro: Arquivo {GAME_JSON_PATH} não encontrado. Execute 'analyze_music.py' primeiro.")
        pygame.quit()
        sys.exit()
    
    all_events_original = all_events.copy()

    game_state = GameState(all_events=all_events, game_mode=selected_mode)
    
    try:
        pygame.mixer.music.load(MUSIC_PATH)
    except pygame.error as e:
        print(f"Erro ao carregar a música: {e}. Verifique se a pasta 'assets/music' existe.")

    clock = pygame.time.Clock()
    music_start_time = None
    paused_time_offset = 0.0
    
    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                
                if is_paused and not game_state.is_running:
                    if event.key == K_1:
                        selected_mode = 'vida'
                    elif event.key == K_2:
                        selected_mode = 'arcade'
                
                if is_paused and game_state.is_running:
                    if event.key == K_1:
                        pause_menu_option = 0
                    elif event.key == K_2:
                        pause_menu_option = 1
                
                if not is_paused:
                    key_to_col = {
                        K_1: 0, K_2: 1, K_3: 2, K_4: 3, K_5: 4,
                        K_KP1: 0, K_KP2: 1, K_KP3: 2, K_KP4: 3, K_KP5: 4
                    }
                    if event.key in key_to_col and game_state.is_running:
                        col = key_to_col[event.key]
                        try:
                            game_state.pressed_buttons[col] = 0.25
                        except Exception:
                            pass
                        game_state.attempt_collect(col)
                
                if event.key == K_SPACE:
                    if not game_state.is_running:
                        all_events = all_events_original.copy()
                        game_state = GameState(all_events=all_events, game_mode=selected_mode)
                        is_paused = False
                        game_state.is_running = True
                        pygame.mixer.music.play()
                        music_start_time = time.time()
                        paused_time_offset = 0.0
                    elif is_paused and game_state.is_running:
                        if pause_menu_option == 0:
                            is_paused = True
                            pygame.mixer.music.stop()
                            game_state.is_running = False
                        elif pause_menu_option == 1:
                            all_events = all_events_original.copy()
                            game_state = GameState(all_events=all_events, game_mode=game_state.game_mode)
                            is_paused = False
                            pygame.mixer.music.play()
                            music_start_time = time.time()
                            paused_time_offset = 0.0
                        else:
                            is_paused = False
                            pygame.mixer.music.unpause()
                            music_start_time = time.time() - paused_time_offset
                    elif not is_paused and game_state.is_running:
                        is_paused = True
                        pygame.mixer.music.pause()
                        paused_time_offset = pygame.mixer.music.get_pos() / 1000.0

            if event.type == pygame.MOUSEBUTTONDOWN:
                if not is_paused and game_state.is_running:
                    mx, my = pygame.mouse.get_pos()
                    zone_width = WINDOW_WIDTH / 5.0
                    col = int(mx // zone_width)
                    col = max(0, min(4, col))
                    try:
                        game_state.pressed_buttons[col] = 0.25
                    except Exception:
                        pass
                    game_state.attempt_collect(col)

        if is_paused:
            if game_state.is_running:
                display_pause_menu()
            else:
                display_menu()
            continue
        
        if music_start_time is not None and game_state.is_running:
            current_game_time = time.time() - music_start_time
        elif pygame.mixer.music.get_busy():
            current_game_time = pygame.mixer.music.get_pos() / 1000.0
        else:
            current_game_time = 0.0
        
        game_state.generate_items_from_json(current_game_time)
        game_state.update_falling_items(dt)
        check_collisions(game_state) 
        
        if handle_game_over(game_state): 
            is_paused = True
            pygame.mixer.music.stop()
            continue

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        glTranslatef(0.0, camera_params['y_offset'], camera_params['zoom'])
        glRotatef(camera_params['angle_x'], 1, 0, 0)
        glRotatef(camera_params['angle_y'], 0, 1, 0)
        glTranslatef(-2.0, 0.0, 0.0) 

        draw_scene(game_state) 

        glDisable(GL_LIGHTING)
        glColor3f(0.0, 1.0, 1.0)
        draw_text(f"PONTOS: {game_state.score}", 30, WINDOW_HEIGHT - 30)
        glColor3f(0.5, 1.0, 0.5)
        draw_text(f"COMBO: {game_state.combo_count}", 30, WINDOW_HEIGHT - 60)
        
        if game_state.game_mode == 'vida':
            glColor3f(1.0, 0.0, 0.0) 
            draw_text(f"VIDAS: {game_state.lives}", 30, WINDOW_HEIGHT - 90)
        glEnable(GL_LIGHTING)
        
        glDisable(GL_LIGHTING)
        glColor3f(1.0, 0.8, 0.0) 
        draw_text(f"MULT: {game_state.score_multiplier}X", WINDOW_WIDTH - 180, WINDOW_HEIGHT - 30)
        glColor3f(1.0, 0.2, 0.8) 
        modo_str = "VIDA" if game_state.game_mode == 'vida' else "ARCADE"
        draw_text(f"Modo: {modo_str}", WINDOW_WIDTH - 200, WINDOW_HEIGHT - 60)
        glEnable(GL_LIGHTING)
        
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    glutInit(sys.argv) 
    main()