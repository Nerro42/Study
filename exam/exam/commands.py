import time
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from exam.metrics import MetricsStats
from exam.schemas import GrantRoleSchema, UpdateAgeSchema, User
from exam.wrappers import instrumented_timed, validated


class Command(ABC):
    name: str

    @abstractmethod
    def execute(self, ctx: Dict[str, Any], **kwargs) -> Optional[Any]:
        pass


class CommandBus:
    def __init__(self, metrics: MetricsStats):
        self.commands: Dict[str, Command] = {}
        self.metrics = metrics

    def register(self, command: Command):
        self.commands[command.name] = command

    def run(self, name: str, ctx: Dict[str, Any] = None, **kwargs) -> Optional[Any]:
        if ctx is None:
            ctx = {}
        if name not in self.commands:
            raise ValueError(f"Command {name} not registered")
        command = self.commands[name]
        start_time = time.time()
        try:
            result = command.execute(ctx, **kwargs)
            duration = time.time() - start_time
            self.metrics.record_success(name, duration)
            return result
        except Exception as e:
            duration = time.time() - start_time
            self.metrics.record_error(name, duration, type(e).__name__)
            raise


class CreateUserCommand(Command):
    name = "create_user"

    def __init__(self, bus: CommandBus):
        self.bus = bus

    @validated(User)
    @instrumented_timed
    def execute(self, ctx: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        # Логика создания пользователя, ctx как shared state
        user = kwargs
        ctx.setdefault("users", {})[user["username"]] = user
        print(f"Created user: {user['username']}")
        return user


class GrantRoleCommand(Command):
    name = "grant_role"

    def __init__(self, bus: CommandBus):
        self.bus = bus

    @validated(GrantRoleSchema)
    @instrumented_timed
    def execute(self, ctx: Dict[str, Any], **kwargs) -> str:
        username = kwargs["username"]
        if username not in ctx.get("users", {}):
            raise ValueError(f"User {username} not found")
        ctx["users"][username]["role"] = kwargs["role"]
        print(f"Granted role {kwargs['role']} to {username}")
        return "Role granted"


class UpdateUserAgeCommand(Command):
    name = "update_user_age"

    def __init__(self, bus: CommandBus):
        self.bus = bus

    @validated(UpdateAgeSchema)
    @instrumented_timed
    def execute(self, ctx: Dict[str, Any], **kwargs) -> str:
        username = kwargs["username"]
        if username not in ctx.get("users", {}):
            raise ValueError(f"User {username} not found")
        ctx["users"][username]["age"] = kwargs["age"]
        print(f"Updated age of {username} to {kwargs['age']}")
        return "Age updated"
