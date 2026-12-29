import frappe


def execute():
	"""Opening stock set RM batch ids up to RM/26-27/00069 by hand; receipts continue from 70."""
	frappe.db.sql("""insert into `tabSeries` (name, current) values ('RM/26-27/', 69)
		on duplicate key update current = greatest(current, 69)""")
