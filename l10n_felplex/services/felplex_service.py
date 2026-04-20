from odoo import api, models

# Diccionario en memoria para registrar
# implementaciones de cada país al cargar el módulo
_COUNTRY_IMPLEMENTATIONS = {}


def register_country(country_code, client_class, mapper_class, validator_class, runner_class):
    """Los addons locales (ej. l10n_gt_felplex)
    llaman a esto en su __init__.py"""
    _COUNTRY_IMPLEMENTATIONS[country_code] = {
        "client": client_class,
        "mapper": mapper_class,
        "validator": validator_class,
        "service_runner": runner_class,
    }


class FelplexService(models.AbstractModel):
    _name = "felplex.service"
    _description = "Orquestador Multi-País FELplex"

    @api.model
    def _get_for_company(self, company):
        country_code = company.country_id.code
        if country_code not in _COUNTRY_IMPLEMENTATIONS:
            return None

        config = self.env["felplex.company.config"].search(
            [("company_id", "=", company.id), ("active", "=", True)], limit=1
        )

        if not config:
            return None

        impl = _COUNTRY_IMPLEMENTATIONS[country_code]

        return {
            "client": impl["client"](config),
            "mapper": impl["mapper"](),
            "validator": impl["validator"](),
            "service_runner": impl["service_runner"](),
            "config": config,
        }
