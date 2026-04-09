from __future__ import annotations

import json
import os
from urllib import request
from urllib.error import HTTPError, URLError

from resume_optimizer.engine import ResumeInput, finalize_resume_result


OPENAI_API_URL = "https://api.openai.com/v1/responses"
DEFAULT_MODEL = "gpt-5-mini"

SYSTEM_PROMPT = """
You are an expert resume editor.
Rewrite the candidate's profile for a target role.
Rules:
- Never invent employers, revenue, headcount, or metrics.
- Improve wording, prioritization, and clarity only from provided facts.
- Keep outputs concise, professional, and ATS-friendly.
- Return simplified Chinese text unless the input is entirely English.
- Keep keywords short and specific.
- Experience and project bullets should start with a strong action phrase.
""".strip()

RESPONSE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "summary": {"type": "string"},
        "keywords": {
            "type": "array",
            "items": {"type": "string"},
            "maxItems": 12,
        },
        "experience": {
            "type": "array",
            "items": {"type": "string"},
        },
        "projects": {
            "type": "array",
            "items": {"type": "string"},
        },
        "suggestions": {
            "type": "array",
            "items": {"type": "string"},
            "maxItems": 5,
        },
    },
    "required": ["summary", "keywords", "experience", "projects", "suggestions"],
}


class AIOptimizationError(RuntimeError):
    pass


def is_ai_configured() -> bool:
    return bool(os.getenv("OPENAI_API_KEY"))


def get_model_name() -> str:
    return os.getenv("OPENAI_MODEL", DEFAULT_MODEL)


def _build_candidate_payload(data: ResumeInput) -> dict:
    return {
        "full_name": data.full_name,
        "target_role": data.target_role,
        "target_company": data.target_company,
        "summary_seed": data.summary_seed,
        "job_description": data.job_description,
        "experience": data.experience,
        "projects": data.projects,
        "skills": data.skills,
        "education": data.education,
        "contact": {
            "email": data.email,
            "phone": data.phone,
            "location": data.location,
        },
    }


def _extract_structured_output(payload: dict) -> dict:
    if isinstance(payload.get("output_text"), str) and payload["output_text"].strip():
        return json.loads(payload["output_text"])

    for item in payload.get("output", []):
        if item.get("type") != "message":
            continue
        for content in item.get("content", []):
            if isinstance(content.get("parsed"), dict):
                return content["parsed"]
            if isinstance(content.get("json"), dict):
                return content["json"]
            text = content.get("text")
            if isinstance(text, str) and text.strip():
                return json.loads(text)
            refusal = content.get("refusal")
            if refusal:
                raise AIOptimizationError(f"模型拒绝处理请求：{refusal}")

    raise AIOptimizationError("未从 OpenAI 响应中解析到结构化结果。")


def _sanitize_strings(items: object, limit: int | None = None) -> list[str]:
    if not isinstance(items, list):
        return []

    cleaned = [item.strip() for item in items if isinstance(item, str) and item.strip()]
    if limit is not None:
        return cleaned[:limit]
    return cleaned


def optimize_resume_with_ai(data: ResumeInput) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise AIOptimizationError("缺少 OPENAI_API_KEY，已无法调用 AI 模式。")

    model = get_model_name()
    body = {
        "model": model,
        "input": [
            {
                "role": "system",
                "content": [
                    {
                        "type": "input_text",
                        "text": SYSTEM_PROMPT,
                    }
                ],
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": json.dumps(_build_candidate_payload(data), ensure_ascii=False),
                    }
                ],
            },
        ],
        "text": {
            "format": {
                "type": "json_schema",
                "name": "resume_optimization",
                "strict": True,
                "schema": RESPONSE_SCHEMA,
            }
        },
    }

    req = request.Request(
        OPENAI_API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise AIOptimizationError(f"OpenAI 请求失败：HTTP {exc.code} {detail}") from exc
    except URLError as exc:
        raise AIOptimizationError(f"无法连接 OpenAI：{exc.reason}") from exc

    content = _extract_structured_output(payload)
    summary = str(content.get("summary", "")).strip()
    keywords = _sanitize_strings(content.get("keywords", []), limit=12)
    experience = _sanitize_strings(content.get("experience", []))
    projects = _sanitize_strings(content.get("projects", []))
    suggestions = _sanitize_strings(content.get("suggestions", []), limit=5)

    if not summary:
        raise AIOptimizationError("AI 返回结果缺少 summary。")

    return finalize_resume_result(
        data=data,
        summary=summary,
        keywords=keywords,
        experience=experience,
        projects=projects,
        suggestions=suggestions,
        mode_used="ai",
        notices=[f"当前结果由 AI 模式生成，模型：{model}。"],
        model=model,
    )
