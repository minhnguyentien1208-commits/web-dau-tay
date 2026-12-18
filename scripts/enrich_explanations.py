#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI explanation auto-enrichment script for QuizApp.
Scans all subjects in data/subjects.json for questions lacking real explanations,
calls a configured AI provider (Google Gemini, OpenAI-compatible, or local Ollama),
persists results incrementally to data/ai_explanations_cache.json, and re-runs sync_data.py.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import sync_data  # noqa: E402


AI_CACHE_PATH = ROOT_DIR / "data" / "ai_explanations_cache.json"
SUBJECTS_PATH = ROOT_DIR / "data" / "subjects.json"
ENV_PATH = ROOT_DIR / ".env"
BATCH_SIZE = 20


def load_dotenv_file() -> None:
    if not ENV_PATH.exists():
        return
    for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ and val:
            os.environ[key] = val


def detect_provider() -> Optional[Tuple[str, Dict[str, str]]]:
    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if gemini_key:
        return ("gemini", {
            "api_key": gemini_key.strip(),
            "model": os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip(),
        })

    openai_key = os.environ.get("OPENAI_API_KEY")
    if openai_key:
        return ("openai", {
            "api_key": openai_key.strip(),
            "base_url": os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip(),
        })

    ollama_model = os.environ.get("OLLAMA_MODEL")
    if ollama_model:
        return ("ollama", {
            "base_url": os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/"),
            "model": ollama_model.strip(),
        })

    return None


def build_prompt(subject_name: str, batch: List[Dict[str, Any]]) -> str:
    compact = [
        {
            "id": item["id"],
            "topic": item["topic"],
            "question": item["question"],
            "options": item["options"],
            "answer": item["answer"],
        }
        for item in batch
    ]
    return (
        f"Bạn là giảng viên đại học môn {subject_name}. "
        "Hãy viết giải thích ngắn gọn, chính xác bằng tiếng Việt (1-2 câu, khoảng 25-65 từ) "
        "cho TỪNG câu hỏi trắc nghiệm dưới đây, giải thích rõ VÌ SAO đáp án `answer` được chọn là đúng "
        "(nêu sự kiện, mốc thời gian, văn kiện hoặc nguyên lý cốt lõi nếu có).\n"
        "Trả về DUY NHẤT một JSON object dạng {\"<id>\": \"<giai_thich>\", ...}, không kèm markdown hay chữ thừa.\n\n"
        + json.dumps(compact, ensure_ascii=False)
    )


def extract_json_object(raw_text: str) -> Dict[str, str]:
    txt = (raw_text or "").strip()
    txt = re.sub(r"^```(?:json)?\s*", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\s*```$", "", txt)
    start = txt.find("{")
    end = txt.rfind("}")
    if start != -1 and end != -1 and end > start:
        txt = txt[start : end + 1]
    parsed = json.loads(txt)
    if not isinstance(parsed, dict):
        raise ValueError("AI không trả về JSON object hợp lệ.")
    return {str(k).strip(): str(v).strip() for k, v in parsed.items() if str(v).strip()}


def call_ai_provider(provider: str, cfg: Dict[str, str], prompt: str) -> Dict[str, str]:
    if provider == "gemini":
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{cfg['model']}:generateContent?key={cfg['api_key']}"
        )
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
        }
        resp = requests.post(url, json=payload, timeout=90)
        resp.raise_for_status()
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return extract_json_object(text)

    if provider == "openai":
        url = f"{cfg['base_url']}/chat/completions"
        headers = {"Authorization": f"Bearer {cfg['api_key']}", "Content-Type": "application/json"}
        payload = {
            "model": cfg["model"],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": prompt}],
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=90)
        resp.raise_for_status()
        data = resp.json()
        text = data["choices"][0]["message"]["content"]
        return extract_json_object(text)

    if provider == "ollama":
        url = f"{cfg['base_url']}/api/generate"
        payload = {"model": cfg["model"], "prompt": prompt, "format": "json", "stream": False}
        resp = requests.post(url, json=payload, timeout=120)
        resp.raise_for_status()
        text = resp.json().get("response", "")
        return extract_json_object(text)

    raise ValueError(f"Unsupported provider: {provider}")


def collect_missing_questions(ai_cache: Dict[str, Any]) -> List[Dict[str, Any]]:
    if not SUBJECTS_PATH.exists():
        return []
    subjects_idx = json.loads(SUBJECTS_PATH.read_text(encoding="utf-8"))
    missing: List[Dict[str, Any]] = []

    for subj in subjects_idx.get("subjects", []):
        data_file = ROOT_DIR / subj["dataFile"]
        if not data_file.exists():
            continue
        bank = json.loads(data_file.read_text(encoding="utf-8"))
        subject_name = bank.get("subjectName") or subj.get("name") or subj["code"]
        for q in bank.get("questions", []):
            exp = q.get("explanation", "")
            if not sync_data.is_placeholder_explanation(exp):
                continue
            norm_q = sync_data.normalize_for_dedup(q.get("question", ""))
            if not norm_q:
                continue
            cached_entry = ai_cache.get(norm_q)
            cached_exp = (
                cached_entry.get("explanation", "")
                if isinstance(cached_entry, dict)
                else (cached_entry if isinstance(cached_entry, str) else "")
            )
            if cached_exp and not sync_data.is_placeholder_explanation(cached_exp):
                continue
            missing.append({
                "subjectCode": subj["code"],
                "subjectName": subject_name,
                "normKey": norm_q,
                "id": q["id"],
                "topic": q.get("topic", ""),
                "question": q["question"],
                "options": q["options"],
                "answer": q["answer"],
            })
    return missing


def save_ai_cache(ai_cache: Dict[str, Any]) -> None:
    AI_CACHE_PATH.write_text(
        json.dumps(ai_cache, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main() -> int:
    load_dotenv_file()
    ai_cache = sync_data.load_ai_cache()
    missing = collect_missing_questions(ai_cache)

    if not missing:
        print("[AI] Tất cả câu hỏi trong toàn bộ môn học đều đã có giải thích chi tiết (0 câu thiếu).")
        return 0

    provider_info = detect_provider()
    if not provider_info:
        print(f"[AI] Hiện còn {len(missing)} câu hỏi chưa có giải thích chi tiết.")
        print("[AI] Để tự động tạo giải thích bằng AI cho các câu mới thêm:")
        print("     1. Sao chép tệp .env.example thành .env")
        print("     2. Điền GEMINI_API_KEY (hoặc OPENAI_API_KEY / OLLAMA_MODEL) vào .env")
        print("     3. Chạy lại cap_nhat_bo_de.bat")
        return 0

    provider, cfg = provider_info
    print(f"[AI] Phát hiện {len(missing)} câu thiếu giải thích. Đang tạo bằng {provider} ({cfg['model']})...")

    generated_count = 0
    today = datetime.now().strftime("%Y-%m-%d")

    # Group by subject so prompts stay subject-accurate
    by_subject: Dict[str, List[Dict[str, Any]]] = {}
    for item in missing:
        by_subject.setdefault(item["subjectName"], []).append(item)

    for subject_name, items in by_subject.items():
        for start in range(0, len(items), BATCH_SIZE):
            batch = items[start : start + BATCH_SIZE]
            try:
                result_map = call_ai_provider(provider, cfg, build_prompt(subject_name, batch))
            except Exception as exc:
                print(f"[AI] Cảnh báo: lỗi ở lô {start + 1}-{start + len(batch)} ({subject_name}): {exc}")
                continue

            batch_added = 0
            for item in batch:
                exp = sync_data.clean_whitespace(result_map.get(item["id"], ""))
                if exp and not sync_data.is_placeholder_explanation(exp):
                    ai_cache[item["normKey"]] = {
                        "explanation": exp,
                        "generatedBy": f"{provider}:{cfg['model']}",
                        "updatedAt": today,
                    }
                    batch_added += 1
                    generated_count += 1

            save_ai_cache(ai_cache)
            print(f"[AI] Đã lưu thêm {batch_added}/{len(batch)} giải thích ({subject_name}).")

    if generated_count > 0:
        print(f"[AI] Tổng cộng đã tạo mới {generated_count} giải thích. Đang đồng bộ lại dữ liệu...")
        sync_data.main()

    return 0


if __name__ == "__main__":
    sys.exit(main())
