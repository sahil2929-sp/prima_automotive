import frappe
from frappe import _
from frappe.utils import flt
from erpnext.stock.get_item_details import get_conversion_factor
from erpnext.stock.utils import get_stock_balance


def before_validate(doc, method=None):
	"""Opening stock without a rate posts at zero and breaks every later Manufacture entry.
	ERPNext skips this check for batch items and takes the buying price without UOM conversion."""
	for row in doc.items:
		if not flt(row.qty) or flt(row.valuation_rate) or row.allow_zero_valuation_rate:
			continue
		row.valuation_rate = current_rate(doc, row) or buying_rate(row.item_code)
		if not row.valuation_rate:
			frappe.throw(_("Row #{0}: enter the Valuation Rate for {1} (no stock rate or buying price found).")
				.format(row.idx, frappe.bold(row.item_code)), title=_("Valuation Rate Missing"))


def current_rate(doc, row):
	return flt(get_stock_balance(row.item_code, row.warehouse, doc.posting_date, doc.posting_time,
		with_valuation_rate=True)[1])


def buying_rate(item_code):
	"""Latest buying price, converted from its UOM to the stock UOM (e.g. per Tonne -> per Kg)."""
	price = frappe.db.get_value("Item Price", {"item_code": item_code, "buying": 1},
		["price_list_rate", "uom"], as_dict=True, order_by="valid_from desc, modified desc")
	if not price or not price.price_list_rate:
		return 0
	factor = get_conversion_factor(item_code, price.uom).get("conversion_factor") if price.uom else 1
	return flt(price.price_list_rate) / flt(factor or 1)
