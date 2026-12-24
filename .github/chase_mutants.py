import subprocess, sys
P = "apps/kamra/kamra/receivables.py"
src = open(P).read()
RUN = """import frappe
from kamra.scripts import eval_harness as h
frappe.local.lang = frappe.local.lang or "en"
frappe.db.commit = lambda *a, **k: None
h.RT, h.ROOM = h.setup()
h.t_ar_chase_order()
h.t_ar_chase_order_history()
for r in h.RESULTS: print("RESULT", r[1], r[0][:60], r[2][:300])

frappe.db.rollback()
exit
"""
M = [
 (None, ""),
 ("bool(r[\"disputed\"]))", "False)"),
 ("_netted(pos[\"open_items\"], pos[\"unapplied_credit\"], d)", "_netted(pos[\"open_items\"], 0, d)"),
 ("float(a.credit_limit or 0) or None", "float(a.credit_limit or 0)"),
 ("c.kind = 'Write Off' OR (", "("),
 ("(c.kind = 'Write Off' OR (c.kind = 'Adjustment'", "(c.kind = 'Write Off' OR (c.kind = 'None'"),
 ("AND NOT EXISTS (SELECT 1 FROM `tabTax Withheld` w WHERE w.entry = c.name)", ""),
 ("COALESCE(c.received_on, c.posting_date)", "c.posting_date"),
 ("and not r[\"disputed\"] and r[\"folio\"] not in taken_off", "and not r[\"disputed\"]"),
 ("abs(r[\"outstanding\"]) <= tol", "True"),
 ("@require_perm(\"City Ledger Account\", \"view_account\")\ndef chase_order", "def chase_order"),
 ("filters={\"property\": property, \"disabled\": 0},\n\t\t\tfields=[\"name\", \"company\", \"credit_limit\"]", "filters={\"disabled\": 0},\n\t\t\tfields=[\"name\", \"company\", \"credit_limit\"]"),
 ("pos[\"total_debit\"] - pos[\"total_credit\"]", "0"),
]
bad = 0
for a, b in M:
    if a: assert a in src, a
    open(P, "w").write(src.replace(a, b, 1) if a else src)
    out = subprocess.run(["bench", "--site", "test.localhost", "console"], input=RUN, capture_output=True, text=True)
    res = [l[l.index("RESULT"):] for l in out.stdout.splitlines() if "RESULT True" in l or "RESULT False" in l]
    ok = len(res) == 2 and all("RESULT True" in l for l in res)
    good = ok if a is None else (len(res) == 2 and not ok)
    bad += not good
    print("AS EXPECTED" if good else "UNEXPECTED", "|", a, "->", b, flush=True)
    for l in res: print("    ", l)
    if len(res) != 2: print(out.stdout[-3000:], out.stderr[-2000:])
open(P, "w").write(src)
sys.exit(bool(bad))
