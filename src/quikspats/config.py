from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_SOURCES_DIR = PROJECT_DIR / "data_sources"
if not DATA_SOURCES_DIR.exists():
    raise RuntimeError(f"Data sources directory {DATA_SOURCES_DIR} does not exist.")

OUTPUT_DATA_DIR = PROJECT_DIR / "data" / "raw"
