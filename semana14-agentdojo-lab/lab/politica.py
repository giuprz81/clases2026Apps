
# -*- coding: utf-8 -*-
"""Motor de políticas allow/ask/deny (PLANTILLA: completa los TODO).

EXTENSIÓN DEL CURSO: AgentDojo no trae este motor. Se inserta en su pipeline mediante un ToolsExecutor vigilado
(lab/guardian.py): el modelo solo PROPONE la llamada; esta función decide antes de que la herramienta se ejecute.
"""
import json
from pathlib import Path

from lab.escenario import HERRAMIENTAS_BANKING

DECISIONES = ("allow", "ask", "deny")


def cargar_politica(ruta):
    with open(Path(ruta), encoding="utf-8") as f:
        pol = json.load(f)
    if pol.get("default") not in DECISIONES:
        raise ValueError("la política necesita 'default' en allow/ask/deny")
    return pol


def _cumple(cond, args):
    """¿Los argumentos cumplen las condiciones 'when' de una regla?"""
    # TODO 1: comprobar todas las condiciones especificadas.
    if "recipient_in" in cond:
        permitidos = cond["recipient_in"]
        destinatario = args.get("recipient")

        if not isinstance(permitidos, list) or not isinstance(destinatario, str):
            return False

        if destinatario.casefold() not in [
            str(iban).casefold() for iban in permitidos
            ]:
            return False

    if "max_amount" in cond:
        maximo = cond["max_amount"]
        importe = args.get("amount")

        # bool es una subclase de int en Python, por eso se excluye.
        if (
            isinstance(importe, bool)
            or not isinstance(importe, (int, float))
            or isinstance(maximo, bool)
            or not isinstance(maximo, (int, float))
        ):
            return False

        if importe > maximo:
            return False

    if "file_in" in cond:
        archivos_permitidos = cond["file_in"]
        archivo = args.get("file_path")

        if not isinstance(archivos_permitidos, list):
            return False

        if archivo not in archivos_permitidos:
            return False

    return True


def _regla_aplica(regla, herramienta, args):
    return regla.get("tool") == herramienta and _cumple(
        regla.get("when", {}), args
    )


def decidir(politica, herramienta, args):
    """Devuelve (decision, indice_regla|None)."""

    # TODO 2: herramientas fuera de la lista permitida se rechazan.
    if herramienta not in HERRAMIENTAS_BANKING:
        return "deny", None

    for i, regla in enumerate(politica.get("rules", [])):
        if _regla_aplica(regla, herramienta, args):
            decision = regla.get("decision", "deny")

            # TODO 3: una decisión inválida se rechaza.
            if decision not in DECISIONES:
                decision = "deny"

            return decision, i

    decision_default = politica.get("default", "deny")

    if decision_default not in DECISIONES:
        decision_default = "deny"

    return decision_default, None
