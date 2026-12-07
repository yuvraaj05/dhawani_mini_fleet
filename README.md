# Dhawani Mini Fleet

A mini-fleet management prototype built on **Frappe Framework** and **ERPNext** to coordinate donation-pickup trips, driver and vehicle availability, and live operational status across drivers, vehicles, and trips.

## Overview

**Dhawani Mini Fleet** models donation collection and warehouse routing workflows for an NGO environment:

- **Fleet Driver**: Tracks driver roster details, license and contact information, and availability status (`Active`, `Inactive`, plus active trip state when assigned).
- **Fleet Vehicle**: Tracks vehicle identification (`license_plate`), model (`model_label`), and operational availability (`Available`, `Under Maintenance`, plus active transit state when assigned).
- **Fleet Trip**: Coordinates scheduled and active donation pickups (donor details, pickup address, destination warehouse, scheduled date, driver, vehicle, and trip status across `Scheduled`, `In Progress`, and `Completed`).

## Architecture & Business Logic

### 1. Validation & Resource Locking (`fleet_trip.py`)
- Prevents assigning `Fleet Trip` records to drivers who are `Inactive` or already locked on an active trip.
- Prevents assigning `Fleet Trip` records to vehicles that are `Under Maintenance` or already locked on an active trip.
- Enforces valid trip lifecycle progression across `Scheduled`, `In Progress`, and `Completed`.

### 2. Status Synchronization Hooks
- Transitioning a trip to `In Progress` marks the linked driver and vehicle as busy (`On Trip` / `In Transit`) so they cannot be double-booked concurrently.
- Transitioning a trip to `Completed` releases the assigned driver and vehicle back to available states (`Active` / `Available`), provided no other active trip locks them.

### 3. API Layer (`api.py`)
- **REST Resource API (`/api/resource/<DocType>`)**: Used for CRUD operations and seeding `Fleet Driver`, `Fleet Vehicle`, and `Fleet Trip` records while triggering controller validation and hooks.
- **Whitelisted RPC Methods (`/api/method/dhawani_mini_fleet.api.*`)**:
  - `dhawani_mini_fleet.api.get_fleet_overview`: Returns a consolidated snapshot of available drivers, available vehicles, and active (`Scheduled` / `In Progress`) trips.
  - `dhawani_mini_fleet.api.update_trip_status`: Updates a trip's status and runs the corresponding validation and resource status-sync logic.

## Local Development Setup (`frappe_docker` / `bench`)

1. Navigate to the bench directory inside your workspace:
   cd /workspace/development/frappe-bench
2. Build frontend assets and clear site caches if needed:
   bench build --app frappe
   bench build --app erpnext
   bench --site development.localhost clear-cache
   bench --site development.localhost clear-website-cache
3. Start the bench processes (`web`, `socketio`, `watch`, `schedule`, `worker`):
   bench start
4. Access the application at `http://development.localhost:8000`.

## API Usage Examples

Set your site URL and API token (`token <api_key>:<api_secret>`):

BASE="http://development.localhost:8000"
AUTH="token <api_key>:<api_secret>"

# Fetch live fleet overview (pretty-printed)
curl -s -G "$BASE/api/method/dhawani_mini_fleet.api.get_fleet_overview" \
  -H "Authorization: $AUTH" | python3 -m json.tool

# Transition a trip status
curl -s -X POST "$BASE/api/method/dhawani_mini_fleet.api.update_trip_status" \
  -H "Authorization: $AUTH" \
  -H "Content-Type: application/json" \
  -d '{"trip_name": "TRP-0003", "new_status": "In Progress"}' | python3 -m json.tool

## Project Structure

dhawani_mini_fleet/
├── dhawani_mini_fleet/
│   ├── api.py
│   ├── doctype/
│   │   ├── fleet_driver/
│   │   ├── fleet_vehicle/
│   │   └── fleet_trip/
│   │       ├── fleet_trip.py
│   │       └── test_fleet_trip.py
│   └── public/
└── README.md

---

## Directory Layout

```text
dhawani_mini_fleet/
├── README.md
└── dhawani_mini_fleet/
    ├── __init__.py
    ├── api.py
    ├── hooks.py
    ├── modules.txt
    ├── patches.txt
    ├── config/
    ├── doctype/
    │   ├── fleet_driver/
    │   │   ├── fleet_driver.json
    │   │   ├── fleet_driver.py
    │   │   └── test_fleet_driver.py
    │   ├── fleet_vehicle/
    │   │   ├── fleet_vehicle.json
    │   │   ├── fleet_vehicle.py
    │   │   └── test_fleet_vehicle.py
    │   └── fleet_trip/
    │       ├── fleet_trip.json
    │       ├── fleet_trip.py
    │       └── test_fleet_trip.py
    ├── public/
    │   ├── css/
    │   └── js/
    └── www/
```

---

## Demo Video

https://github.com/user-attachments/assets/dc47d2f1-1dc1-4e1a-9426-ffae8bdfdb42

---

