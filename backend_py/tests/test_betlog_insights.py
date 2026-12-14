import io
import json
from urllib.error import HTTPError

import pytest
from fastapi import HTTPException

from optimus_api import knowledge, tools
from optimus_api.config import Settings


def test_betlog_insight_summarizes_full_history_once_per_bet(monkeypatch):
    combo = dict(betId="private-id", date="2026-03-01", legs=2, stake=10, returnAmount=25, status="Won")
    rows = [dict(combo, selection="private selection"), combo]
    rows.extend(dict(combo, betId=str(i), date=f"2025-{i:02}-01", legs=1,
                     stake=2, returnAmount=0, status="Open") for i in range(1, 13))

    def respond(system, user, settings, max_tokens):
        assert "private" not in user
        summary = json.loads(user)["summary"]
        assert summary["overall"] == {
            "bets": 13, "stake": 34, "returns": 25, "profit": -9, "maxStake": 10,
            "open": 12, "settledProfit": 15, "wins": 1,
        }
        assert summary["multiLeg"]["bets"] == 1
        assert summary["singleLeg"]["bets"] == 12
        assert len(summary["recentMonths"]) == 12
        assert "2025-01" not in summary["recentMonths"]
        assert summary["recentMonths"]["2026-03"]["profit"] == 15
        return "Insight"

    monkeypatch.setattr(tools, "fetch_anthropic_message", respond)
    result = tools.analyze_betlog_performance(rows, Settings(_env_file=None))
    assert result["sourceRecordCount"] == len(rows)
    assert result["insight"] == "Insight"


@pytest.mark.parametrize("body,expected", [
    (b'{"error":{"message":"prompt is too long"}}', "prompt is too long"),
    (b"<html>proxy failure</html>", "HTTP 400"),
])
def test_anthropic_http_error(monkeypatch, body, expected):
    def reject(request, timeout):
        raise HTTPError(request.full_url, 400, "Bad Request", {}, io.BytesIO(body))

    monkeypatch.setattr(knowledge.urllib.request, "urlopen", reject)
    with pytest.raises(HTTPException) as error:
        knowledge.fetch_anthropic_message("system", "user", Settings(_env_file=None))
    assert expected in error.value.detail
    assert "Knowledge Expert" not in error.value.detail
    assert "<html>" not in error.value.detail
