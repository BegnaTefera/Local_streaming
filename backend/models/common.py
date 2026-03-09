from __future__ import annotations

from typing import Any

from bson import ObjectId
from pydantic.functional_validators import BeforeValidator
from typing_extensions import Annotated


def _to_str_object_id(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, ObjectId):
        return str(v)
    return str(v)


ObjectIdStr = Annotated[str, BeforeValidator(_to_str_object_id)]
