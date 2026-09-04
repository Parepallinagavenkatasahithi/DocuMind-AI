import pytest
from app.models.organization import WorkspaceRole


def test_workspace_roles():
    roles = [r.value for r in WorkspaceRole]
    assert "OWNER" in roles
    assert "ADMIN" in roles
    assert "EDITOR" in roles
    assert "VIEWER" in roles
