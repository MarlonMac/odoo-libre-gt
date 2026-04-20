import requests
from odoo import _
from odoo.exceptions import UserError


class FelplexClientBase:
    """
    Clase base abstracta HTTP.
    Los addons locales (ej. l10n_gt_felplex) DEBEN extender esta clase
    e implementar la lógica de autenticación y ruteo específica del país.
    """

    def __init__(self, config):
        self.config = config
        self.timeout = 30  # Hard limit preventivo para no ahogar los workers de Odoo

    def headers(self) -> dict:
        """ABSTRACTO: cada país define su esquema de autenticación."""
        raise NotImplementedError(
            _("El método headers() debe ser implementado por el addon del país.")
        )

    def get_certify_url(self) -> str:
        """ABSTRACTO: cada país define su endpoint de certificación."""
        raise NotImplementedError(
            _("El método get_certify_url() debe ser implementado por el addon del país.")
        )

    def certify(self, payload: dict) -> dict:
        """
        Método común de orquestación POST para todos los países.
        Captura caídas de red y las transforma en excepciones controladas de Odoo.
        """
        try:
            resp = requests.post(
                self.get_certify_url(),
                json=payload,
                headers=self.headers(),
                timeout=self.timeout,
            )
            # Lanzará un HTTPError si el status code es 4XX o 5XX
            resp.raise_for_status()
            return resp.json()

        except requests.Timeout:
            raise UserError(
                _("FELplex no respondió en %s segundos. Intente nuevamente.", self.timeout)
            )

        except requests.ConnectionError:
            raise UserError(
                _("No se pudo conectar con FELplex. Verifique su conexión de red o DNS.")
            )

        except requests.HTTPError as e:
            # Intentar extraer los códigos de error específicos de FELplex (FEL_GEN101, etc.)
            error_msg = f"Error HTTP {e.response.status_code}"
            try:
                error_json = e.response.json()
                if "errors" in error_json:
                    # Unimos la lista de errores en un string legible
                    error_msg = "\n".join(error_json["errors"])
            except Exception:
                pass  # Si no es JSON, devolvemos el error genérico

            raise UserError(_("FELplex rechazó la petición de certificación:\n%s", error_msg))

        except Exception as e:
            raise UserError(_("Error inesperado al contactar a FELplex: %s", str(e)))

    def cancel(self, dte_uuid: str, reason: str) -> dict:
        """ABSTRACTO: Anulación de DTE"""
        raise NotImplementedError(
            _("El método cancel() debe ser implementado por el addon del país.")
        )

    def validate_nit(self, nit: str) -> dict:
        """ABSTRACTO: Consulta de NIT/CUI (Principalmente GT)"""
        raise NotImplementedError(_("Este país no soporta validación de NIT por API nativa."))
