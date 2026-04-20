from odoo import fields, models
from odoo.exceptions import UserError


class FelplexCancelWizard(models.TransientModel):
    _name = "felplex.cancel.wizard"
    _description = "Wizard para anular DTE en FELplex"

    move_id = fields.Many2one("account.move", required=True)
    reason = fields.Char(
        string="Motivo de Anulación",
        required=True,
        help="Breve descripción de por qué se anula el documento (Exigido por SAT).",
    )

    def action_confirm_cancel(self):
        self.ensure_one()
        if len(self.reason) < 5:
            raise UserError("El motivo de anulación es muy corto. Sea más específico.")

        fel_service = self.env["felplex.service"]._get_for_company(self.move_id.company_id)
        if not fel_service:
            raise UserError("Servicio FELplex no configurado para esta compañía.")

        # El Runner se encarga de llamar a la API y cambiar los estados
        fel_service["service_runner"].cancel_document(
            self.move_id, self.reason, fel_service, self.env
        )

        # Una vez anulado en SAT, procedemos a cancelar la factura en Odoo nativamente
        self.move_id.button_cancel()

        return {"type": "ir.actions.act_window_close"}
