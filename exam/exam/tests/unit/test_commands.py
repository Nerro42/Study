import pytest
from pydantic import ValidationError

from exam.commands import (
    CommandBus,
    CreateUserCommand,
    GrantRoleCommand,
    MetricsStats,
    UpdateUserAgeCommand,
)


@pytest.fixture
def fresh_bus():
    metrics = MetricsStats()
    bus = CommandBus(metrics)
    return bus, metrics


class TestCommands:
    def test_create_user(self, fresh_bus):
        bus, metrics = fresh_bus
        ctx = {}

        cmd = CreateUserCommand(bus)
        bus.register(cmd)

        result = bus.run("create_user", ctx, username="alice123", age=30)

        assert result["username"] == "alice123"
        assert ctx["users"]["alice123"]["age"] == 30
        assert len(metrics.success_metrics["create_user"]) == 2

    def test_grant_role_nonexistent_user(self, fresh_bus):
        bus, metrics = fresh_bus
        ctx = {}

        cmd = GrantRoleCommand(bus)
        bus.register(cmd)

        with pytest.raises(ValueError, match="not found"):
            bus.run("grant_role", ctx, username="bob", role="user")

        assert len(metrics.error_metrics["grant_role"]) == 2

    def test_update_age_nonexistent_user(self, fresh_bus):
        bus, metrics = fresh_bus
        ctx = {}

        cmd = UpdateUserAgeCommand(bus)
        bus.register(cmd)

        with pytest.raises(ValueError, match="not found"):
            bus.run("update_user_age", ctx, username="bob", age=40)

        assert len(metrics.error_metrics["update_user_age"]) == 2

    def test_full_pipeline(self, fresh_bus):
        bus, metrics = fresh_bus
        ctx = {}

        create_cmd = CreateUserCommand(bus)
        grant_cmd = GrantRoleCommand(bus)
        update_cmd = UpdateUserAgeCommand(bus)

        bus.register(create_cmd)
        bus.register(grant_cmd)
        bus.register(update_cmd)

        bus.run("create_user", ctx, username="alice123", age=30)
        bus.run("grant_role", ctx, username="alice123", role="admin")
        bus.run("update_user_age", ctx, username="alice123", age=31)

        user = ctx["users"]["alice123"]
        assert user["username"] == "alice123"
        assert user["age"] == 31
        assert user["role"] == "admin"

        assert len(metrics.success_metrics["create_user"]) == 2
        assert len(metrics.success_metrics["grant_role"]) == 2
        assert len(metrics.success_metrics["update_user_age"]) == 2

    def test_pipeline_with_validation_error(self, fresh_bus):
        bus, metrics = fresh_bus
        ctx = {}

        cmd = CreateUserCommand(bus)
        bus.register(cmd)

        with pytest.raises(ValidationError):
            bus.run("create_user", ctx, username="ab", age=25)

        assert len(metrics.error_metrics["create_user"]) == 1
