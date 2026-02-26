from unittest.mock import Mock

import pytest
from exam.commands import Command, CommandBus, MetricsStats


class TestCommandBus:
    @pytest.fixture
    def bus(self):
        metrics = MetricsStats()
        return CommandBus(metrics), metrics

    def test_register(self, bus):
        bus_instance, _ = bus
        mock_cmd = Mock(spec=Command)
        mock_cmd.name = "test"
        bus_instance.register(mock_cmd)
        assert "test" in bus_instance.commands

    def test_run_success(self, bus):
        bus_instance, metrics = bus
        mock_cmd = Mock(spec=Command)
        mock_cmd.name = "test"
        mock_cmd.execute.return_value = "result"
        bus_instance.register(mock_cmd)

        result = bus_instance.run("test", {"key": "value"}, param=42)
        assert result == "result"
        mock_cmd.execute.assert_called_once_with({"key": "value"}, param=42)
        assert len(metrics.success_metrics["test"]) == 1

    def test_run_unknown_command(self, bus):
        bus_instance, _ = bus
        with pytest.raises(ValueError, match="not registered"):
            bus_instance.run("unknown")

    def test_run_error_records_metrics(self, bus):
        bus_instance, metrics = bus
        mock_cmd = Mock(spec=Command)
        mock_cmd.name = "test"
        mock_cmd.execute.side_effect = ValueError("boom")
        bus_instance.register(mock_cmd)

        with pytest.raises(ValueError):
            bus_instance.run("test")
        assert len(metrics.error_metrics["test"]) == 1
