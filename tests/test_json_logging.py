from __future__ import annotations

import json
import logging

from evaldojo.adapters.json_logging import JsonFormatter


def _record(**extra: object) -> logging.LogRecord:
    record = logging.LogRecord(
        "evaldojo", logging.WARNING, __file__, 1, "bonjour %s", ("toi",), None
    )
    record.created = 0.0
    for name, value in extra.items():
        setattr(record, name, value)
    return record


def test_formatter_writes_one_utc_json_line() -> None:
    line = JsonFormatter().format(_record(event="test"))

    assert "\n" not in line
    assert json.loads(line) == {
        "ts": "1970-01-01T00:00:00+00:00",
        "level": "WARNING",
        "logger": "evaldojo",
        "message": "bonjour toi",
        "event": "test",
    }


def test_formatter_masks_secret_named_fields() -> None:
    payload = json.loads(
        JsonFormatter().format(
            _record(api_key="sk-1", ANTHROPIC_API_KEY="sk-2", auth_token="t", model="m")
        )
    )

    assert payload["api_key"] == "***"
    assert payload["ANTHROPIC_API_KEY"] == "***"
    assert payload["auth_token"] == "***"
    assert payload["model"] == "m"
