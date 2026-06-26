# infrastructure/db/raw_sql_adapter.py — ADAPTADOR FIRMADO (vector 1 §2.4)
#
# Este es el ÚNICO módulo del backend autorizado para contener SQL crudo
# (sqlalchemy.text, f-strings en queries, concatenación de strings SQL).
#
# La regla Ruff S608 (hardcoded-sql-expression) está BLOQUEADA en todo el resto del proyecto
# y permitida EXCLUSIVAMENTE aquí vía [tool.ruff.lint.per-file-ignores] en pyproject.toml.
# La regla de capas (import-linter) impide que domain/application importen sqlalchemy,
# reforzando el confinamiento: ningún SQL crudo puede escapar a capas de negocio.
#
# Uso: solo operaciones de bajo nivel que no pueden expresarse de forma segura con la ORM
# (p. ej. bulk-upserts complejos, queries de reporting con CTEs dinámicas).
# Para el CRUD estándar del dominio, usar el repositorio ORM en los adaptadores de infrastructure.
#
# Arnés 030/050 añadirá la implementación real cuando se necesite SQL crudo.
# Scaffold vacío de lógica de negocio (E4).

from __future__ import annotations

from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class RawSqlAdapter:
    """Adaptador firmado para SQL crudo.

    Confinado a src/infrastructure/db/raw_sql_adapter.py (per-file-ignores S608).
    El Arnés 030/050 implementará los métodos concretos cuando sean necesarios.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def execute_raw(self, sql: str, params: dict[str, Any] | None = None) -> Any:
        """Ejecuta una sentencia SQL cruda con parámetros nombrados (NUNCA f-strings sin sanear).

        Este método es el punto de entrada para SQL crudo; usa sqlalchemy.text() con
        parámetros nombrados — NUNCA concatenación de strings ni f-strings con datos del usuario.
        El adaptador firmado confina el riesgo; el caller valida los datos antes de llegar aquí.
        """
        # Ejemplo de uso seguro (SQL crudo parametrizado, no interpolado):
        # result = await self.execute_raw(
        #     "SELECT id FROM reservas WHERE apartamento_id = :apt_id",
        #     {"apt_id": apt_id}
        # )
        stmt = text(sql)
        result = await self._session.execute(stmt, params or {})
        return result
