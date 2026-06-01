"""HTTP Basic Auth middleware."""

from __future__ import annotations

import base64
from functools import wraps

from flask import Response, request

from ssea.config import get_settings


def requires_auth(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        settings = get_settings()
        auth = request.authorization
        if not auth or auth.username != settings.dashboard_user or auth.password != settings.dashboard_password:
            return Response(
                "Authentication required",
                401,
                {"WWW-Authenticate": 'Basic realm="SSEA Dashboard"'},
            )
        return view(*args, **kwargs)

    return wrapped
