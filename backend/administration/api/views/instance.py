import os
import re

from ninja import Router, Schema

instance_router = Router(tags=["Instance"])

DEFAULT_COLOR = "#06966A"
_HEX_COLOR = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


class InstanceOut(Schema):
    name: str
    color: str


def get_instance_identity() -> InstanceOut:
    """
    Read this deployment's display identity from the environment.

    Identity lives in env vars rather than the database on purpose: the
    database travels with backups, so restoring one person's backup into
    another person's instance would otherwise carry the wrong name across.

    Returns:
        InstanceOut: name (blank when unset) and a validated hex colour.
    """
    name = os.environ.get("INSTANCE_NAME", "").strip()[:40]
    color = os.environ.get("INSTANCE_COLOR", "").strip()
    if not _HEX_COLOR.match(color):
        color = DEFAULT_COLOR
    return InstanceOut(name=name, color=color)


@instance_router.get("/", response=InstanceOut, auth=None)
def instance_identity(request):
    """
    Public, so the login page can show which instance you are signing in to.

    Args:
        request (HttpRequest): The HTTP request object.

    Returns:
        InstanceOut: the instance name and colour.
    """
    return get_instance_identity()
