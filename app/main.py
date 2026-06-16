import os
import time
import logging
from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Pass app explicitly AND set the metrics path clearly
metrics = PrometheusMetrics(app, path='/metrics')
metrics.info("app_info", "DevOps demo application", version="1.0.0")

APP_START_TIME = time.time()


@app.route("/")
def home():
    logger.info("Home endpoint called")
    return jsonify({
        "message": "Welcome to the DevOps Demo App!",
        "status": "running",
        "version": "1.0.0"
    })


@app.route("/health")
def health():
    uptime_seconds = round(time.time() - APP_START_TIME, 2)
    return jsonify({
        "status": "healthy",
        "uptime_seconds": uptime_seconds,
        "environment": os.getenv("APP_ENV", "development")
    }), 200


@app.route("/ready")
def ready():
    return jsonify({"status": "ready"}), 200


@app.route("/items", methods=["GET"])
def get_items():
    items = [
        {"id": 1, "name": "Laptop",  "category": "Electronics"},
        {"id": 2, "name": "Desk",    "category": "Furniture"},
        {"id": 3, "name": "Monitor", "category": "Electronics"},
    ]
    logger.info(f"Returning {len(items)} items")
    return jsonify({"items": items, "count": len(items)})


@app.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    items = {
        1: {"id": 1, "name": "Laptop",  "category": "Electronics"},
        2: {"id": 2, "name": "Desk",    "category": "Furniture"},
        3: {"id": 3, "name": "Monitor", "category": "Electronics"},
    }
    item = items.get(item_id)
    if not item:
        logger.warning(f"Item {item_id} not found")
        return jsonify({"error": f"Item {item_id} not found"}), 404
    return jsonify(item)


@app.route("/simulate-error")
def simulate_error():
    logger.error("Simulated error triggered")
    return jsonify({"error": "Simulated server error"}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("APP_ENV", "development") == "development"
    logger.info(f"Starting app on port {port}")
    print(app.url_map)
    app.run(host="0.0.0.0", port=port, debug=debug)
