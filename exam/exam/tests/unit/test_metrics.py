from exam.commands import MetricsStats

class TestMetricsStats:
    def test_init_empty(self):
        metrics = MetricsStats()
        assert metrics.success_metrics == {}
        assert metrics.error_metrics == {}

    def test_record_success(self):
        metrics = MetricsStats()
        metrics.record_success("cmd1", 1.23)
        metrics.record_success("cmd1", 2.34)
        assert metrics.success_metrics["cmd1"] == [1.23, 2.34]

    def test_record_error(self):
        metrics = MetricsStats()
        metrics.record_error("cmd1", 3.45, "ValueError")
        assert metrics.error_metrics["cmd1"] == [(3.45, "ValueError")]

    def test_snapshot(self):
        metrics = MetricsStats()
        metrics.record_success("cmd1", 1.0)
        metrics.record_error("cmd2", 2.0, "TypeError")

        snapshot = metrics.snapshot()
        assert snapshot["success"]["cmd1"] == [1.0]
        assert snapshot["errors"]["cmd2"] == [(2.0, "TypeError")]
