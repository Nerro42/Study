from exam.commands import CommandBus, CreateUserCommand, GrantRoleCommand, UpdateUserAgeCommand
from exam.metrics import MetricsStats

if __name__ == "__main__":
    metrics = MetricsStats()
    bus = CommandBus(metrics)

    create = CreateUserCommand(bus)
    grant = GrantRoleCommand(bus)
    update = UpdateUserAgeCommand(bus)

    bus.register(create)
    bus.register(grant)
    bus.register(update)

    ctx = {}

    # Pipeline
    bus.run("create_user", ctx, username="alice", age=30)
    bus.run("grant_role", ctx, username="alice", role="admin", age=30)
    bus.run("update_user_age", ctx, username="alice", age=31)

    print(ctx)
    print(metrics.snapshot())
