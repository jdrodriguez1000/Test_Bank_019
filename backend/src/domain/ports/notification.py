# domain/ports/notification.py — Puerto de notificación abstracto (evol-03, diferido)
# Previsto para evol-03 (recordatorios/notificaciones); canal UNRESOLVED (DEC-02).
# NO hay adaptador real en este scaffold (dropped[]). Solo el puerto previsto.
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class NotificationPayload:
    """Datos de una notificación a enviar."""
    recipient_email: str
    subject: str
    body: str


class NotificationPort(ABC):
    """Puerto abstracto de notificación (evol-03, diferido — DEC-02 UNRESOLVED).

    Adaptador real: pendiente de decidir canal (correo SES/Brevo/Resend u otro).
    No se andamia el adaptador ahora (dropped[]); el puerto queda previsto aquí.
    """

    @abstractmethod
    async def send(self, payload: NotificationPayload) -> None:
        """Envía una notificación al destinatario."""
        ...
