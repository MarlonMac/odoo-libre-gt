=========================
FELplex - Módulo Base EDI
=========================

Este módulo proporciona el framework base y la arquitectura central para integrar 
Odoo 19 CE con el proveedor de facturación electrónica FELplex en múltiples países 
de Latinoamérica (Guatemala, El Salvador, etc.).

**Importante:** Este módulo por sí solo *no hace nada*. Es una dependencia técnica 
(Base) que orquesta la comunicación. Requiere la instalación de un módulo local 
(addon) específico del país, por ejemplo: ``l10n_gt_felplex``.

**Índice**

1. `Características Principales`_
2. `Instalación`_
3. `Configuración`_
4. `Uso`_
5. `Arquitectura para Desarrolladores`_
6. `Problemas Conocidos / Hoja de Ruta`_
7. `Créditos`_

Características Principales
===========================

* Soporte Multicompañía estricto (una API key por compañía).
* Hook de certificación pre-``action_post`` para asegurar la atomicidad de la base de datos de Odoo.
* Almacenamiento de URL pública del documento en lugar de saturar la BD con archivos PDF.
* Captura de errores de red y de API convertidos a excepciones nativas de Odoo (``UserError``).

Instalación
===========

Para instalar este módulo, simplemente agréguelo a su directorio de *addons* y 
ejecute la instalación desde la interfaz de Odoo. Asegúrese de instalar también 
el addon correspondiente a su país.

Configuración
=============

Una vez instalado junto con el addon de su país:

1. Vaya a *Contabilidad > Configuración > FELplex*.
2. Seleccione la Compañía.
3. Ingrese su *API Key* proporcionada por FELplex.
4. Seleccione el entorno (*Staging* o *Producción*).

Uso
===

El proceso es totalmente transparente para el usuario final:

1. Cree una factura de cliente de manera habitual.
2. Haga clic en *Confirmar*.
3. El módulo interceptará la confirmación, validará los datos, enviará el JSON a FELplex, y si es exitoso, Odoo confirmará la factura.
4. Podrá ver el botón "Ver DTE" para abrir el PDF certificado.

Arquitectura para Desarrolladores
=================================

Este módulo utiliza un patrón de Registro/Fábrica para mantener el código limpio. 
Para agregar un nuevo país, cree un módulo (ej. ``l10n_sv_felplex``) y en el 
``__init__.py`` registre sus clases extendidas::

    from odoo.addons.l10n_felplex.services.felplex_service import register_country

    register_country(
        'SV', 
        SVFelplexClient, 
        SVFelplexMapper, 
        SVFelplexValidator, 
        SVFelplexRunner
    )

Problemas Conocidos / Hoja de Ruta
==================================

* **Timeout Síncrono:** Actualmente la certificación es síncrona. Si FELplex experimenta alta latencia, los workers de Odoo podrían encolarse. Está en la hoja de ruta mover esto a un esquema asíncrono con ``queue_job`` de la OCA para grandes volúmenes de emisión.
* **Anulaciones:** El orquestador de anulaciones requiere soporte de wizards locales por país.

Créditos
========

Autores
-------

* Marlon Macario - IQ7

Mantenedores
------------

Este módulo es mantenido por el equipo de desarrollo interno, adhiriéndose 
a los más altos estándares de la comunidad OCA.