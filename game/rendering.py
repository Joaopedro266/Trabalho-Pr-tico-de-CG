from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from pygame.locals import *
from PIL import Image
import numpy as np
from math import sin, cos, pi, sqrt
import os
import sys

BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TEXTURE_DIR = os.path.join(BASE_DIR, 'assets', 'textures')

texture_ids = {}

ITEM_START_DEPTH = -15.0 

def load_texture_from_file(filename):
    path = os.path.join(TEXTURE_DIR, filename)
    try:
        img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
        
        if img.mode == 'RGBA':
            img_data = np.array(list(img.getdata()), np.uint8)
            mode = GL_RGBA
        else:
            img = img.convert('RGB')
            img_data = np.array(list(img.getdata()), np.uint8)
            mode = GL_RGB

        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT) 
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
        
        gluBuild2DMipmaps(GL_TEXTURE_2D, mode, img.size[0], img.size[1], mode, GL_UNSIGNED_BYTE, img_data)

        print(f"Textura {filename} carregada com ID: {texture_id}")
        return texture_id

    except FileNotFoundError:
        print(f"ERRO: Textura não encontrada em {path}")
        return 0
    except Exception as e:
        print(f"ERRO ao carregar textura {filename}: {e}")
        return 0

def draw_simple_cube():
    vertices = [
        (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5), (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5),
        (0.5, -0.5, -0.5), (-0.5, -0.5, -0.5), (-0.5, 0.5, -0.5), (0.5, 0.5, -0.5),
        (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5), (-0.5, 0.5, 0.5), (0.5, 0.5, 0.5),
        (0.5, -0.5, 0.5), (-0.5, -0.5, 0.5), (-0.5, -0.5, -0.5), (0.5, -0.5, -0.5),
        (0.5, 0.5, 0.5), (0.5, -0.5, 0.5), (0.5, -0.5, -0.5), (0.5, 0.5, -0.5),
        (-0.5, 0.5, -0.5), (-0.5, -0.5, -0.5), (-0.5, -0.5, 0.5), (-0.5, 0.5, 0.5)
    ]
    normals = [
        (0.0, 0.0, 1.0), (0.0, 0.0, -1.0), 
        (0.0, 1.0, 0.0), (0.0, -1.0, 0.0), 
        (1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)
    ]
    
    glBegin(GL_QUADS)
    for i in range(6):
        glNormal3fv(normals[i])
        for j in range(4):
            glVertex3fv(vertices[i*4 + j])
    glEnd()

def load_textures():
    global texture_ids
    texture_ids['pista'] = load_texture_from_file('pista_grid.png')
    texture_ids['sky'] = load_texture_from_file('skybox_tex.png')
    texture_ids['nota'] = load_texture_from_file('nota_tex.png')
    

def setup_lighting():
    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_COLOR_MATERIAL)
    glEnable(GL_NORMALIZE)
    
    ambient_light = [0.25, 0.2, 0.35, 1.0]
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, ambient_light)
    
    light_position = [5.0, 10.0, 10.0, 0.0] 
    light_diffuse = [0.8, 0.8, 0.9, 1.0]
    
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    
def draw_collector(column_pos):
    glPushMatrix()
    glTranslatef(column_pos, 0.0, 0.0) 
    
    material_shininess = [100.0]
    glMaterialfv(GL_FRONT, GL_SHININESS, material_shininess)
    glMaterialfv(GL_FRONT, GL_EMISSION, [0.1, 0.1, 0.2, 1.0]) 
    
    glColor3f(0.0, 0.5, 1.0) 
    
    glScalef(1.0, 0.1, 0.1) 
    draw_simple_cube()
    
    glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
    popMatrix()

def draw_item(x, z, item_type):
    ITEM_COLORS = [
        (0.0, 0.9, 0.0), 
        (0.9, 0.1, 0.1), 
        (0.95, 0.85, 0.1),
        (0.1, 0.4, 0.95), 
        (0.95, 0.5, 0.05) 
    ]
    glPushMatrix()
    glTranslatef(x, 0.02, z)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    tex_id = texture_ids.get('nota', 0)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)

    col_idx = int(x) % 5
    item_color = ITEM_COLORS[col_idx]
    glColor4f(item_color[0], item_color[1], item_color[2], 1.0)
    
    if item_type == 'star' or item_type == 'bonus':
        glow = [min(1.0, c * 1.2) for c in item_color]
        glMaterialfv(GL_FRONT, GL_EMISSION, glow + [1.0])
    else:
        glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])

    R = 0.35
    SEG = 32
    glNormal3f(0.0, 1.0, 0.0)
    glBegin(GL_TRIANGLE_FAN)
    glTexCoord2f(0.5, 0.5)
    glVertex3f(0.0, 0.0, 0.0)
    for i in range(SEG + 1):
        ang = 2.0 * pi * i / SEG
        vx = cos(ang) * R
        vz = sin(ang) * R
        u = 0.5 + 0.5 * cos(ang)
        v = 0.5 + 0.5 * sin(ang)
        glTexCoord2f(u, v)
        glVertex3f(vx, 0.0, vz)
    glEnd()

    glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
    glDisable(GL_TEXTURE_2D)
    glDisable(GL_BLEND)
    glPopMatrix()

def draw_track():
    glPushMatrix()
    
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_ids.get('pista', 0))

    for i in range(5):
        x_pos = i 
        
        glPushMatrix()
        glTranslatef(x_pos, 0.0, 0.0)
        
        glColor3f(1.0, 1.0, 1.0)
        glMaterialfv(GL_FRONT, GL_EMISSION, [0.15, 0.15, 0.25, 1.0]) 
        
        glBegin(GL_QUADS)
        glNormal3f(0.0, 1.0, 0.0)
        glTexCoord2f(0.0, 0.0); glVertex3f(-0.5, 0.0, ITEM_START_DEPTH - 1.0)
        glTexCoord2f(1.0, 0.0); glVertex3f(0.5, 0.0, ITEM_START_DEPTH - 1.0)
        glTexCoord2f(1.0, 1.0); glVertex3f(0.5, 0.0, 1.0)
        glTexCoord2f(0.0, 1.0); glVertex3f(-0.5, 0.0, 1.0)
        
        glEnd()
        
        glPopMatrix()

    glDisable(GL_TEXTURE_2D)
    glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
    glPopMatrix() 

def draw_skybox():
    glPushMatrix()
    
    glDisable(GL_DEPTH_TEST) 
    
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_ids.get('sky', 0))
    
    glColor3f(0.8, 0.2, 0.8)
    glMaterialfv(GL_FRONT, GL_EMISSION, [0.2, 0.05, 0.3, 1.0]) 
    
    SIZE = 100.0 
    
    glBegin(GL_QUADS)
    glNormal3f(0.0, 0.0, 1.0)
    glTexCoord2f(0.0, 0.0); glVertex3f(-SIZE, -SIZE, -SIZE)
    glTexCoord2f(1.0, 0.0); glVertex3f(SIZE, -SIZE, -SIZE)
    glTexCoord2f(1.0, 1.0); glVertex3f(SIZE, SIZE, -SIZE)
    glTexCoord2f(0.0, 1.0); glVertex3f(-SIZE, SIZE, -SIZE)
    glEnd()

    glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_DEPTH_TEST) 
    glPopMatrix()
    
def draw_scene(game_state):
    
    draw_skybox()
    draw_track() 
    
    try:
        draw_input_buttons(game_state, y_pos=0.08, z_pos=0.0)
    except Exception:
        pass
    
    draw_neon_lines()

    for item in game_state.falling_items:
        draw_item(item['x'], item['z'], item['type'])
    
    for effect in game_state.hit_effects:
        alpha = effect['time_remaining'] / 0.3
        draw_hit_effect(effect['x'], effect['z'], alpha)
        
def handle_camera_movement(key, camera_params):
    if key == K_UP:
        camera_params['angle_x'] -= 5
    if key == K_DOWN:
        camera_params['angle_x'] += 5
    if key == K_q: 
        camera_params['angle_y'] -= 5
    if key == K_e: 
        camera_params['angle_y'] += 5
        
    if key == K_KP_PLUS or key == K_PLUS: 
        camera_params['zoom'] = min(-1.0, camera_params['zoom'] + 0.5)
    if key == K_KP_MINUS or key == K_MINUS:
        camera_params['zoom'] = max(-30.0, camera_params['zoom'] - 0.5)

def draw_neon_lines():
    glDisable(GL_LIGHTING)
    glColor3f(0.0, 1.0, 1.0)
    glLineWidth(2.0)
    
    for i in range(1, 5):
        x_pos = i - 0.5
        glBegin(GL_LINES)
        glVertex3f(x_pos, 0.001, ITEM_START_DEPTH - 1.0)
        glVertex3f(x_pos, 0.001, 1.0)
        glEnd()
    
    glLineWidth(1.0)
    glEnable(GL_LIGHTING)

def draw_hit_effect(x, z, alpha):
    glDisable(GL_LIGHTING)
    glPushMatrix()
    glTranslatef(x, 0.05, z)
    
    radius = 0.3 + (1.0 - alpha) * 0.5
    glow_color = [1.0, 1.0, 0.0, alpha]
    glColor4f(*glow_color)
    
    glBegin(GL_LINE_LOOP)
    for i in range(32):
        angle = 2.0 * pi * i / 32
        x_pos = cos(angle) * radius
        z_pos = sin(angle) * radius
        glVertex3f(x_pos, 0.0, z_pos)
    glEnd()
    
    glPopMatrix()
    glEnable(GL_LIGHTING)

def draw_input_buttons(game_state, y_pos=0.0, z_pos=0.0):
    BUTTON_COLORS = [
        (0.0, 0.9, 0.0),
        (0.9, 0.1, 0.1),
        (0.95, 0.85, 0.1),
        (0.1, 0.4, 0.95),
        (0.95, 0.5, 0.05)
    ]
    PRESSED_SCALE = 1.3

    for i in range(5):
        glPushMatrix()
        glTranslatef(i, y_pos, z_pos)

        pressed_time = 0.0
        try:
            pressed_time = game_state.pressed_buttons.get(i, 0.0)
        except Exception:
            pressed_time = 0.0

        col_rgb = BUTTON_COLORS[i]

        if pressed_time > 0.0:
            r = 0.5 * PRESSED_SCALE
            glow = [min(1.0, c * 3.5) for c in col_rgb] + [1.0]
            glMaterialfv(GL_FRONT, GL_EMISSION, glow)
            glColor4f(col_rgb[0], col_rgb[1], col_rgb[2], 1.0)
        else:
            r = 0.45
            base_glow = [c * 0.5 for c in col_rgb] + [1.0]
            glMaterialfv(GL_FRONT, GL_EMISSION, base_glow)
            glColor4f(col_rgb[0] * 0.6 + 0.2, col_rgb[1] * 0.6 + 0.2, col_rgb[2] * 0.6 + 0.2, 1.0)

        SEG = 36
        glNormal3f(0.0, 1.0, 0.0)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0.0, 0.0, 0.0)
        for j in range(SEG + 1):
            a = 2.0 * pi * j / SEG
            vx = cos(a) * r
            vz = sin(a) * r
            glVertex3f(vx, 0.0, vz)
        glEnd()

        glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
        glPopMatrix()