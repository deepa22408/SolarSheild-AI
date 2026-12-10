"""Central configuration for SolarShield AI 2.0."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Directories
AI_DIR = BASE_DIR / "ai"
SAVED_MODEL_DIR = Path(os.environ.get("SOLARSHIELD_MODEL_DIR", str(AI_DIR / "saved_model")))
MODEL_BACKUP_DIR = SAVED_MODEL_DIR / "backups"
DATASET_DIR = Path(os.environ.get("SOLARSHIELD_DATASET_DIR", str(BASE_DIR / "dataset")))
DATABASE_DIR = BASE_DIR / "database"

# Files
DATABASE_PATH = Path(os.environ.get("SOLARSHIELD_DB_PATH", str(DATABASE_DIR / "solarshield.db")))
MAIN_DATASET_PATH = DATASET_DIR / "solarshield_dataset.csv"
CLEAN_DATASET_PATH = DATASET_DIR / "clean_calibration_dataset.csv"
DATASET_METADATA_PATH = DATASET_DIR / "synthetic_dataset_metadata.json"
MODEL_PATH = SAVED_MODEL_DIR / "model.pkl"
MODEL_METADATA_PATH = SAVED_MODEL_DIR / "model_metadata.json"

# Server (0.0.0.0 exposes Flask on both localhost 127.0.0.1 and LAN Wi-Fi e.g. 10.102.63.43)
HOST = os.environ.get("SOLARSHIELD_HOST", "0.0.0.0")
PORT = int(os.environ.get("SOLARSHIELD_PORT", "5000"))
DEBUG = os.environ.get("SOLARSHIELD_DEBUG", "false").lower() == "true"
SECRET_KEY = os.environ.get("SOLARSHIELD_SECRET_KEY") or os.urandom(24).hex()

# Hardware & Telemetry
HEARTBEAT_TIMEOUT_SECONDS = int(os.environ.get("HEARTBEAT_TIMEOUT_SECONDS", "15"))
DEFAULT_SIM_INTERVAL_SECONDS = float(os.environ.get("SIM_INTERVAL_SECONDS", "2.5"))
DEFAULT_PANEL_ID = "PANEL-01"
DEFAULT_DEVICE_ID = "ESP32-SOLAR-01"

# AI & Alert Thresholds (6V, 1W mini solar panel characteristics)
MIN_EXPECTED_POWER_WATTS = 0.035
MIN_LIGHT_INTENSITY_ADC = 120.0
REDUCTION_WARNING_PCT = 15.0
REDUCTION_INSPECTION_PCT = 25.0
INSPECTION_PERSISTENCE_COUNT = 3

# Physical bounds for 6V 1W mini solar panel + INA219 + 12-bit ESP32 ADC
MIN_VALID_VOLTAGE = 0.0
MAX_VALID_VOLTAGE = 8.5
MIN_VALID_CURRENT = 0.0
MAX_VALID_CURRENT = 0.35
MIN_VALID_ADC = 0.0
MAX_VALID_ADC = 4095.0

# CSV upload safety limits
MAX_CSV_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_CSV_UPLOAD_ROWS = 10000

# Data provenance labels
SYNTHETIC_DATA_SOURCE = "SYNTHETIC / SIMULATED DATA"
HARDWARE_DATA_SOURCE = "ESP32 HARDWARE TELEMETRY"
UPLOADED_DATA_SOURCE = "USER UPLOADED CSV"

# Version
APP_VERSION = "2.0.0"
MODEL_VERSION_PREFIX = "2.0"


def ensure_directories() -> None:
    """Create required application directories if they do not exist."""
    for path in (SAVED_MODEL_DIR, MODEL_BACKUP_DIR, DATASET_DIR, DATABASE_DIR, DATABASE_PATH.parent):
        path.mkdir(parents=True, exist_ok=True)
