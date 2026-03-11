from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from schedule_assistant.models import ScheduleItem


class CalendarStorageError(Exception):
    """Base exception for calendar storage errors."""


class CalendarDataCorruptedError(CalendarStorageError):
    """Raised when calendar.json cannot be parsed or has invalid structure."""


class ScheduleNotFoundError(CalendarStorageError):
    """Raised when a schedule id does not exist."""


class ScheduleValidationError(CalendarStorageError):
    """Raised when schedule input data is invalid."""


class CalendarStorage:
    def __init__(self, calendar_path: Path):
        self.calendar_path = calendar_path

    def read_all_schedules(self) -> list[ScheduleItem]:
        self._ensure_calendar_file()

        try:
            payload = json.loads(self.calendar_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise CalendarDataCorruptedError(
                f"Calendar JSON is corrupted: {exc.msg} (line {exc.lineno}, column {exc.colno})"
            ) from exc

        if not isinstance(payload, dict):
            raise CalendarDataCorruptedError("Calendar JSON root must be an object")

        schedules_raw = payload.get("schedules")
        if not isinstance(schedules_raw, list):
            raise CalendarDataCorruptedError("Calendar JSON must contain a 'schedules' list")

        schedules: list[ScheduleItem] = []
        for index, item in enumerate(schedules_raw):
            if not isinstance(item, dict):
                raise CalendarDataCorruptedError(f"Schedule item at index {index} must be an object")
            try:
                schedules.append(ScheduleItem.from_dict(item))
            except ValueError as exc:
                raise CalendarDataCorruptedError(f"Invalid schedule item at index {index}: {exc}") from exc

        return schedules

    def write_all_schedules(self, schedules: list[ScheduleItem]) -> None:
        self.calendar_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"schedules": [item.to_dict() for item in schedules]}
        self.calendar_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add_schedule(
        self,
        *,
        title: str,
        start_time: str,
        end_time: str,
        description: str = "",
        source: str = "manual",
    ) -> ScheduleItem:
        title = self._require_non_empty("title", title)
        start_time = self._require_non_empty("start_time", start_time)
        end_time = self._require_non_empty("end_time", end_time)
        description = self._normalize_text(description)
        source = self._normalize_text(source) or "manual"

        now = self._now()
        schedule = ScheduleItem(
            id=uuid4().hex,
            title=title,
            start_time=start_time,
            end_time=end_time,
            description=description,
            source=source,
            created_at=now,
            updated_at=now,
        )

        schedules = self.read_all_schedules()
        schedules.append(schedule)
        self.write_all_schedules(schedules)
        return schedule

    def update_schedule_by_id(self, schedule_id: str, updates: dict[str, object]) -> ScheduleItem:
        schedule_id = self._require_non_empty("schedule_id", schedule_id)
        allowed_fields = {"title", "start_time", "end_time", "description", "source"}

        normalized_updates: dict[str, str] = {}
        for key, value in updates.items():
            if key not in allowed_fields:
                continue
            if value is None:
                continue
            if not isinstance(value, str):
                raise ScheduleValidationError(f"Field '{key}' must be a string")
            if key in {"title", "start_time", "end_time"}:
                normalized_updates[key] = self._require_non_empty(key, value)
            else:
                normalized_updates[key] = self._normalize_text(value)

        if not normalized_updates:
            raise ScheduleValidationError("No valid fields provided for update")

        schedules = self.read_all_schedules()
        for index, schedule in enumerate(schedules):
            if schedule.id != schedule_id:
                continue

            data = schedule.to_dict()
            data.update(normalized_updates)
            data["updated_at"] = self._now()

            updated_schedule = ScheduleItem.from_dict(data)
            schedules[index] = updated_schedule
            self.write_all_schedules(schedules)
            return updated_schedule

        raise ScheduleNotFoundError(f"Schedule with id '{schedule_id}' was not found")

    def query_schedules(
        self,
        *,
        schedule_id: str | None = None,
        title: str | None = None,
        source: str | None = None,
        start_time_from: str | None = None,
        start_time_to: str | None = None,
        limit: int = 20,
    ) -> list[ScheduleItem]:
        if limit <= 0:
            raise ScheduleValidationError("Field 'limit' must be greater than 0")

        schedules = self.read_all_schedules()
        results: list[ScheduleItem] = []

        title_keyword = title.strip().lower() if isinstance(title, str) and title.strip() else None
        source_exact = source.strip() if isinstance(source, str) and source.strip() else None
        id_exact = schedule_id.strip() if isinstance(schedule_id, str) and schedule_id.strip() else None
        time_from = start_time_from.strip() if isinstance(start_time_from, str) and start_time_from.strip() else None
        time_to = start_time_to.strip() if isinstance(start_time_to, str) and start_time_to.strip() else None

        for schedule in schedules:
            if id_exact and schedule.id != id_exact:
                continue
            if title_keyword and title_keyword not in schedule.title.lower():
                continue
            if source_exact and schedule.source != source_exact:
                continue
            if time_from and schedule.start_time < time_from:
                continue
            if time_to and schedule.start_time > time_to:
                continue

            results.append(schedule)
            if len(results) >= limit:
                break

        return results

    def _ensure_calendar_file(self) -> None:
        self.calendar_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.calendar_path.exists():
            self.write_all_schedules([])

    @staticmethod
    def _now() -> str:
        return datetime.now().isoformat(timespec="seconds")

    @staticmethod
    def _normalize_text(value: str) -> str:
        return value.strip()

    def _require_non_empty(self, field_name: str, value: object) -> str:
        if not isinstance(value, str):
            raise ScheduleValidationError(f"Field '{field_name}' must be a string")
        normalized = value.strip()
        if not normalized:
            raise ScheduleValidationError(f"Field '{field_name}' is required")
        return normalized
