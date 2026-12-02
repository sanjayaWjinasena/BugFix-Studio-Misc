"""BugFix-Studio-Misc 17.0.0.0.135: give Odoo's Field Service worksheet model its x_ names back.

The Studio rename (rename_models_all.csv of the rename set) also renamed
x_project_task_worksheet_template_1 -> project_task_worksheet_template_1 with its fields
x_comments, x_project_task_id, x_name. That model is not a Studio model: Odoo's worksheet
module (enterprise worksheet/models/worksheet_template.py) generates it for the worksheet
template "Repair Worksheet" as a *manual* model named x_<res_model>_worksheet_template_<id>
with those x_ fields, and builds its form, report and actions on them. Renamed and made
'base', the model is no longer loaded (Odoo only loads manual models named x_...), and
every task of that worksheet fails: KeyError 'project_task_worksheet_template_1'.

Odoo's own x_ names are kept (as x_plan*_id). This script reverses the rename for this
one model, on databases where it happened (ISO, UAT); elsewhere it does nothing:
- ir_model: model name back, state 'manual'; the table, its sequence, index and
  constraint names; every column holding the model name; 'model,id' references;
  xmlids (industry_fsm_report.model_x_custom_worksheet_..., form_view_custom_...,
  report_custom_...) and stored text (form view, report template t-name, ...)
- the three fields of this model only: columns, ir_model_fields (name, state
  'manual', x_name related to x_project_task_id.name), and their names in this
  model's form view and in its report template.
The rename maps no longer contain this model, so it is not renamed again.
"""

import logging
import re

from odoo.tools import SQL

_logger = logging.getLogger(__name__)

OLD = "project_task_worksheet_template_1"
NEW = "x_project_task_worksheet_template_1"
FIELDS = {
    "comments": "x_comments",
    "project_task_id": "x_project_task_id",
    "name": "x_name",
}
# OLD as a whole word, not already part of NEW (no x_x_)
WORD = re.compile(r"(?<![A-Za-z0-9])(?<!x_)" + OLD + r"(?![A-Za-z0-9]|_(?!_))")
MODEL_COLUMNS = [
    "model",
    "res_model",
    "model_name",
    "res_model_name",
    "src_model",
    "parent_res_model",
    "document_model",
]
EXTRA_COLUMNS = [
    ("ir_model_fields", "relation"),
    ("ir_filters", "model_id"),
    ("ir_exports", "resource"),
    ("ir_sequence", "code"),
]
TEXT_COLUMNS = {
    "ir_ui_view": ["arch_db", "arch_prev", "key", "name"],
    "ir_ui_view_custom": ["arch"],
    "ir_act_server": ["code"],
    "ir_act_window": ["domain", "context"],
    "ir_filters": ["domain", "context"],
    "ir_rule": ["domain_force", "name"],
    "ir_model_access": ["name"],
    "base_automation": ["filter_domain", "filter_pre_domain"],
    "mail_template": ["body_html", "report_name"],
    "ir_model_fields": ["related", "depends", "domain"],
    "ir_act_report_xml": ["report_name", "report_file", "print_report_name"],
}


def _exists(cr, relname):
    cr.execute("SELECT 1 FROM pg_class WHERE relname = %s", (relname,))
    return bool(cr.fetchone())


def _column_type(cr, table, column):
    cr.execute(
        "SELECT data_type FROM information_schema.columns "
        "WHERE table_name = %s AND column_name = %s",
        (table, column),
    )
    row = cr.fetchone()
    return row and row[0]


def _like_prefix(name):
    return name.replace("_", r"\_") + r"\_%"


def _rename_table(cr):
    if not _exists(cr, OLD) or _exists(cr, NEW):
        return
    cr.execute(
        SQL("ALTER TABLE %s RENAME TO %s", SQL.identifier(OLD), SQL.identifier(NEW))
    )
    if _exists(cr, f"{OLD}_id_seq") and not _exists(cr, f"{NEW}_id_seq"):
        cr.execute(
            SQL(
                "ALTER SEQUENCE %s RENAME TO %s",
                SQL.identifier(f"{OLD}_id_seq"),
                SQL.identifier(f"{NEW}_id_seq"),
            )
        )
    cr.execute(
        "SELECT c.relname FROM pg_index i JOIN pg_class c ON c.oid = i.indexrelid "
        "JOIN pg_class t ON t.oid = i.indrelid WHERE t.relname = %s AND c.relname LIKE %s",
        (NEW, _like_prefix(OLD)),
    )
    for (idx,) in cr.fetchall():
        new_idx = NEW + idx[len(OLD) :]
        if len(new_idx) <= 63 and not _exists(cr, new_idx):
            cr.execute(
                SQL(
                    "ALTER INDEX %s RENAME TO %s",
                    SQL.identifier(idx),
                    SQL.identifier(new_idx),
                )
            )
    cr.execute(
        "SELECT con.conname FROM pg_constraint con JOIN pg_class t ON t.oid = con.conrelid "
        "WHERE t.relname = %s AND con.contype IN ('c', 'u', 'x', 'f') AND con.conname LIKE %s",
        (NEW, _like_prefix(OLD)),
    )
    for (con,) in cr.fetchall():
        new_con = NEW + con[len(OLD) :]
        if len(new_con) <= 63:
            cr.execute(
                SQL(
                    "ALTER TABLE %s RENAME CONSTRAINT %s TO %s",
                    SQL.identifier(NEW),
                    SQL.identifier(con),
                    SQL.identifier(new_con),
                )
            )


def _rename_model_columns(cr):
    cr.execute(
        "SELECT table_name, column_name FROM information_schema.columns "
        "WHERE table_schema = 'public' AND column_name = ANY(%s) "
        "AND data_type IN ('character varying', 'text')",
        (MODEL_COLUMNS,),
    )
    targets = cr.fetchall() + [
        (t, c) for t, c in EXTRA_COLUMNS if _column_type(cr, t, c)
    ]
    for table, column in targets:
        tbl, col = SQL.identifier(table), SQL.identifier(column)
        cr.execute(SQL("UPDATE %s SET %s = %s WHERE %s = %s", tbl, col, NEW, col, OLD))
        if cr.rowcount:
            _logger.info(
                "worksheet model revert: %s.%s %s rows", table, column, cr.rowcount
            )
    cr.execute(
        "SELECT model, name FROM ir_model_fields WHERE ttype = 'reference' AND store"
    )
    refs = [(m.replace(".", "_"), f) for m, f in cr.fetchall()]
    refs += [("ir_property", "res_id"), ("ir_property", "value_reference")]
    for table, column in refs:
        if not _column_type(cr, table, column):
            continue
        tbl, col = SQL.identifier(table), SQL.identifier(column)
        cr.execute(
            SQL(
                "UPDATE %s SET %s = %s || substr(%s, %s) WHERE %s LIKE %s",
                tbl,
                col,
                NEW + ",",
                col,
                len(OLD) + 2,
                col,
                OLD.replace("_", r"\_") + ",%",
            )
        )


def _rename_text(cr, table, column):
    ctype = _column_type(cr, table, column)
    if not ctype:
        return
    tbl, col = SQL.identifier(table), SQL.identifier(column)
    cr.execute(
        SQL(
            "SELECT id, %s::text FROM %s WHERE %s::text LIKE %s",
            col,
            tbl,
            col,
            f"%{OLD}%",
        )
    )
    for rid, text in cr.fetchall():
        new = WORD.sub(NEW, text)
        if new != text:
            value = SQL("%s::jsonb", new) if ctype == "jsonb" else SQL("%s", new)
            cr.execute(SQL("UPDATE %s SET %s = %s WHERE id = %s", tbl, col, value, rid))


def _rename_xmlids(cr):
    cr.execute(
        "SELECT id, module, name FROM ir_model_data WHERE name LIKE %s", (f"%{OLD}%",)
    )
    for xid, module, name in cr.fetchall():
        new = WORD.sub(NEW, name)
        if new == name:
            continue
        cr.execute(
            "SELECT 1 FROM ir_model_data WHERE module = %s AND name = %s", (module, new)
        )
        if not cr.fetchone():
            cr.execute("UPDATE ir_model_data SET name = %s WHERE id = %s", (new, xid))


def _revert_fields(cr, model_id):
    for old, new in FIELDS.items():
        if _column_type(cr, NEW, old) and not _column_type(cr, NEW, new):
            cr.execute(
                SQL(
                    "ALTER TABLE %s RENAME COLUMN %s TO %s",
                    SQL.identifier(NEW),
                    SQL.identifier(old),
                    SQL.identifier(new),
                )
            )
        cr.execute(
            "UPDATE ir_model_fields SET name = %s, state = 'manual' "
            "WHERE model_id = %s AND name = %s",
            (new, model_id, old),
        )
        cr.execute(
            "UPDATE ir_model_data SET name = %s WHERE model = 'ir.model.fields' AND name = %s",
            (f"field_{NEW}__{new}", f"field_{NEW}__{old}"),
        )
    cr.execute(
        "UPDATE ir_model_fields SET related = 'x_project_task_id.name' "
        "WHERE model_id = %s AND name = 'x_name'",
        (model_id,),
    )
    # field names inside this model's form view and its report template (t-name = NEW);
    # arch_db is jsonb: in its text form the quotes are escaped (\")
    cr.execute(
        "SELECT id, arch_db::text FROM ir_ui_view WHERE model = %s OR arch_db::text LIKE %s",
        (NEW, f'%t-name=\\\\"{NEW}\\\\"%'),
    )
    for vid, arch in cr.fetchall():
        new = arch
        for old, newf in FIELDS.items():
            new = re.sub(
                r'(name=\\"|worksheet\.)' + old + r'(?=\\")', r"\g<1>" + newf, new
            )
        new = new.replace("default_project_task_id", "default_x_project_task_id")
        new = new.replace("default_x_x_project_task_id", "default_x_project_task_id")
        if new != arch:
            cr.execute(
                "UPDATE ir_ui_view SET arch_db = %s::jsonb WHERE id = %s", (new, vid)
            )
            _logger.info("worksheet model revert: view %s field names restored", vid)


def migrate(cr, version):
    if not version:
        return
    cr.execute("SELECT id FROM ir_model WHERE model = %s", (OLD,))
    row = cr.fetchone()
    if not row:
        return  # never renamed here (or already reverted)
    cr.execute("SELECT 1 FROM ir_model WHERE model = %s", (NEW,))
    if cr.fetchone():
        _logger.warning(
            "worksheet model revert: both %s and %s exist, nothing done", OLD, NEW
        )
        return
    model_id = row[0]
    cr.execute(
        "UPDATE ir_model SET model = %s, state = 'manual' WHERE id = %s",
        (NEW, model_id),
    )
    _rename_table(cr)
    cr.execute(
        "UPDATE ir_model_constraint SET name = %s || substr(name, %s) "
        "WHERE model = %s AND name LIKE %s",
        (NEW, len(OLD) + 1, model_id, _like_prefix(OLD)),
    )
    _rename_model_columns(cr)
    _rename_xmlids(cr)
    for table, columns in TEXT_COLUMNS.items():
        for column in columns:
            _rename_text(cr, table, column)
    _revert_fields(cr, model_id)
    _logger.info("worksheet model revert: %s is %s again (manual)", OLD, NEW)
