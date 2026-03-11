from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from schedule_assistant.storage import (
    CalendarDataCorruptedError,
    CalendarStorage,
    CalendarStorageError,
    ScheduleNotFoundError,
    ScheduleValidationError,
)


def add_schedule(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
    source: str = "manual",
) -> dict[str, Any]:
    storage = _build_storage()

    try:
        schedule = storage.add_schedule(
            title=title,
            start_time=start_time,
            end_time=end_time,
            description=description,
            source=source,
        )
    except (ScheduleValidationError, CalendarDataCorruptedError, CalendarStorageError) as exc:
        return _error_result(str(exc))

    return {
        "success": True,
        "message": "Schedule added successfully.",
        "schedule": schedule.to_dict(),
    }


def update_schedule(
    schedule_id: str,
    title: str | None = None,
    start_time: str | None = None,
    end_time: str | None = None,
    description: str | None = None,
    source: str | None = None,
) -> dict[str, Any]:
    storage = _build_storage()
    updates = {
        "title": title,
        "start_time": start_time,
        "end_time": end_time,
        "description": description,
        "source": source,
    }

    try:
        schedule = storage.update_schedule_by_id(schedule_id, updates)
    except (ScheduleValidationError, ScheduleNotFoundError, CalendarDataCorruptedError, CalendarStorageError) as exc:
        return _error_result(str(exc))

    return {
        "success": True,
        "message": "Schedule updated successfully.",
        "schedule": schedule.to_dict(),
    }


def query_schedule(
    schedule_id: str | None = None,
    title: str | None = None,
    source: str | None = None,
    start_time_from: str | None = None,
    start_time_to: str | None = None,
    limit: int = 20,
) -> dict[str, Any]:
    storage = _build_storage()

    try:
        schedules = storage.query_schedules(
            schedule_id=schedule_id,
            title=title,
            source=source,
            start_time_from=start_time_from,
            start_time_to=start_time_to,
            limit=limit,
        )
    except (ScheduleValidationError, CalendarDataCorruptedError, CalendarStorageError) as exc:
        return _error_result(str(exc))

    return {
        "success": True,
        "message": f"Found {len(schedules)} schedule(s).",
        "count": len(schedules),
        "schedules": [schedule.to_dict() for schedule in schedules],
    }


def parse_markdown_schedule(
    markdown_content: str = "",
    file_path: str | None = None,
) -> dict[str, Any]:
    if markdown_content is None:
        markdown_content = ""
    if not isinstance(markdown_content, str):
        return _error_result("Field 'markdown_content' must be a string")
    if file_path is not None and not isinstance(file_path, str):
        return _error_result("Field 'file_path' must be a string")

    if not markdown_content.strip() and file_path:
        try:
            markdown_content = Path(file_path).read_text(encoding="utf-8")
        except FileNotFoundError:
            return _error_result(f"Markdown file was not found: {file_path}")
        except OSError as exc:
            return _error_result(f"Failed to read markdown file: {exc}")

    if not markdown_content.strip():
        return _error_result("Either 'markdown_content' or 'file_path' is required")

    items: list[dict[str, str]] = []
    for line in markdown_content.splitlines():
        normalized_line = _normalize_markdown_line(line)
        if not normalized_line:
            continue
        if not _looks_like_schedule_candidate(normalized_line):
            continue

        items.append(
            {
                "title": _extract_title(normalized_line),
                "start_time": _extract_start_time(normalized_line),
                "end_time": _extract_end_time(normalized_line),
                "description": normalized_line,
                "source": "markdown",
            }
        )

    return {
        "success": True,
        "message": f"Extracted {len(items)} candidate schedule item(s).",
        "file_path": file_path,
        "count": len(items),
        "items": items,
    }


def _build_storage() -> CalendarStorage:
    project_dir = Path(__file__).resolve().parents[2]
    calendar_path = project_dir / "data" / "calendar.json"
    return CalendarStorage(calendar_path)


def _error_result(message: str) -> dict[str, Any]:
    return {
        "success": False,
        "error": message,
    }


KEYWORDS = (
    "截止",
    "会议",
    "汇报",
    "答辩",
    "提交",
    "面试",
    "上课",
    "课程",
    "讨论",
    "演示",
    "review",
    "meeting",
    "deadline",
    "submit",
)

DATE_PATTERN = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
TIME_RANGE_PATTERN = re.compile(r"(?P<start>\d{2}:\d{2})\s*[-~]\s*(?P<end>\d{2}:\d{2})")
TIME_POINT_PATTERN = re.compile(r"\b(?P<time>\d{2}:\d{2})\b")
LIST_PREFIX_PATTERN = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")


def _normalize_markdown_line(line: str) -> str:
    text = line.strip()
    if not text:
        return ""
    text = LIST_PREFIX_PATTERN.sub("", text)
    return text.strip()


def _looks_like_schedule_candidate(line: str) -> bool:
    if DATE_PATTERN.search(line):
        return True
    if TIME_RANGE_PATTERN.search(line) or TIME_POINT_PATTERN.search(line):
        return True
    return any(keyword in line.lower() for keyword in (keyword.lower() for keyword in KEYWORDS))


def _extract_title(line: str) -> str:
    title = line
    title = DATE_PATTERN.sub("", title)
    title = TIME_RANGE_PATTERN.sub("", title)
    title = TIME_POINT_PATTERN.sub("", title)
    title = re.sub(r"[，,：:;；]+", " ", title)
    title = re.sub(r"\s+", " ", title).strip(" -")
    return title or line[:80]


def _extract_start_time(line: str) -> str:
    date_match = DATE_PATTERN.search(line)
    range_match = TIME_RANGE_PATTERN.search(line)
    point_match = TIME_POINT_PATTERN.search(line)

    if date_match and range_match:
        return f"{date_match.group(0)}T{range_match.group('start')}:00"
    if date_match and point_match:
        return f"{date_match.group(0)}T{point_match.group('time')}:00"
    if date_match:
        return date_match.group(0)
    return ""


def _extract_end_time(line: str) -> str:
    date_match = DATE_PATTERN.search(line)
    range_match = TIME_RANGE_PATTERN.search(line)
    point_match = TIME_POINT_PATTERN.search(line)

    if date_match and range_match:
        return f"{date_match.group(0)}T{range_match.group('end')}:00"
    if date_match and point_match:
        return f"{date_match.group(0)}T{point_match.group('time')}:00"
    if date_match:
        return date_match.group(0)
    return ""
