"""BugFix-Studio-Misc 17.0.0.0.137: Jinasena groups into their own Access Rights
sections.

The groups are noupdate data, so the new category and shorter name of the XML are
written here on existing databases. Same groups, same users and rules: only where they
are listed on the user's Access Rights tab (Jinasena Sales / Purchase / Manufacturing /
Repair / Accounting / Maintenance) and their label ("Jin - " dropped).
"""

import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

MODULE = "BugFix-Studio-Misc"
# group xmlid: (category xmlid, name)
GROUPS = {
    "group_g_sales_jin_sales_add_edit_del_ca_customers": (
        "module_category_jinasena_sales",
        "Add/Edit/Del Ca Customers",
    ),
    "group_g_sales_jin_sales_view_only": (
        "module_category_jinasena_sales",
        "View Only",
    ),
    "group_g_purchase_jin_procurement_view_only": (
        "module_category_jinasena_purchase",
        "Procurement - View Only",
    ),
    "group_g_purchase_jin_procurement_end_user_imports": (
        "module_category_jinasena_purchase",
        "Procurement - End User - Imports",
    ),
    "group_g_purchase_jin_procurement_end_user_local": (
        "module_category_jinasena_purchase",
        "Procurement - End User - Local",
    ),
    "group_g_purchase_jin_inv_pr_creators": (
        "module_category_jinasena_purchase",
        "Inv PR Creators",
    ),
    "group_g_purchase_jin_non_inv_pr_creators": (
        "module_category_jinasena_purchase",
        "Non-Inv PR Creators",
    ),
    "group_g_purchase_jin_non_inv_pr_approvers": (
        "module_category_jinasena_purchase",
        "Non-Inv PR Approvers",
    ),
    "group_g_purchase_jin_pr_administrator": (
        "module_category_jinasena_purchase",
        "PR Administrator",
    ),
    "group_g_purchase_jin_pr_view_only": (
        "module_category_jinasena_purchase",
        "PR View Only",
    ),
    "group_g_purchase_jin_po_goods_receivers": (
        "module_category_jinasena_purchase",
        "PO Goods Receivers",
    ),
    "group_g_purchase_jin_po_invoicing_payment_inventory_credit": (
        "module_category_jinasena_purchase",
        "PO Invoicing & Payment - Inventory Credit",
    ),
    "group_g_purchase_jin_po_invoicing_payment_non_inventory_credit": (
        "module_category_jinasena_purchase",
        "PO Invoicing & Payment - Non-Inventory Credit",
    ),
    "group_g_purchase_jin_po_invoicing_payment_non_inventory_credit_copy": (
        "module_category_jinasena_purchase",
        "PO Invoicing & Payment - Non-Inventory Credit (copy)",
    ),
    "group_g_purchase_jin_po_invoicing_payment_imports": (
        "module_category_jinasena_purchase",
        "PO Invoicing & Payment - Imports",
    ),
    "group_g_purchase_jin_create_ni_invoice_journal_for_ni_ca_po": (
        "module_category_jinasena_purchase",
        "Create NI Invoice Journal for NI Ca PO",
    ),
    "group_g_manufacturing_jin_manufacturing_mo_creator": (
        "module_category_jinasena_manufacturing",
        "MO Creator",
    ),
    "group_g_manufacturing_jin_manufacturing_mo_operator": (
        "module_category_jinasena_manufacturing",
        "MO Operator",
    ),
    "group_g_manufacturing_jin_manufacturing_master_plan_creator_add_a_product": (
        "module_category_jinasena_manufacturing",
        "Master Plan Creator [ Add a Product ]",
    ),
    "group_g_manufacturing_jin_manufacturing_master_plan_operator_replenish": (
        "module_category_jinasena_manufacturing",
        "Master Plan Operator [ Replenish ]",
    ),
    "group_g_manufacturing_jin_manufacturing_production_orders_dismantler": (
        "module_category_jinasena_manufacturing",
        "Production Orders Dismantler",
    ),
    "group_g_manufacturing_jin_manufacturing_those_with_only_view_rights": (
        "module_category_jinasena_manufacturing",
        "Those with only view Rights",
    ),
    "group_g_manufacturing_work_centre_visibility": (
        "module_category_jinasena_manufacturing",
        "Work Centre Visibility",
    ),
    "group_g_helpdesk_jin_repair_full_rights": (
        "module_category_jinasena_repair",
        "Full Rights",
    ),
    "group_g_helpdesk_jin_repair_minimum_rights": (
        "module_category_jinasena_repair",
        "Minimum Rights",
    ),
    "group_g_helpdesk_jin_repair_ticket_creater": (
        "module_category_jinasena_repair",
        "Ticket Creator",
    ),
    "group_g_accounting_jin_accountexecutive": (
        "module_category_jinasena_accounting",
        "Account Executive",
    ),
    "group_g_accounting_jin_cashier": (
        "module_category_jinasena_accounting",
        "Cashier",
    ),
    "group_g_accounting_jin_projectinvoice": (
        "module_category_jinasena_accounting",
        "Project Invoice",
    ),
    "group_g_accounting_billing_limited_cashier": (
        "module_category_jinasena_accounting",
        "Billing limited - Cashier",
    ),
    "group_g_accounting_billing_limited_archived": (
        "module_category_jinasena_accounting",
        "Billing Limited (archived)",
    ),
    "group_g_accounting_test_inheritance": (
        "module_category_jinasena_accounting",
        "Test - Inheritance",
    ),
    "group_g_maintenance_jin_maintenance_maintenance_user": (
        "module_category_jinasena_maintenance",
        "Maintenance + Maintenance user",
    ),
    "group_g_maintenance_jin_maintenance_minimum_rights": (
        "module_category_jinasena_maintenance",
        "Minimum Rights",
    ),
}


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    moved = 0
    for xmlid, (category_xmlid, name) in GROUPS.items():
        group = env.ref(f"{MODULE}.{xmlid}", raise_if_not_found=False)
        category = env.ref(f"{MODULE}.{category_xmlid}", raise_if_not_found=False)
        if group and category:
            group.write({"category_id": category.id, "name": name})
            moved += 1
    _logger.info("Jinasena groups moved to their Access Rights sections: %s", moved)
