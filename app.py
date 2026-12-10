"""Flask application entrypoint and automatic bootstrapping for SolarShield AI 2.0."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import numpy as np
from flask import Flask, jsonify

import config
from ai.generate_dataset import generate_synthetic_datasets, theoretical_clean_power
from ai.predict import load_model_bundle
from ai.train_model import train_and_evaluate
from backend import database as db
from backend.routes import api_bp
from backend.sensor_processor import process_sensor_reading

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("solarshield")


def _seed_initial_simulated_readings(db_path: Path | None = None) -> None:
    """Populate initial synthetic readings on first startup without affecting hardware status."""
    existing = db.get_readings_history(limit=1, db_path=db_path)
    if existing:
        return

    rng = np.random.default_rng(7)
    # Seed PANEL-01, PANEL-02, PANEL-03 with realistic initial synthetic telemetry
    seed_specs = [
        ("PANEL-01", 2100.0, 0.98),
        ("PANEL-01", 2550.0, 0.99),
        ("PANEL-01", 2950.0, 0.97),
        ("PANEL-01", 3200.0, 0.99),
        ("PANEL-02", 2800.0, 1.00),
        ("PANEL-02", 3100.0, 0.98),
        ("PANEL-03", 2700.0, 0.89),
        ("PANEL-03", 2850.0, 0.88),
    ]
    for panel_id, light, ratio in seed_specs:
        expected_p = float(theoretical_clean_power(light))
        target_p = expected_p * ratio * float(rng.normal(1.0, 0.015))
        norm = light / 4095.0
        voltage = round(float(6.15 * (1.0 - np.exp(-5.0 * norm))), 4)
        current = round(float(max(0.005, target_p / max(voltage, 0.25))), 5)
        process_sensor_reading(
            {
                "panel_id": panel_id,
                "device_id": f"SIM-{panel_id}",
                "light_intensity": light,
                "voltage": voltage,
                "current": current,
                "condition": "clean_panel" if ratio >= 0.95 else "initial_sample",
                "mode": "simulation",
            },
            db_path=db_path,
        )


def bootstrap_application(db_path: Path | None = None, seed_initial: bool = True) -> dict[str, Any]:
    """Ensure directories, datasets, ML model, SQLite schema, and seed data exist."""
    config.ensure_directories()

    if (
        not config.MAIN_DATASET_PATH.exists()
        or not config.CLEAN_DATASET_PATH.exists()
        or not config.DATASET_METADATA_PATH.exists()
    ):
        logger.info("Generating synthetic datasets...")
        generate_synthetic_datasets()

    try:
        _, model_meta = load_model_bundle(auto_recover=True)
    except Exception as exc:
        logger.warning("Model load failed (%s); regenerating ML model...", exc)
        model_meta = train_and_evaluate()

    db.init_db(db_path=db_path)

    with db.get_connection(db_path=db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM model_versions").fetchone()[0]
    if count == 0:
        db.record_model_version(model_meta, db_path=db_path)

    if seed_initial:
        _seed_initial_simulated_readings(db_path=db_path)

    return {"model_version": model_meta.get("model_version"), "status": "bootstrapped"}


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Flask application factory."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config["SECRET_KEY"] = config.SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_CSV_UPLOAD_BYTES + 1024 * 1024

    if test_config:
        app.config.update(test_config)

    db_path = app.config.get("DATABASE_PATH")
    bootstrap_application(
        db_path=Path(db_path) if db_path else None,
        seed_initial=app.config.get("SEED_INITIAL_DATA", True),
    )

    app.register_blueprint(api_bp)

    @app.errorhandler(404)
    def handle_404(_err: Any) -> tuple[Any, int]:
        return jsonify({"error": "Resource not found", "status": 404}), 404

    @app.errorhandler(500)
    def handle_500(err: Any) -> tuple[Any, int]:
        logger.exception("Unhandled server error: %s", err)
        return jsonify({"error": "Internal server error", "status": 500}), 500

    return app


app = create_app()

if __name__ == "__main__":
    logger.info("Starting SolarShield AI 2.0 on http://%s:%s", config.HOST, config.PORT)
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG, use_reloader=False)
