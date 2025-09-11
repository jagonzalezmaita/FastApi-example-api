from slowapi import Limiter
from slowapi.util import get_remote_address

# Limiter global (default 100 req/min por IP). Aplica a todo
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])
