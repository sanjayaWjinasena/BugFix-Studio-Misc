"""BugFix-Studio-Misc 17.0.0.0.138: remove access-rights groups nobody uses.

On production (Clear-DB reference, 2026-12-08) these groups have no users; the copies
this module made have no users either. They are noupdate data, so removing them from
the XML would leave them in existing databases: their access rules and the groups are
deleted here.
"""

import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

MODULE = "BugFix-Studio-Misc"
GROUPS = [
    "group_g_accounting_jin_accountexecutive",  # Accounting / Account Executive
    "group_g_accounting_jin_projectinvoice",  # Accounting / Project Invoice
    "group_g_accounting_billing_limited_cashier",  # Accounting / Billing limited
    "group_g_accounting_jin_cashier",  # Accounting / Cashier
    "group_g_accounting_test_inheritance",  # Accounting / Test - Inheritance
    "group_g_sales_jin_sales_view_only",  # Sales / View Only
]


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    for xmlid in GROUPS:
        group = env.ref(f"{MODULE}.{xmlid}", raise_if_not_found=False)
        if not group or group._name != "res.groups":
            continue
        name = group.full_name
        group.model_access.unlink()
        group.unlink()
        _logger.info("Removed unused group %s (%s)", name, xmlid)
