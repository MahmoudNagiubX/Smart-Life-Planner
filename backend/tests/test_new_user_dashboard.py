import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from app.models.user import UserSettings
from app.repositories import user_repository
from app.schemas.settings import DEFAULT_DASHBOARD_WIDGETS


def test_new_user_starts_with_the_default_dashboard():
    db = SimpleNamespace(add=Mock(), flush=AsyncMock(), commit=AsyncMock(), refresh=AsyncMock())
    asyncio.run(user_repository.create_user(db, "new@example.com", "New User", "hash"))
    settings = [c.args[0] for c in db.add.call_args_list if isinstance(c.args[0], UserSettings)]
    assert settings[0].dashboard_widgets == DEFAULT_DASHBOARD_WIDGETS
