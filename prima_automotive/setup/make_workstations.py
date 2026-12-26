"""Workstations from the client's machinery list (2026-12-26).

bench --site <site> execute prima_automotive.setup.make_workstations.run
"""

import frappe

# machine no: [(operation, size range)]; the first operation becomes the Workstation Type
MACHINES = {
	"PP-01": [("Cutting", "M30 to M72"), ("Bore", "M56 to M72")],
	"PP-02": [("Cutting", "M30 to M72"), ("Bore", "M48 to M72")],
	"PP-03": [("Bore", "M30 to M48")],
	"PP-04": [("Bore", "M24 to M36")],
	"PP-05": [("Stamp", "M36 to M72")],
	"PP-07": [("Bore", "M12 to M30")],
	"PP-08": [("Stamp", "M12 to M36")],
	"PP-09": [("Cutting", "M12 to M39")],
	"PP-10": [("Stamp", "M30 to M48"), ("Bore", "M12 to M24")],
	"PP-11": [("Stamp", "M30 to M48"), ("Bore", "M12 to M24")],
	"PP-12": [("Stamp", "M12 to M24")],
	"PP-14": [("Bore", "M12 to M20"), ("Stamp", "M12 to M20")],
	"PP-16": [("Bore", "M27 to M48")],
	**{f"AM-{n:02d}": [("Adda Machine", "")] for n in range(3, 15)},
}


def run():
	created = []
	for name, jobs in MACHINES.items():
		if frappe.db.exists("Workstation", name):
			continue
		for operation, _size in jobs:
			if not frappe.db.exists("Workstation Type", operation):
				frappe.get_doc({"doctype": "Workstation Type", "workstation_type": operation}).insert()
		frappe.get_doc({
			"doctype": "Workstation",
			"workstation_name": name,
			"workstation_type": jobs[0][0],
			"description": "\n".join(f"{op}: {size}" if size else op for op, size in jobs),
		}).insert()
		created.append(name)
	frappe.db.commit()
	print(f"created {len(created)}: {', '.join(created)}")
