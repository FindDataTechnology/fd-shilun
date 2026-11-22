"""服务间无状态核验端点（task 2.3）：service-token 鉴权 + 三态输出。

全离线：FD_SHILUN_VERIFY_OFFLINE=1 让二级/三级不发起任何网络。断言端点
(a) 未配/错令牌一律 401（fail-closed），(b) 可解引用 pass、不可解引用被 block
并在 blocked_citation_ids 中列出，供 CaaS citation_gate 映射。
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from fd_shilun_api.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def _offline(monkeypatch):
    monkeypatch.setenv("FD_SHILUN_VERIFY_OFFLINE", "1")
    monkeypatch.setenv("FD_SHILUN_VERIFY_SERVICE_TOKEN", "svc-secret")
    yield


def _post(payload, token="svc-secret"):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return client.post("/api/v1/verify", json=payload, headers=headers)


def test_missing_token_rejected():
    assert _post({"text": "x"}, token=None).status_code == 401


def test_wrong_token_rejected():
    assert _post({"text": "x"}, token="nope").status_code == 401


def test_unconfigured_token_fails_closed(monkeypatch):
    monkeypatch.delenv("FD_SHILUN_VERIFY_SERVICE_TOKEN", raising=False)
    assert _post({"text": "x"}).status_code == 401


def test_resolvable_passes_unresolvable_blocks():
    payload = {
        "text": "有据论断[[cite:c1]] 无据论断[[cite:ghost]]。",
        "citations": [{"id": "c1", "kind": "gov_corpus", "meta": {"title": "T"}}],
        "mode": "enforce",
    }
    r = _post(payload)
    assert r.status_code == 200
    body = r.json()
    # 可解的那条 pass；ghost 不在 citations 里 → 不可解 → block
    assert "c1" not in body["blocked_citation_ids"]
    assert "ghost" in body["blocked_citation_ids"]
    # 处置后文本剥掉 block 锚点
    assert "[[cite:ghost]]" not in body["cleaned_text"]
    assert "counts" in body and "report" in body
