from odoo import fields, models


class FelplexCompanyConfig(models.Model):
    _name = "felplex.company.config"
    _description = "Configuración Global FELplex por Compañía"
    _rec_name = "company_id"

    company_id = fields.Many2one(
        "res.company", required=True, ondelete="cascade", default=lambda self: self.env.company
    )

    # Detectamos el país automáticamente de la compañía
    country_id = fields.Many2one(related="company_id.country_id", store=True, string="País")

    country_code = fields.Char(related="country_id.code")

    api_key = fields.Char(string="API Key FELplex", required=True)

    environment = fields.Selection(
        [
            ("staging", "Desarrollo (Stage)"),
            ("production", "Producción"),
        ],
        default="staging",
        required=True,
    )
    active = fields.Boolean(default=True)

    # --- ODOO 19 STRICT ORM MODE: Nueva sintaxis de Constraints ---
    _unique_company = models.Constraint(
        "UNIQUE(company_id)", "Solo puede existir una configuración FELplex activa por compañía."
    )
