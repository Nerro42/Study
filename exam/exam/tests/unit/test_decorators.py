from unittest.mock import patch

import pytest
from exam.commands import (
    Command,
    CommandBus,
    CreateUserCommand,
    GrantRoleCommand,
    GrantRoleSchema,
    MetricsStats,
)
from pydantic import ValidationError
from exam.schemas import User
from exam.wrappers import validated


class TestDecorators:
    def test_validated_success(self):
        class TestCommand(Command):
            name = "test"

            @validated(User)
            def execute(self, ctx, **kwargs):
                return kwargs["username"]

        cmd = TestCommand()
        result = cmd.execute({}, username="alice123", age=25)
        assert result == "alice123"

    def test_validated_username_too_short(self):
        class TestCommand(Command):
            name = "test"

            @validated(User)
            def execute(self, ctx, **kwargs):
                return True

        cmd = TestCommand()
        with pytest.raises(ValidationError):
            cmd.execute({}, username="ab", age=25)

    def test_validated_age_out_of_range(self):
        class TestCommand(Command):
            name = "test"

            @validated(User)
            def execute(self, ctx, **kwargs):
                return True

        cmd = TestCommand()
        with pytest.raises(ValidationError):
            cmd.execute({}, username="alice", age=150)

    def test_validated_grant_role(self):
        class TestCommand(Command):
            name = "test"

            @validated(GrantRoleSchema)
            def execute(self, ctx, **kwargs):
                return kwargs

        cmd = TestCommand()
        result = cmd.execute({}, username="alice", role="admin")
        assert result["role"] == "admin"


class TestInstrumentedTimed:
    @pytest.fixture
    def bus_and_metrics(self):
        metrics = MetricsStats()
        bus = CommandBus(metrics)
        return bus, metrics

    @patch('time.time')
    def test_timing_success(self, mock_time, bus_and_metrics):
        bus, metrics = bus_and_metrics
        cmd = CreateUserCommand(bus)
        bus.register(cmd)
        
        mock_time.side_effect = [1000.0, 1000.05, 1000.1, 1000.15, 1000.2]
        
        bus.run("create_user", {}, username="test", age=20)
        
        assert len(metrics.success_metrics["create_user"]) == 2
        durations = metrics.success_metrics["create_user"]
        assert any(0.05 <= d <= 0.06 for d in durations)

    @patch('time.time')
    def test_timing_error(self, mock_time, bus_and_metrics):
        bus, metrics = bus_and_metrics
        cmd = GrantRoleCommand(bus)
        bus.register(cmd)
        
        mock_time.side_effect = [2000.0, 2000.1, 2000.2, 2000.3]
        
        with pytest.raises(ValueError, match="not found"):
            bus.run("grant_role", {}, username="nonexistent", role="admin")
        
        assert len(metrics.error_metrics["grant_role"]) == 2
        assert metrics.error_metrics["grant_role"][0][1] == "ValueError"

