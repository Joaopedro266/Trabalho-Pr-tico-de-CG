import numpy as np

GRID_COLS = 5
COLLECTOR_SIZE = 1.0
ITEM_SPEED = 5.0
ITEM_START_DEPTH = -15.0

class GameState:
    
    def __init__(self, all_events, game_mode='arcade'):
        self.score = 0
        self.game_mode = game_mode
        self.lives = 10 if game_mode == 'vida' else 9999
        self.combo_count = 0 
        self.score_multiplier = 1 
        self.collector_pos = GRID_COLS // 2
        self.falling_items = [] 
        self.is_running = False
        self.all_events = all_events
        self.next_event_index = 0
        self.pressed_buttons = {i: 0.0 for i in range(GRID_COLS)}
        self.hit_effects = []

    def move_collector(self, direction):
        new_pos = self.collector_pos + direction
        if 0 <= new_pos < GRID_COLS:
            self.collector_pos = new_pos

    def attempt_collect(self, column):
        collected_items = []

        for i, item in enumerate(self.falling_items):
            if item['x'] == column and -0.8 <= item['z'] < 0.8:
                collected_items.append(i)

                if item['type'] == 'star' or item['type'] == 'bonus':
                    points_base = 10
                    self.combo_count += 1

                    if self.combo_count >= 5 and self.combo_count % 5 == 0:
                        self.score_multiplier = min(self.score_multiplier * 2, 64)

                    self.score += points_base * self.score_multiplier
                    self.hit_effects.append({
                        'x': column,
                        'z': item['z'],
                        'time_remaining': 0.3
                    })

        for index in sorted(collected_items, reverse=True):
            self.falling_items.pop(index)

    def generate_items_from_json(self, current_time):
        time_to_fall = abs(ITEM_START_DEPTH) / ITEM_SPEED
        
        while self.next_event_index < len(self.all_events):
            event = self.all_events[self.next_event_index]
            event_time = event['time']
            
            if current_time >= event_time - time_to_fall:
                new_item = {
                    'x': event['column'],
                    'y': 0.0, 
                    'z': ITEM_START_DEPTH, 
                    'type': event['type']
                }
                self.falling_items.append(new_item)
                self.next_event_index += 1
            else:
                break 

    def update_falling_items(self, dt):
        new_items = []
        for item in self.falling_items:
            item['z'] += ITEM_SPEED * dt

            if item['z'] > 0.8:
                if self.game_mode == 'vida':
                    self.lives -= 1
                self.combo_count = 0
                self.score_multiplier = 1
            else:
                new_items.append(item)

        self.falling_items = new_items
        for k in list(self.pressed_buttons.keys()):
            if self.pressed_buttons[k] > 0.0:
                self.pressed_buttons[k] = max(0.0, self.pressed_buttons[k] - dt)
        
        new_effects = []
        for e in self.hit_effects:
            e['time_remaining'] = max(0.0, e['time_remaining'] - dt)
            if e['time_remaining'] > 0.0:
                new_effects.append(e)
        self.hit_effects = new_effects

def check_collisions(game_state):
    return

def handle_game_over(game_state):
    if game_state.game_mode == 'vida' and game_state.lives <= 0:
        print(f"GAME OVER: Vidas zeradas! Pontuação: {game_state.score}")
        game_state.is_running = False
        return True
    
    if game_state.next_event_index >= len(game_state.all_events) and not game_state.falling_items:
        print(f"FIM DE JOGO: Música encerrada! Pontuação final: {game_state.score}")
        game_state.is_running = False
        return True

    return False