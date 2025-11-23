from __future__ import annotations
from typing import Optional, Dict, Any, List
import base64, json
from bson import ObjectId

def encode_cursor(cursor_obj: Dict[str, Any]) -> str:
    raw = json.dumps(cursor_obj, default=str)
    return base64.urlsafe_b64encode(raw.encode()).decode()

def decode_cursor(cursor: Optional[str]) -> Optional[Dict[str, Any]]:
    if not cursor:
        return None
    try:
        raw = base64.urlsafe_b64decode(cursor.encode()).decode()
        return json.loads(raw)
    except Exception:
        return None
