// No sales invoices at Prima: drop the invoice buttons from Sales Order / Delivery Note forms.
// ERPNext adds them inside its own refresh, so remove after that has run.
if (!window.prima_no_sales_invoice) {
	window.prima_no_sales_invoice = true;
	const drop = (frm) =>
		frappe.after_ajax(() =>
			setTimeout(() => {
				frm.remove_custom_button(__("Sales Invoice"), __("Create"));
				frm.remove_custom_button(__("Invoice"), __("Create"));
			}, 0)
		);
	frappe.ui.form.on("Sales Order", { refresh: drop });
	frappe.ui.form.on("Delivery Note", { refresh: drop });
}
