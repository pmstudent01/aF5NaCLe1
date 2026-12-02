"""
Vehicle Service API
====================

A Python (Flask) implementation of the Vehicle Service API contract defined in
the Postman collection ("Vehicle Service Collection").

Endpoints
---------
    POST   /vehicles        -> 201  Create a vehicle
    GET    /vehicles        -> 200  List all vehicles
    GET    /vehicles/<id>   -> 200  Retrieve a single vehicle
    PATCH  /vehicles/<id>   -> 200  Update a vehicle
    DELETE /vehicles/<id>   -> 204  Delete a vehicle

Authentication
--------------
All endpoints are protected by API Key authentication. The key is supplied in
the `X-API-Key` request header. The expected key is read from the `API_KEY`
environment variable (never hard-coded in source), defaulting to a dev value
for local use only.

Status codes implemented: 200, 201, 204, 400, 401, 404, 409, 500.
"""

import os
from functools import wraps

from flask import Flask, jsonify, request

app = Flask(__name__)

# --- Configuration ---------------------------------------------------------

# The API key must never be stored in plaintext in the repo. It is read from
# the environment; the fallback is only for local development convenience.
API_KEY = os.environ.get("API_KEY", "local-dev-key")
API_KEY_HEADER = "X-API-Key"

# Attributes that make up a vehicle resource.
REQUIRED_ATTRS = ["nickName", "vin", "make", "model", "year", "miles"]

# --- In-memory data store --------------------------------------------------

_vehicles = {}          # id -> vehicle dict
_next_id = 1            # auto-incrementing primary key


def _seed():
    """Seed the store with the sample data documented in the collection."""
    global _next_id
    _vehicles.clear()
    _next_id = 1
    for v in [
        {
            "nickName": "The Lisa Marie",
            "vin": "4M2DV11W4RDJ53329",
            "make": "Mercury",
            "model": "Villager",
            "year": "1994",
            "miles": 159864,
        },
        {
            "nickName": "Dolly",
            "vin": "JN8AZ2KR1AT169594",
            "make": "Nissan",
            "model": "Cube",
            "year": "2010",
            "miles": 59000,
        },
    ]:
        _store(v)


def _store(data):
    """Insert a new vehicle, assigning it the next id. Returns the stored dict."""
    global _next_id
    vehicle = {"id": _next_id}
    for attr in REQUIRED_ATTRS:
        vehicle[attr] = data[attr]
    _vehicles[_next_id] = vehicle
    _next_id += 1
    return vehicle


def _find_by_vin(vin, exclude_id=None):
    for vid, v in _vehicles.items():
        if v["vin"] == vin and vid != exclude_id:
            return v
    return None


# --- Serialization ---------------------------------------------------------

def _serialize(vehicle):
    """
    Serialize a vehicle for a single-resource response.

    The collection's documented single-resource examples format `miles` as a
    thousands-separated string (e.g. 159864 -> "159,864"), so we mirror that
    contract here.
    """
    out = dict(vehicle)
    miles = out.get("miles")
    if isinstance(miles, int):
        out["miles"] = "{:,}".format(miles)
    return out


# --- Auth ------------------------------------------------------------------

def require_api_key(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        provided = request.headers.get(API_KEY_HEADER)
        if not provided or provided != API_KEY:
            return jsonify({"message": "Unauthorized: invalid or missing API key"}), 401
        return func(*args, **kwargs)
    return wrapper


# --- Error helpers ---------------------------------------------------------

def _error(message, status):
    return jsonify({"message": message}), status


# --- Routes ----------------------------------------------------------------

@app.route("/vehicles", methods=["POST"])
@require_api_key
def create_vehicle():
    data = request.get_json(silent=True)
    if data is None:
        return _error("Request body must be valid JSON", 400)

    # Validate required attributes.
    for attr in REQUIRED_ATTRS:
        if attr not in data or data[attr] in (None, ""):
            return _error("Request body missing required attribute: {}".format(attr), 400)

    # Enforce VIN uniqueness.
    existing = _find_by_vin(data["vin"])
    if existing is not None:
        return _error(
            "Vehicle with VIN {} already exists. Existing vehicle ID: {}".format(
                data["vin"], existing["id"]
            ),
            409,
        )

    vehicle = _store(data)
    return jsonify(_serialize(vehicle)), 201


@app.route("/vehicles", methods=["GET"])
@require_api_key
def list_vehicles():
    # List response returns miles as the raw integer (per the list example).
    return jsonify([dict(v) for v in _vehicles.values()]), 200


@app.route("/vehicles/<int:vehicle_id>", methods=["GET"])
@require_api_key
def retrieve_vehicle(vehicle_id):
    vehicle = _vehicles.get(vehicle_id)
    if vehicle is None:
        return _error("Vehicle with id: {} not found.".format(vehicle_id), 404)
    return jsonify(_serialize(vehicle)), 200


@app.route("/vehicles/<int:vehicle_id>", methods=["PATCH"])
@require_api_key
def update_vehicle(vehicle_id):
    vehicle = _vehicles.get(vehicle_id)
    if vehicle is None:
        return _error("Vehicle with id: {} not found.".format(vehicle_id), 404)

    data = request.get_json(silent=True)
    if data is None:
        return _error("Request body must be valid JSON", 400)

    # Only allow known attributes; reject empty values on provided keys.
    for key, value in data.items():
        if key not in REQUIRED_ATTRS:
            return _error("Unknown attribute: {}".format(key), 400)
        if value in (None, ""):
            return _error("Invalid value for attribute: {}".format(key), 400)

    # If VIN is being changed, enforce uniqueness.
    if "vin" in data:
        clash = _find_by_vin(data["vin"], exclude_id=vehicle_id)
        if clash is not None:
            return _error(
                "Vehicle with VIN {} already exists. Existing vehicle ID: {}".format(
                    data["vin"], clash["id"]
                ),
                409,
            )

    vehicle.update({k: v for k, v in data.items() if k in REQUIRED_ATTRS})
    return jsonify(_serialize(vehicle)), 200


@app.route("/vehicles/<int:vehicle_id>", methods=["DELETE"])
@require_api_key
def delete_vehicle(vehicle_id):
    if vehicle_id not in _vehicles:
        return _error("Vehicle with id: {} not found.".format(vehicle_id), 404)
    del _vehicles[vehicle_id]
    return "", 204


# --- Error handlers --------------------------------------------------------

@app.errorhandler(404)
def handle_404(_err):
    return _error("Resource not found.", 404)


@app.errorhandler(500)
def handle_500(_err):
    return _error("An unexpected error occurred.", 500)


# --- Entrypoint ------------------------------------------------------------

_seed()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "3000"))
    app.run(host="0.0.0.0", port=port, debug=True)
