from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request, HTTPException
from starlette.status import HTTP_429_TOO_MANY_REQUESTS

limiter = Limiter(key_func=get_remote_address)


async def rate_limit_dependency(request: Request):
    # this function can be used with Depends in routes
    try:
        await limiter.limit("5/minute")(request)
    except HTTPException as e:
        raise HTTPException(status_code=HTTP_429_TOO_MANY_REQUESTS, detail="Too many requests")
