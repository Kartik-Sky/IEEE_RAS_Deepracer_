"""
Configuration constants for DeepRacer backend
"""

# Simulation frame rate
FPS = 20
FRAME_INTERVAL_MS = 50  # milliseconds between frames (1000ms / 20fps)

# Simulation generation
DEFAULT_FRAMES_COUNT = 500
MAX_FRAMES_COUNT = 2000
MIN_FRAMES_COUNT = 100

# Track parameters
CHECKPOINT_RADIUS_PX = 30.0
TRACK_WIDTH_DEFAULT = 50.0

# Car dynamics
MIN_SPEED_MPS = 1.0
MAX_SPEED_MPS = 2.5
SPEED_NOISE_AMPLITUDE = 0.3

# Reward calculation
REWARD_BASE = 50.0
REWARD_SPEED_WEIGHT = 25.0
REWARD_STEERING_PENALTY = 30.0
REWARD_MIN = 0.0
REWARD_MAX = 100.0

# Steering
MAX_STEERING_ANGLE = 0.5  # radians
STEERING_SMOOTHING = 0.7

# Lap duration targets (seconds)
MIN_LAP_DURATION = 30
MAX_LAP_DURATION = 60

# WebSocket
WS_HEARTBEAT_INTERVAL = 30  # seconds
WS_SEND_DELAY = FRAME_INTERVAL_MS / 1000.0  # seconds

# Storage
MAX_SESSIONS_IN_MEMORY = 100
PERSISTENCE_FILE = "data/sessions.json"

# Server
HOST = "0.0.0.0"
PORT = 8000