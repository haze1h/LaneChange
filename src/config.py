# src/config.py

WIDTH, HEIGHT = 600, 800
FPS = 60

LANES = 3
LANE_WIDTH = WIDTH // LANES

# Car
CAR_W, CAR_H = 50, 80
CAR_Y = HEIGHT - 120  # fixed y

# Obstacles
OB_W, OB_H = 50, 80
OB_SPEED = 6
SPAWN_PROB = 0.03          # per lane per frame
MIN_SPAWN_GAP = 140        # min vertical gap to last obstacle in same lane

# State discretization (pixels)
BUCKET_SAFE = 200
BUCKET_MED = 120
BUCKET_DANGER = 60
CRASH_DIST = 45
SAFE_LANE_CHANGE_DIST = 90

# Rewards (most stable)
REWARD_ALIVE = 1
REWARD_CRASH = -100
REWARD_INVALID = -5

# Q-learning
ALPHA = 0.1
GAMMA = 0.95
DEFAULT_Q_PATH = "q_table.json"

# Spawn rows 
ROW_SPAWN_EVERY_FRAMES_MIN = 28   # 生成间隔下限（帧）
ROW_SPAWN_EVERY_FRAMES_MAX = 45   # 生成间隔上限（帧）
ROW_MIN_GAP = 220                 # 行与行之间最小垂直间隔（像素）