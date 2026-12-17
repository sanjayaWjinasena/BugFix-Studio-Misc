"""BugFix-Studio-Misc 17.0.0.0.140: link the Jinasena groups to Odoo's record rules and
menus on existing databases.

security/handmade_rules_menus.xml (17.0.0.0.139) adds the groups to Odoo's own record
rules and menus, as production had them by hand. Most of those Odoo records are
noupdate, and an upgrade does not write noupdate records of other modules, so on an
existing database 15 rules and 15 menus were left without the groups (a new install
gets them from the XML). The same links are added here, read from that file: links
only - nothing is removed from a rule or a menu.
"""

import logging
import re

from lxml import etree

from odoo import SUPERUSER_ID, Command, api
from odoo.tools.misc import file_path

_logger = logging.getLogger(__name__)

FILE = "BugFix-Studio-Misc/security/handmade_rules_menus.xml"
FIELDS = {"ir.rule": "groups", "ir.ui.menu": "groups_id"}


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    root = etree.parse(file_path(FILE)).getroot()
    linked = 0
    for record in root.iter("record"):
        field_name = FIELDS.get(record.get("model"))
        field = record.find(f"field[@name='{field_name}']") if field_name else None
        if field is None or "Command.link" not in (field.get("eval") or ""):
            continue  # a record of this module (new rule): loaded by the XML
        target = env.ref(record.get("id"), raise_if_not_found=False)
        if not target:
            continue
        groups = [
            env.ref(xmlid, raise_if_not_found=False)
            for xmlid in re.findall(r"ref\('([\w.-]+)'\)", field.get("eval"))
        ]
        missing = [g.id for g in groups if g and g not in target[field_name]]
        if missing:
            target.write({field_name: [Command.link(g) for g in missing]})
            linked += len(missing)
    _logger.info("Jinasena groups linked to Odoo record rules / menus: %s", linked)
