from odoo import fields, models


class RequestLine(models.Model):
    _name = "request_line"
    _rec_name = "name"  # Clear-DB Studio model: records are named by name
    _description = "Request Line"

    name = fields.Char()


class RequestLineGap(models.Model):
    _inherit = "request_line"
    _rec_name = "name"  # Clear-DB Studio model: records are named by name

    name = fields.Char()
