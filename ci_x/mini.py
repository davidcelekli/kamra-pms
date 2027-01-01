import frappe
from kamra.scripts import eval_harness as h
frappe.local.lang = "en"
frappe.flags.kamra_checkin_steps_off = True
frappe.db.commit = lambda *a, **k: None
frappe.db.savepoint("mini")
h.RT, h.ROOM = h.setup()
h.t324(); h.t_portfolio_mixed_currencies()
for n, ok, m in h.RESULTS: print("MINI", "PASS" if ok else "FAIL", n[:50], "|", m[:300])
frappe.db.rollback(save_point="mini")
