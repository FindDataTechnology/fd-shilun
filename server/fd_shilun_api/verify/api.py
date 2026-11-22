"""引用核验的服务间入口（openspec: strengthen-caas-serious-text / task 2.3）。

把既有的无状态三级核验引擎（``verify_text``）暴露成一个**不绑 project、不绑用户 JWT**
的 HTTP 端点，供 CaaS（服务间）调用：给定一组 citation（id + meta/kind）与正文，
返回三态报告与按模式处置后的文本。

鉴权：服务间共享令牌 ``FD_SHILUN_VERIFY_SERVICE_TOKEN``（Bearer 恒时比较）。未配置
该变量时端点一律 401（fail-closed）——不因「方便」放开。它不写任何 project 数据，
只做计算，因此不需要租户身份。
"""

from __future__ import annotations

import hmac
import os
from typing import Any, Literal

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from .service import verify_text
from .authentic import HttpMetadataResolver

router = APIRouter(prefix="/api/v1/verify", tags=["verify"])


class CitationIn(BaseModel):
    id: str = Field(min_length=1)
    kind: str = "openalex"
    meta: dict[str, Any] = Field(default_factory=dict)


class VerifyRequest(BaseModel):
    text: str
    citations: list[CitationIn] = Field(default_factory=list)
    mode: Literal["off", "shadow", "enforce"] | None = None


def _require_service(authorization: str | None) -> None:
    expected = os.environ.get("FD_SHILUN_VERIFY_SERVICE_TOKEN", "").strip()
    if not expected:
        raise HTTPException(401, "verify service token not configured")
    token = ""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    if not hmac.compare_digest(token, expected):
        raise HTTPException(401, "invalid service credential")


@router.post("")
def post_verify(req: VerifyRequest, authorization: str | None = Header(default=None)) -> dict:
    """无状态三级引用核验：返回三态报告 + 处置后文本，供 CaaS citation_gate 消费。"""
    _require_service(authorization)
    cit_dicts = [{"id": c.id, "kind": c.kind, "meta": c.meta} for c in req.citations]
    outcome = verify_text(req.text, cit_dicts, mode=req.mode, resolver=HttpMetadataResolver())
    report = outcome.report
    return {
        "report": report.model_dump(mode="json"),
        "cleaned_text": outcome.cleaned_text,
        "annotations": [a.model_dump(mode="json") for a in outcome.annotations],
        # 供 CaaS 直接映射为 citation.status 的扁平字段（口径与 report 同源）
        "blocked_citation_ids": report.blocked_citation_ids,
        "pending_citation_ids": report.pending_citation_ids,
        "counts": report.counts.model_dump(),
        "mode": report.mode,
    }
