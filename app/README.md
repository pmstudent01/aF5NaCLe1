# Vehicle Service API — Python Implementation

A [Flask](https://flask.palletsprojects.com/) implementation of the **Vehicle Service Collection** API contract.

## Endpoints

| Operation    | Method   | Path             | Success |
|--------------|----------|------------------|---------|
| Create       | `POST`   | `/vehicles`      | `201`   |
| Retrieve all | `GET`    | `/vehicles`      | `200`   |
| Retrieve one | `GET`    | `/vehicles/<id>` | `200`   |
| Update       | `PATCH`  | `/vehicles/<id>` | `200`   |
| Delete       | `DELETE` | `/vehicles/<id>` | `204`   |

Error codes implemented: `400`, `401`, `404`, `409`, `500`.

## Authentication

All endpoints require an API key in the `X-API-Key` header. The expected key is
read from the `API_KEY` environment variable — it is **never** hard-coded in the
repo. A dev fallback (`local-dev-key`) is used only when the variable is unset.

## Vehicle model

```json
{
  "id": 1,
  "nickName": "The Lisa Marie",
  "vin": "4M2DV11W4RDJ53329",
  "make": "Mercury",
  "model": "Villager",
  "year": "1994",
  "miles": 159864
}
```

> Single-resource responses (`POST`, `GET /vehicles/<id>`, `PATCH`) return
> `miles` as a thousands-separated string (e.g. `"159,864"`), matching the
> documented collection examples. The list endpoint returns `miles` as an
> integer.

## Running locally

```bash
cd app
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

# Set your API key (PowerShell example)
$env:API_KEY = "your-secret-key"
$env:PORT = "3000"

python app.py
```

The service starts on `http://localhost:3000`. Point the Postman environment's
`{{baseUrl}}` variable at this URL and set the collection's API key to the same
value you used for `API_KEY`.

## Quick test

```bash
curl -X GET http://localhost:3000/vehicles -H "X-API-Key: local-dev-key"
```

The store is seeded with the two sample vehicles from the collection on startup.
Data is kept in memory and resets each time the service restarts.
