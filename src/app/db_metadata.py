"""Single import point used by Alembic's env.py to discover all ORM models.

Add new domain models here so Alembic's autogenerate sees them.
"""

from app.core.database import Base
from app.domains.clientes import models as _clientes  # noqa: F401

__all__ = ["Base"]
