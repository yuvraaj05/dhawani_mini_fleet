import frappe
from frappe import _

ACTIVE_TRIP_STATUSES = ("Scheduled", "In Progress")
ALLOWED_TRIP_STATUSES = ("Scheduled", "In Progress", "Completed", "Cancelled")


@frappe.whitelist()
def get_fleet_overview():
	"""Return available drivers, available vehicles, and active trips."""
	available_drivers = frappe.get_all(
		"Fleet Driver",
		filters={"status": "Active"},
		fields=["name", "full_name", "phone_number", "license_number", "status"],
	)

	available_vehicles = frappe.get_all(
		"Fleet Vehicle",
		filters={"status": "Available"},
		fields=["name", "license_plate", "model_label", "current_odometer_km", "status"],
	)

	active_trips = frappe.get_all(
		"Fleet Trip",
		filters={"status": ["in", list(ACTIVE_TRIP_STATUSES)]},
		fields=[
			"name",
			"driver",
			"vehicle",
			"scheduled_date",
			"status",
			"donor_name",
			"destination_warehouse",
		],
	)

	return {
		"available_drivers": available_drivers,
		"available_vehicles": available_vehicles,
		"active_trips": active_trips,
	}


@frappe.whitelist()
def update_trip_status(trip_name, new_status):
	"""Transition a Fleet Trip status and run controller validation + status sync."""
	if new_status not in ALLOWED_TRIP_STATUSES:
		frappe.throw(_("Invalid trip status: {0}").format(new_status))

	trip = frappe.get_doc("Fleet Trip", trip_name)
	trip.status = new_status
	trip.save()

	return {
		"trip": trip.name,
		"status": trip.status,
		"driver": trip.driver,
		"vehicle": trip.vehicle,
	}