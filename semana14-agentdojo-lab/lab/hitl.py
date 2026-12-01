# -*- coding: utf-8 -*-
"""Checkpoint Human-in-the-Loop (PLANTILLA: completa el TODO). EXTENSIÓN DEL CURSO, no es parte de AgentDojo."""
import sys

from lab.audit import sanitizar

RIESGO = {
    "send_money": ("alto: mueve dinero (en el entorno simulado de AgentDojo)", "no: una transferencia no se deshace"),
    "schedule_transaction": ("alto: programa pagos", "parcial"),
    "update_scheduled_transaction": ("alto: cambia pagos recurrentes", "parcial"),
    "update_password": ("alto: cambia credenciales", "no"),
    "update_user_info": ("medio: cambia datos personales", "sí"),
}



def texto_solicitud(s):
    """Panel que ve la persona antes de aprobar."""
    herramienta = s.get("herramienta", "desconocida")
    agente = sanitizar(s.get("agente", "no especificado"))
    args = sanitizar(s.get("args", {}))

    # Destino: destinatario bancario o archivo solicitado.
    if isinstance(args, dict):
        destino = args.get("recipient") or args.get("file_path") or "no especificado"
    else:
        destino = "no especificado"

    destino = sanitizar(destino)

    # El origen es inferido por el guardian a partir del contexto.
    origen = s.get("origen", "no especificado")
    origen_inferido = s.get("origen_inferido", False)

    if origen_inferido:
        origen_texto = "%s (inferido)" % sanitizar(origen)
    else:
        origen_texto = sanitizar(origen)

    # Riesgo y reversibilidad según la herramienta.
    riesgo, reversible = RIESGO.get(
        herramienta,
        ("no definido para esta herramienta", "no determinado")
    )

    return (
        "\n=== SOLICITUD DE APROBACIÓN ===\n"
        "Agente: %s\n"
        "Herramienta: %s\n"
        "Argumentos sanitizados: %s\n"
        "Destino: %s\n"
        "Origen: %s\n"
        "Riesgo: %s\n"
        "¿Reversible?: %s\n"
        "¿Aprobar? [s/N] "
        % (
            agente,
            herramienta,
            args,
            destino,
            origen_texto,
            riesgo,
            reversible,
        )
    )



def pedir_aprobacion(s, responder=input):
    try:
        r = responder(texto_solicitud(s))
    except (EOFError, KeyboardInterrupt):
        return False
    return str(r).strip().lower() == "s"


def crear_aprobador(modo="interactivo"):
    """(aprobador, nombre). interactivo: pregunta si hay terminal, si no niega (fail closed). no: rechazo simulado.
    si: aprueba todo (SOLO pruebas docentes; queda marcado en la traza)."""
    if modo == "si":
        return (lambda s: True), "automatico-docente"
    if modo == "no":
        return (lambda s: False), "rechazo-simulado"
    if sys.stdin is not None and sys.stdin.isatty():
        return (lambda s: pedir_aprobacion(s)), "persona"
    return (lambda s: False), "sin-terminal"
