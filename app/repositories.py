from __future__ import annotations

import json
from pathlib import Path

from app.models import ClientContext, WarRoomRecord


class ClientRepository:
    def __init__(self, data_dir: str) -> None:
        self._path = Path(data_dir) / "clients.json"

    def get_client(self, client_id: str) -> ClientContext:
        payload = json.loads(self._path.read_text(encoding="utf-8"))
        for item in payload["clients"]:
            if item["client_id"] == client_id:
                return ClientContext.model_validate(item)
        raise KeyError(f"Client {client_id} not found")


class WarRoomRepository:
    def __init__(self, data_dir: str) -> None:
        self._path = Path(data_dir) / "war_rooms.json"
        self._path.parent.mkdir(parents=True, exist_ok=True)
        if not self._path.exists():
            self._path.write_text("[]", encoding="utf-8")

    def save(self, record: WarRoomRecord) -> None:
        current = json.loads(self._path.read_text(encoding="utf-8"))
        current.append(record.model_dump(mode="json"))
        self._path.write_text(json.dumps(current, indent=2), encoding="utf-8")
