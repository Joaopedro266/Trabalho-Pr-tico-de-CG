import librosa
import numpy as np
import json
import os

MUSIC_FILE = "musica_eletronica.mp3"
OUTPUT_JSON = "marcacao_musica.json"
NUM_COLUMNS = 5 # Mantido para compatibilidade com o jogo

# Heurísticas para controlar densidade e mapeamento
MIN_BEAT_INTERVAL = 0.12  # ignora batidas muito juntas (s)
MAX_EVENTS_PER_SEC = 3    # cap de eventos por janela de 1s
ONSET_BONUS_PROB = 0.08   # probabilidade para onsets virarem 'bonus'

def analyze_music(music_path):
    print(f"Carregando e analisando: {music_path}...")
    try:
        # Carrega o áudio
        y, sr = librosa.load(music_path)
    except Exception as e:
        print(f"Erro ao carregar o arquivo de áudio: {e}")
        return []

    # Detecção de Batidas (Beats) - Gerar eventos principais ('star')
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    print(f"BPM detectado: {tempo:.2f}")

    # Remover batidas muito próximas para reduzir densidade
    filtered_beats = []
    last_t = -999.0
    for t in beat_times:
        if t - last_t >= MIN_BEAT_INTERVAL:
            filtered_beats.append(t)
            last_t = t

    # Ajuste por BPM: se a música for muito rápida, amostramos menos batidas
    if tempo > 160:
        downsample = int(np.ceil(tempo / 120.0))
    else:
        downsample = 1

    sampled_beats = filtered_beats[::downsample]

    # Detecção de onsets para eventos bônus, com filtragem de proximidade
    onset_frames = librosa.onset.onset_detect(y=y, sr=sr, units='frames', backtrack=False)
    onset_times = librosa.frames_to_time(onset_frames, sr=sr)

    # Exclui onsets que estão muito próximos a um beat (evita duplicidade)
    onset_filtered = []
    for ot in onset_times:
        nearest_beat = min(filtered_beats, key=lambda b: abs(b - ot)) if filtered_beats else None
        if nearest_beat is None or abs(nearest_beat - ot) > 0.18:
            onset_filtered.append(ot)

    game_events = []

    # Distribuição inicial de colunas: rotativa (gira entre colunas) mas
    # com pequenas variações para evitar padrões monótonos.
    col_idx = 0
    for t in sampled_beats:
        coluna = col_idx % NUM_COLUMNS
        # pequeno jitter aleatório para variar colunas (mas não aleatório demais)
        if np.random.rand() < 0.12:
            coluna = (coluna + 1) % NUM_COLUMNS

        game_events.append({"time": float(t), "column": int(coluna), "type": "star"})
        col_idx += 1

    # Adiciona alguns onsets como bônus, com baixa probabilidade
    for t in onset_filtered:
        if np.random.rand() < ONSET_BONUS_PROB:
            coluna = np.random.randint(0, NUM_COLUMNS)
            game_events.append({"time": float(t), "column": int(coluna), "type": "bonus"})

    # Ordena e aplica um cap de eventos por janela de 1s para evitar excesso
    game_events.sort(key=lambda x: x['time'])
    capped_events = []
    window_start = None
    window_count = 0
    for ev in game_events:
        t = ev['time']
        if window_start is None or t - window_start >= 1.0:
            window_start = t
            window_count = 0

        if window_count < MAX_EVENTS_PER_SEC:
            capped_events.append(ev)
            window_count += 1
        else:
            # pula evento para reduzir densidade
            continue

    print(f"Total de eventos de nota gerados: {len(capped_events)}")
    return capped_events

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    music_path = os.path.join(current_dir, MUSIC_FILE)
    
    events = analyze_music(music_path)
    
    if events:
        output_path = os.path.join(current_dir, OUTPUT_JSON)

        with open(output_path, "w") as f:
            json.dump(events, f, indent=2)
        print(f"Marcações salvas em: {output_path}")