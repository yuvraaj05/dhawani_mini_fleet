# # Copyright (c) 2026, Yuvraj Singh Jadoun and contributors
# # For license information, please see license.txt

# # import frappe
# from frappe.model.document import Document


# class FleetTrip(Document):
# 	pass

import frappe
from frappe import _
from frappe.model.document import Document

ACTIVE_TRIP_STATUSES = ("Scheduled", "In Progress")


class FleetTrip(Document):
	def validate(self):
		self._validate_driver_and_vehicle_readiness()
		self._validate_no_double_booking()

	def on_update(self):
		self._sync_fleet_statuses()

	def _validate_driver_and_vehicle_readiness(self):
		if self.status not in ACTIVE_TRIP_STATUSES:
			return

		if self.driver:
			driver_status = frappe.db.get_value("Fleet Driver", self.driver, "status")
			if driver_status == "Inactive":
				frappe.throw(
					_("Driver {0} is Inactive and cannot be assigned to an active trip.").format(self.driver)
				)

		if self.vehicle:
			vehicle_status = frappe.db.get_value("Fleet Vehicle", self.vehicle, "status")
			if vehicle_status == "Under Maintenance":
				frappe.throw(
					_("Vehicle {0} is Under Maintenance and cannot be assigned to an active trip.").format(
						self.vehicle
					)
				)

	def _validate_no_double_booking(self):
		if self.status not in ACTIVE_TRIP_STATUSES:
			return

		filters = {
			"status": ["in", ACTIVE_TRIP_STATUSES],
			"name": ["!=", self.name or ""],
		}

		if self.driver:
			clash_driver = frappe.db.exists("Fleet Trip", {**filters, "driver": self.driver})
			if clash_driver:
				frappe.throw(
					_("Driver {0} already has an active trip ({1}).").format(self.driver, clash_driver)
				)

		if self.vehicle:
			clash_vehicle = frappe.db.exists("Fleet Trip", {**filters, "vehicle": self.vehicle})
			if clash_vehicle:
				frappe.throw(
					_("Vehicle {0} is already assigned to an active trip ({1}).").format(
						self.vehicle, clash_vehicle
					)
				)

	def _sync_fleet_statuses(self):
		if self.status == "In Progress":
			if self.driver:
				frappe.db.set_value("Fleet Driver", self.driver, "status", "On Trip")
			if self.vehicle:
				frappe.db.set_value("Fleet Vehicle", self.vehicle, "status", "In Transit")

		elif self.status in ("Completed", "Cancelled"):
			if self.driver:
				current_driver_status = frappe.db.get_value("Fleet Driver", self.driver, "status")
				if current_driver_status != "Inactive":
					frappe.db.set_value("Fleet Driver", self.driver, "status", "Active")

			if self.vehicle:
				current_vehicle_status = frappe.db.get_value("Fleet Vehicle", self.vehicle, "status")
				if current_vehicle_status != "Under Maintenance":
					frappe.db.set_value("Fleet Vehicle", self.vehicle, "status", "Available")