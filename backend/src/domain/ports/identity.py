# domain/ports/identity.py — Puerto de identidad/auth (D-A: jwt_backend + magic_link_otp)
# PUERTO ABSTRACTO — sin implementación. El adaptador vive en infrastructure/auth/.
# Scaffold vacío de lógica de negocio; el Arnés 030/050 llenará los casos de uso de auth.
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class OTPRequest:
    """Solicitud de enlace/código OTP para magic-link login."""
    email: str
    apartment_id: str


@dataclass(frozen=True)
class AuthToken:
    """Token JWT de sesión emitido tras verificar el OTP."""
    access_token: str
    token_type: str = "bearer"  # noqa: S105 — tipo de token, no una contraseña


class IdentityPort(ABC):
    """Puerto abstracto de identidad.

    El backend emite el JWT de sesión (D-A: jwt_backend).
    El factor de autenticación es magic_link_otp (enlace/código por correo).
    La implementación concreta vive en infrastructure/auth/jwt_adapter.py.
    """

    @abstractmethod
    async def send_otp(self, request: OTPRequest) -> None:
        """Envía un OTP al correo asociado al apartamento."""
        ...

    @abstractmethod
    async def verify_otp(self, email: str, otp_code: str) -> AuthToken:
        """Verifica el OTP y emite el JWT de sesión."""
        ...

    @abstractmethod
    async def validate_token(self, token: str) -> dict[str, object]:
        """Valida el JWT y retorna los claims (user_id, role, apartment_id)."""
        ...
