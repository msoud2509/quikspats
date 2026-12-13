from pathlib import Path

################# Directory Paths #################
PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_SOURCES_DIR = PROJECT_DIR / "data_sources"
OUTPUT_DATA_DIR = PROJECT_DIR / "data"
SESSION_RUNS_DIR = PROJECT_DIR / "runs"


################ Logging Configuration #################
TERMINAL_OUTPUT_LEVELS = ("quiet", "tools", "debug", "trace")
DEFAULT_TERMINAL_OUTPUT_LEVEL = "quiet"

DEFAULT_FILE_LOG_LEVEL = "DEBUG"
