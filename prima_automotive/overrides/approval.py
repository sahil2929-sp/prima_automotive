import frappe


def set_approved_by(doc, method=None):
	"""No approval workflow: the user who submits is the approver shown on the print."""
	doc.db_set("approved_by", frappe.session.user, update_modified=False)
