from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class ScheduleItem:
    id: str
    title: str
    start_time: str
    end_time: str
    description: str
    source: str
    created_at: str
    updated_at: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "ScheduleItem":
        required_fields = (
            "id",
            "title",
            "start_time",
            "end_time",
            "description",
            "source",
            "created_at",
            "updated_at",
        )

        missing = [field for field in required_fields if field not in data]
        if missing:
            missing_text = ", ".join(missing)
            raise ValueError(f"Schedule item is missing fields: {missing_text}")

        normalized: dict[str, str] = {}
        for field in required_fields:
            value = data[field]
            if not isinstance(value, str):
                raise ValueError(f"Schedule field '{field}' must be a string")
            normalized[field] = value

        return cls(**normalized)
