import time
from functools import wraps
from typing import Any, Dict


def validated(schema):
    def decorator(func):
        @wraps(func)
        def wrapper(self, ctx: Dict[str, Any], **kwargs):
            validated_data = schema(**kwargs)
            return func(self, ctx, **validated_data.model_dump())
        return wrapper
    return decorator


def instrumented_timed(func):
    @wraps(func)
    def wrapper(self, ctx, **kwargs):
        start = time.time()
        try:
            result = func(self, ctx, **kwargs)
            duration = time.time() - start
            self.bus.metrics.record_success(self.name, duration)
            return result
        except Exception as e:
            duration = time.time() - start
            self.bus.metrics.record_error(self.name, duration, type(e).__name__)
            raise

    return wrapper
