import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.custom.doctype.property_setter.property_setter import make_property_setter

CUSTOM_FIELDS = {
	"Stock Entry": [
		{"fieldname": "machine", "label": "Machine", "fieldtype": "Link", "options": "Workstation",
			"insert_after": "fg_completed_qty", "depends_on": "eval:doc.purpose=='Manufacture'",
			"mandatory_depends_on": "eval:doc.purpose=='Manufacture'", "in_standard_filter": 1},
		{"fieldname": "operator", "label": "Operator", "fieldtype": "Link", "options": "Employee",
			"insert_after": "machine", "depends_on": "eval:doc.purpose=='Manufacture'",
			"mandatory_depends_on": "eval:doc.purpose=='Manufacture'", "in_standard_filter": 1},
		{"fieldname": "operator_name", "label": "Operator Name", "fieldtype": "Data", "insert_after": "operator",
			"fetch_from": "operator.employee_name", "read_only": 1, "depends_on": "eval:doc.purpose=='Manufacture'"},
	],
	"Stock Entry Detail": [
		{"fieldname": "standard_scrap_qty", "label": "Standard Scrap Qty (BOM)", "fieldtype": "Float",
			"insert_after": "qty", "read_only": 1, "no_copy": 1,
			"depends_on": "eval:doc.secondary_item_type=='Scrap'"},
	],
	"Work Order": [
		{"fieldname": "item_group", "label": "Item Group", "fieldtype": "Link", "options": "Item Group",
			"insert_after": "bom_no", "fetch_from": "production_item.item_group", "read_only": 1,
			"in_list_view": 1, "in_standard_filter": 1},
		{"fieldname": "is_finished_good", "label": "Finished Good", "fieldtype": "Check",
			"insert_after": "item_group", "read_only": 1, "in_standard_filter": 1,
			"description": "Production item is in the Finished Goods item group"},
		{"fieldname": "item_stamp", "label": "Item Stamp", "fieldtype": "Data", "insert_after": "production_plan",
			"description": "Copied from the Sales Order item"},
		{"fieldname": "item_finish", "label": "Item Finish", "fieldtype": "Select", "options": "\nSelf\nHDG",
			"insert_after": "item_stamp", "description": "Copied from the Sales Order item"},
	],
	"Sales Order": [
		{"fieldname": "order_ref_no", "label": "Order Reference Number", "fieldtype": "Data", "insert_after": "delivery_date"},
		{"fieldname": "approved_by", "label": "Approved By", "fieldtype": "Link", "options": "User",
			"insert_after": "status", "read_only": 1, "no_copy": 1, "allow_on_submit": 1,
			"description": "User who submitted it; their signature prints as Authorised Signatory"},
	],
	"Purchase Order": [
		{"fieldname": "approved_by", "label": "Approved By", "fieldtype": "Link", "options": "User",
			"insert_after": "status", "read_only": 1, "no_copy": 1, "allow_on_submit": 1,
			"description": "User who submitted it; their signature prints as Authorised Signatory"},
	],
	"User": [
		{"fieldname": "signature", "label": "Signature", "fieldtype": "Attach Image", "insert_after": "user_image",
			"description": "Printed on documents this user approves (PO, MRN, Sales Order)"},
	],
	"Sales Order Item": [
		{"fieldname": "item_stamp", "label": "Item Stamp", "fieldtype": "Data", "insert_after": "description"},
		{"fieldname": "item_finish", "label": "Item Finish", "fieldtype": "Select", "options": "\nSelf\nHDG",
			"insert_after": "item_stamp"},
	],
	"Item": [
		{"fieldname": "standard", "label": "Standard", "fieldtype": "Data", "insert_after": "item_group",
			"in_list_view": 1, "in_standard_filter": 1, "bold": 1,
			"description": "Client standard, e.g. P-6 / 7090 / 7089"},
	],
	"BOM": [
		{"fieldname": "item_group", "label": "Item Group", "fieldtype": "Link", "options": "Item Group",
			"insert_after": "item_name", "fetch_from": "item.item_group", "read_only": 1,
			"in_list_view": 1, "in_standard_filter": 1},
		{"fieldname": "standard", "label": "Standard", "fieldtype": "Data", "insert_after": "item_group",
			"fetch_from": "item.standard", "read_only": 1, "in_list_view": 1, "in_standard_filter": 1},
	],
	"Purchase Receipt": [
		{"fieldname": "approved_by", "label": "Approved By", "fieldtype": "Link", "options": "User",
			"insert_after": "status", "read_only": 1, "no_copy": 1, "allow_on_submit": 1,
			"description": "User who submitted it; their signature prints as Authorised Signatory"},
		{"fieldname": "po_received_percent", "label": "PO Received %", "fieldtype": "Percent",
			"insert_after": "supplier_name", "read_only": 1, "no_copy": 1, "allow_on_submit": 1,
			"description": "Share of the PO qty received up to this receipt; 90% or more counts as fully received"},
	],
	"Batch": [
		{"fieldname": "traceability_section", "label": "Traceability", "fieldtype": "Section Break",
			"insert_after": "reference_name", "collapsible": 0},
		{"fieldname": "trace_lot", "label": "Trace Lot (Origin Batch)", "fieldtype": "Small Text",
			"insert_after": "traceability_section", "read_only": 1, "no_copy": 1},
		{"fieldname": "work_order", "label": "Work Order", "fieldtype": "Link", "options": "Work Order",
			"insert_after": "trace_lot", "read_only": 1, "no_copy": 1, "in_list_view": 1, "in_standard_filter": 1},
		{"fieldname": "sales_order", "label": "Sales Order", "fieldtype": "Link", "options": "Sales Order",
			"insert_after": "work_order", "read_only": 1, "no_copy": 1, "in_list_view": 1, "in_standard_filter": 1},
		{"fieldname": "production_plan", "label": "Production Plan", "fieldtype": "Link", "options": "Production Plan",
			"insert_after": "sales_order", "read_only": 1, "no_copy": 1, "in_standard_filter": 1},
		{"fieldname": "source_batches", "label": "Source Batches", "fieldtype": "Table",
			"options": "Batch Source", "insert_after": "production_plan", "read_only": 1, "no_copy": 1},
	],
}


PROPERTY_SETTERS = [
	# stage-wise WOs: don't explode BOM down to raw material
	("Work Order", "use_multi_level_bom", "default", "0", "Text"),
	# WO list: item id, name, group (BOM moved off the list to make room)
	("Work Order", "item_name", "in_list_view", "1", "Check"),
	("Work Order", "bom_no", "in_list_view", "0", "Check"),
	("Work Order", "item_name", "in_standard_filter", "1", "Check"),
	# WO list and filters: which Sales Order / Production Plan the order belongs to
	("Work Order", "sales_order", "in_list_view", "1", "Check"),
	("Work Order", "sales_order", "in_standard_filter", "1", "Check"),
	("Work Order", "production_plan", "in_list_view", "1", "Check"),
	("Work Order", "production_plan", "in_standard_filter", "1", "Check"),
	# BOM list: item name, group, standard; filters on active / default; no cost columns
	("BOM", "item_name", "in_list_view", "1", "Check"),
	("BOM", "is_active", "in_standard_filter", "1", "Check"),
	("BOM", "is_default", "in_standard_filter", "1", "Check"),
	("BOM", "total_cost", "in_list_view", "0", "Check"),
	("BOM", "has_variants", "in_list_view", "0", "Check"),
	# no purchase invoices: hide billed % on PO / PR
	("Purchase Order", "per_billed", "in_list_view", "0", "Check"),
	("Purchase Order", "per_billed", "hidden", "1", "Check"),
	("Purchase Receipt", "per_billed", "in_list_view", "0", "Check"),
	("Purchase Receipt", "per_billed", "hidden", "1", "Check"),
]

# Sales Orders and Delivery Notes carry no price or tax (no sales invoices either): hide them on the form
SO_HIDDEN = [
	"currency_and_price_list", "section_break_31", "taxes_section", "section_break_40", "section_break_43",
	"totals_section", "base_totals_section", "section_break_efew", "sec_tax_breakup", "section_gst_breakup",
	"pricing_rule_details", "payment_schedule_section", "per_billed",
]
SO_ITEM_HIDDEN = [
	"section_break_16", "section_break_simple1", "section_break_24", "gst_details_section", "rate", "amount",
	"price_list_rate", "item_tax_template", "gst_treatment", "is_free_item", "grant_commission", "billed_amt",
	"valuation_rate", "gross_profit", "blanket_order_rate",
]
DN_HIDDEN = [
	"currency_and_price_list", "section_break_31", "taxes_section", "section_break_41", "sec_tax_breakup",
	"section_break_44", "section_break_49", "pricing_rule_details",
]
DN_ITEM_HIDDEN = [
	"section_break_17", "section_break_1", "section_break_25", "rate", "amount", "price_list_rate",
	"item_tax_template", "billed_amt", "incoming_rate",
]
PROPERTY_SETTERS += [("Delivery Note", f, "hidden", "1", "Check") for f in DN_HIDDEN]
PROPERTY_SETTERS += [("Delivery Note Item", f, "hidden", "1", "Check") for f in DN_ITEM_HIDDEN]
PROPERTY_SETTERS += [("Delivery Note Item", f, "in_list_view", "0", "Check") for f in ("rate", "amount")]
PROPERTY_SETTERS += [("Sales Order", f, "hidden", "1", "Check") for f in SO_HIDDEN]
PROPERTY_SETTERS += [("Sales Order Item", f, "hidden", "1", "Check") for f in SO_ITEM_HIDDEN]
PROPERTY_SETTERS += [("Sales Order Item", f, "in_list_view", "0", "Check") for f in ("rate", "amount")]


def after_migrate():
	# Machine was a free-text field (machine_no); it is now a Workstation link (machine)
	if frappe.db.exists("Custom Field", "Stock Entry-machine_no"):
		frappe.delete_doc("Custom Field", "Stock Entry-machine_no", ignore_permissions=True)
	create_custom_fields(CUSTOM_FIELDS, update=True)
	# operator now enters scrap directly; the confirmation tick is no longer used
	if frappe.db.exists("Custom Field", "Stock Entry-actual_scrap_entered"):
		frappe.delete_doc("Custom Field", "Stock Entry-actual_scrap_entered", ignore_permissions=True)
	for doctype, field, prop, value, ptype in PROPERTY_SETTERS:
		make_property_setter(doctype, field, prop, value, ptype, validate_fields_for_doctype=False)
	# show standard in item dropdowns (same names exist under different standards)
	make_property_setter("Item", None, "search_fields", "item_name,standard,item_group,customer_code",
		"Data", for_doctype=True, validate_fields_for_doctype=False)
	# client layouts (PO / MRN / SO) are the default print for these documents
	for doctype, print_format in (("Purchase Order", "Prima Purchase Order"), ("Purchase Receipt", "Prima Material Receipt"),
			("Sales Order", "Prima Sales Order")):
		make_property_setter(doctype, None, "default_print_format", print_format, "Data",
			for_doctype=True, validate_fields_for_doctype=False)
	backfill_work_order_item_group()
	set_default_logo()
	move_field("Work Order", "production_plan", after="sales_order")
	frappe.db.sql("""update `tabBOM` b join `tabItem` i on i.name = b.item
		set b.item_group = i.item_group, b.standard = i.standard""")


def set_default_logo():
	"""Client logo on the prints, unless a logo was already uploaded on the Company."""
	for company in frappe.get_all("Company", {"company_logo": ("is", "not set")}, pluck="name"):
		frappe.db.set_value("Company", company, "company_logo", "/assets/prima_automotive/images/prima_logo.png")


def move_field(doctype, fieldname, after):
	"""Reorder a standard field via the field_order property setter (as Customize Form does)."""
	import json

	order = [f.fieldname for f in frappe.get_meta(doctype).fields]
	if fieldname not in order or after not in order or order.index(fieldname) == order.index(after) + 1:
		return
	order.remove(fieldname)
	order.insert(order.index(after) + 1, fieldname)
	make_property_setter(doctype, None, "field_order", json.dumps(order), "Data",
		for_doctype=True, validate_fields_for_doctype=False)


def backfill_work_order_item_group():
	frappe.db.sql(
		"""update `tabWork Order` wo join `tabItem` i on i.name = wo.production_item
		set wo.item_group = i.item_group where ifnull(wo.item_group, '') = ''"""
	)
	frappe.db.sql("""update `tabWork Order` set is_finished_good = (item_group = 'Finished Goods')""")
