from odoo import fields, models


class FelplexDocument(models.Model):
    _name = "felplex.document"
    _description = "Registro DTE FELplex"
    _order = "create_date desc"

    move_id = fields.Many2one("account.move", required=True, ondelete="cascade")

    company_id = fields.Many2one(related="move_id.company_id", store=True)

    state = fields.Selection(
        [
            ("draft", "Pendiente"),
            ("certified", "Certificado"),
            ("cancelled", "Anulado"),
            ("error", "Error"),
        ],
        default="draft",
        required=True,
    )

    felplex_uuid = fields.Char(string="UUID FELplex", copy=False)

    document_url = fields.Char(string="Enlace al DTE certificado", copy=False)

    raw_request = fields.Text(string="Petición enviada", copy=False)

    raw_response = fields.Text(string="Respuesta recibida", copy=False)

    error_message = fields.Text(string="Log de Errores", copy=False)
