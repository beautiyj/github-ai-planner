import json
import os
import re
import time

import requests


def normalize_ai_plan(raw, fallback=None):
    """AI 응답을 항상 JSON 딕셔너리 형태로 정규화한다."""
    if raw is None:
        if isinstance(fallback, dict):
            return fallback.copy()
        if fallback is not None:
            return {"text": str(fallback)}
        return {}

    if isinstance(raw, dict):
        if "text" in raw and isinstance(raw["text"], str):
            try:
                parsed = parse_ai_json(raw["text"])
                if isinstance(parsed, dict):
                    return parsed
            except ValueError:
                pass
        if any(k in raw for k in ("analysis", "milestones", "stack_advice", "ideas", "total_days", "daily_goal")):
            return raw
        if "content" in raw and isinstance(raw["content"], dict):
            return normalize_ai_plan(raw["content"], fallback)
        if "result" in raw and isinstance(raw["result"], dict):
            return normalize_ai_plan(raw["result"], fallback)
        return raw

    if isinstance(raw, list):
        return {"items": raw}

    if isinstance(raw, str):
        cleaned = raw.strip()
        if not cleaned:
            raise ValueError("AI 응답이 비어 있습니다.")
        try:
            parsed = parse_ai_json(cleaned)
            if isinstance(parsed, dict):
                return parsed
            if isinstance(parsed, list):
                return {"items": parsed}
            return {"text": cleaned}
        except ValueError:
            return {"text": cleaned}

    return {"result": raw}


def _call_gemini(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY가 설정되지 않았습니다.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/gemini-2.5-flash:generateContent"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json",
        },
    }

    last_error = None
    for attempt in range(3):
        try:
            response = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                params={"key": api_key},
                json=payload,
                timeout=30,
            )
            if response.status_code in {429, 500, 502, 503, 504}:
                last_error = RuntimeError(
                    f"Gemini API 오류: {response.status_code} - {response.text[:200]}"
                )
                if attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise last_error

            response.raise_for_status()
            data = response.json()
            candidates = data.get("candidates") or []
            if not candidates:
                raise ValueError(f"Gemini 응답에 candidates가 없습니다: {data}")

            content = candidates[0].get("content", {})
            parts = content.get("parts") or []
            if not parts:
                raise ValueError(f"Gemini 응답에 content.parts가 없습니다: {data}")
            return parts[0].get("text", "")
        except requests.RequestException as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
        except ValueError:
            raise

    if last_error:
        raise RuntimeError(f"Gemini 호출 실패: {last_error}")
    raise RuntimeError("Gemini 호출 실패: 알 수 없는 오류")


def call_ai(prompt: str) -> dict:
    text = _call_gemini(prompt)
    return {"text": text.strip(), "provider": "gemini"}


def parse_ai_json(raw):
    if isinstance(raw, dict):
        if "text" in raw and isinstance(raw["text"], str):
            return parse_ai_json(raw["text"])
        return raw

    if isinstance(raw, list):
        return {"items": raw}

    if raw is None:
        raise ValueError("AI 응답이 비어 있습니다.")

    text = str(raw).strip()
    if not text:
        raise ValueError("AI 응답이 비어 있습니다.")

    cleaned = text.replace("\r\n", "\n")
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = re.sub(r"^(?:json|response|답변)\s*:\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.strip()

    if not cleaned:
        raise ValueError("AI 응답이 비어 있습니다.")

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\}|\[.*\])", cleaned, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        fallback = cleaned
        if "\n" in fallback:
            fallback = fallback.split("\n")[-1].strip()
        if fallback.startswith("{") or fallback.startswith("["):
            try:
                return json.loads(fallback)
            except json.JSONDecodeError:
                pass

        raise ValueError("AI 응답을 JSON으로 파싱할 수 없습니다.")
