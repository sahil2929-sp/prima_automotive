// No sales invoices at Prima: show delivery status, never "To Deliver and Bill" / "To Bill".
(() => {
	const so = frappe.listview_settings["Sales Order"];
	if (!so || so.prima_status) return;
	const base = so.get_indicator;
	so.prima_status = true;
	so.get_indicator = (doc) => {
		const ind = base(doc);
		if (ind && doc.docstatus === 1 && ind[0] === __("To Deliver and Bill")) {
			return [__("To Deliver"), "orange", "per_delivered,<,100|status,!=,Closed|docstatus,=,1"];
		}
		if (ind && doc.docstatus === 1 && ind[0] === __("To Bill")) {
			return [__("Completed"), "green", "per_delivered,>=,100|docstatus,=,1"];
		}
		return ind;
	};
})();
