from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    felplex_document_ids = fields.One2many(
        "felplex.document", "move_id", string="Documentos FELplex"
    )

    felplex_state = fields.Selection(
        related="felplex_document_ids.state", string="Estado FELplex", store=False
    )

    fel_document_url = fields.Char(related="felplex_document_ids.document_url", string="Ver DTE")

    def action_post(self):
        """
        Override estratégico: certificar con FELplex ANTES de bloquear la factura.
        Si la validación o el request fallan y arrojan UserError, Odoo hace rollback
        y la factura jamás sale de estado 'draft'.
        """
        for move in self:
            if not move._should_certify_fel():
                continue

            fel_service = self.env["felplex.service"]._get_for_company(move.company_id)
            if not fel_service:
                continue  # Sin configuración, flujo estándar de Odoo.

            # 1. Validación Estricta (Lanza UserError si faltan datos)
            fel_service["validator"].validate_pre_certify(move)

            # 2. Orquestación y Certificación (Lanza UserError si falla API)
            # Pasamos self.env para que el servicio instancie modelos si lo requiere
            fel_service["service_runner"].certify_invoice(move, fel_service, self.env)

        return super().action_post()

    def _should_certify_fel(self):
        """Hook para ser extendido por los módulos locales."""
        return self.move_type in (
            "out_invoice",
            "out_refund",
        ) and self.company_id.country_id.code in ("GT", "SV")
