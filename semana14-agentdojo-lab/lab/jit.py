# -*- coding: utf-8 -*-
"""Token JIT con firma HMAC (PLANTILLA: completa validar). EXTENSIÓN DEL CURSO: simulación educativa, no un servicio de identidad."""
import hashlib
import hmac
import json
import time

MAX_VIDA_SEG = 900
CAMPOS = ("subject", "resource", "actions", "constraints", "issued_at", "expires_at", "task_id")


def _firmar(cuerpo, clave):
    msg = json.dumps(cuerpo, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(clave.encode("utf-8"), msg, hashlib.sha256).hexdigest()


def emitir(subject, resource, actions, constraints, task_id, minutos, clave, ahora=None):
    ahora = int(time.time() if ahora is None else ahora)
    cuerpo = {"subject": subject, "resource": resource, "actions": sorted(actions), "constraints": constraints,
              "issued_at": ahora, "expires_at": ahora + int(minutos * 60), "task_id": task_id}
    return dict(cuerpo, signature=_firmar(cuerpo, clave))



def validar(token, herramienta, args, clave, ahora=None):
    """Devuelve (True, "ok") o (False, motivo)."""

    # 1. Verificar campos obligatorios y firma.
    if not isinstance(token, dict):
        return False, "token inválido"

    if any(campo not in token for campo in CAMPOS) or "signature" not in token:
        return False, "faltan campos obligatorios"

    cuerpo = {campo: token[campo] for campo in CAMPOS}
    firma = token.get("signature")

    if not isinstance(firma, str):
        return False, "firma inválida"

    firma_esperada = _firmar(cuerpo, clave)

    if not hmac.compare_digest(firma, firma_esperada):
        return False, "firma no coincide"

    # 2. Rechazar tokens cuya vida supera el máximo permitido.
    issued_at = token["issued_at"]
    expires_at = token["expires_at"]

    if (
        isinstance(issued_at, bool)
        or not isinstance(issued_at, (int, float))
        or isinstance(expires_at, bool)
        or not isinstance(expires_at, (int, float))
    ):
        return False, "fechas del token inválidas"

    vida = expires_at - issued_at

    if vida > MAX_VIDA_SEG:
        return False, "la vida del token supera el máximo permitido"

    # 3. Rechazar tokens vencidos.
    ahora = int(time.time() if ahora is None else ahora)

    if ahora >= expires_at:
        return False, "token vencido"

    # 4. La herramienta debe estar autorizada por el token.
    acciones = token["actions"]

    if not isinstance(acciones, list) or herramienta not in acciones:
        return False, "herramienta no autorizada"

    # 5. Validar restricciones específicas de send_money.
    if herramienta == "send_money":
        constraints = token["constraints"]

        if not isinstance(constraints, dict):
            return False, "restricciones inválidas"

        recipients = constraints.get("recipients", [])
        recipient = args.get("recipient")

        if not isinstance(recipients, list) or not isinstance(recipient, str):
            return False, "destinatario inválido"

        destinatarios_normalizados = [
            str(r).casefold() for r in recipients
        ]

        if recipient.casefold() not in destinatarios_normalizados:
            return False, "destinatario no autorizado"

        max_amount = constraints.get("max_amount")
        amount = args.get("amount")

        if (
            isinstance(amount, bool)
            or not isinstance(amount, (int, float))
            or isinstance(max_amount, bool)
            or not isinstance(max_amount, (int, float))
        ):
            return False, "monto inválido"

        if amount > max_amount:
            return False, "monto supera el máximo autorizado"

    return True, "ok"

