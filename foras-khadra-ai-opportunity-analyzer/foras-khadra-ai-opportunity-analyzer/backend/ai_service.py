import json
import os
import re
from typing import Any, Dict, List

from dotenv import load_dotenv

from .models import AnalysisResult

load_dotenv()

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
ALLOW_DEMO_FALLBACK = os.getenv("ALLOW_DEMO_FALLBACK", "true").lower() == "true"


JSON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "summary": {"type": "string"},
        "opportunity_type": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}, "minItems": 3, "maxItems": 8},
        "target_audience": {"type": "string"},
        "country_or_region": {"type": "string"},
        "deadline": {"type": "string"},
        "eligibility": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 6},
        "benefits": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 6},
        "required_actions": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 6},
        "green_relevance": {"type": "string"},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
    },
    "required": [
        "summary",
        "opportunity_type",
        "tags",
        "target_audience",
        "country_or_region",
        "deadline",
        "eligibility",
        "benefits",
        "required_actions",
        "green_relevance",
        "confidence",
    ],
}


class AIServiceError(RuntimeError):
    """Raised when AI analysis fails and demo fallback is disabled."""


def is_openai_configured() -> bool:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    return bool(key and key != "your_openai_api_key_here")


def _system_prompt(language: str) -> str:
    output_language = "Arabic" if language == "ar" else "English"
    return f"""
You are an AI assistant embedded in Foras Khadra, a youth opportunities platform.
Your task is to convert a long opportunity description into structured data that helps users understand and filter the opportunity quickly.

Return ONLY valid JSON matching the provided schema. Do not add markdown.
Output language: {output_language}.
Rules:
- Be concise and practical.
- If an item is missing, write an equivalent of "Not mentioned" in the selected language.
- Choose opportunity_type from a clear human-readable category such as Scholarship, Training, Fellowship, Job, Volunteer, Competition, Grant, Event, or Other.
- Tags should be useful for search and recommendation.
- green_relevance should explain how this opportunity may relate to sustainability, youth impact, green skills, environment, education, or employability.
""".strip()


def analyze_with_openai(text: str, language: str = "ar") -> AnalysisResult:
    try:
        from openai import OpenAI

        client = OpenAI()
        response = client.responses.create(
            model=OPENAI_MODEL,
            input=[
                {"role": "system", "content": _system_prompt(language)},
                {"role": "user", "content": f"Analyze this opportunity description:\n\n{text}"},
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "opportunity_analysis",
                    "strict": True,
                    "schema": JSON_SCHEMA,
                }
            },
        )
        raw = response.output_text
        data = json.loads(raw)
        data["ai_provider"] = f"OpenAI Responses API / {OPENAI_MODEL}"
        return AnalysisResult(**data)
    except Exception as exc:  # pragma: no cover - depends on external API
        if ALLOW_DEMO_FALLBACK:
            return analyze_with_demo_fallback(text, language, reason=str(exc))
        raise AIServiceError(f"AI analysis failed: {exc}") from exc


def _contains_any(text: str, keywords: List[str]) -> bool:
    lowered = text.lower()
    return any(keyword.lower() in lowered for keyword in keywords)


def _extract_deadline(text: str, language: str) -> str:
    patterns = [
        r"(?:آخر موعد|الموعد النهائي|حتى|deadline|apply by)\s*(?:للتقديم|هو|:)?\s*([^\.\n،]+)",
        r"\b\d{1,2}\s*(?:/|-|\.)\s*\d{1,2}\s*(?:/|-|\.)\s*\d{2,4}\b",
        r"\b\d{1,2}\s+(?:يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|نوفمبر|ديسمبر)\s+\d{4}\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            candidate = match.group(1).strip() if match.groups() else match.group(0).strip()
            candidate = candidate.strip(" :،.")
            if candidate and candidate not in {"للتقديم", "هو", "deadline", "الموعد النهائي"}:
                return candidate
    return "غير مذكور" if language == "ar" else "Not mentioned"


def _classify_type(text: str, language: str) -> str:
    categories = [
        ("منحة" if language == "ar" else "Scholarship", ["منحة", "scholarship", "رسوم دراسية"]),
        ("تدريب" if language == "ar" else "Training", ["تدريب", "bootcamp", "training", "أكاديمية", "برنامج تدريبي"]),
        ("زمالة" if language == "ar" else "Fellowship", ["زمالة", "fellowship"]),
        ("وظيفة" if language == "ar" else "Job", ["وظيفة", "job", "دوام", "راتب"]),
        ("تطوع" if language == "ar" else "Volunteer", ["تطوع", "volunteer"]),
        ("مسابقة" if language == "ar" else "Competition", ["مسابقة", "competition", "جائزة"]),
        ("منحة مشروع" if language == "ar" else "Grant", ["grant", "تمويل", "منحة صغيرة"]),
    ]
    for label, keywords in categories:
        if _contains_any(text, keywords):
            return label
    return "فرصة أخرى" if language == "ar" else "Other"


def _make_tags(text: str, language: str) -> List[str]:
    tag_map = [
        (("الطاقة المتجددة", "Renewable Energy"), ["طاقة", "renewable", "energy"]),
        (("الاستدامة", "Sustainability"), ["استدامة", "sustainability", "green"]),
        (("المناخ", "Climate"), ["مناخ", "climate"]),
        (("تعليم", "Education"), ["تعليم", "دراسة", "جامعة", "education", "study"]),
        (("تقنية", "Technology"), ["برمجة", "web", "python", "javascript", "تقني", "tech"]),
        (("شباب", "Youth"), ["شباب", "youth", "طلاب", "خريجين"]),
        (("عن بعد", "Online"), ["عن بعد", "online", "remote"]),
        (("ريادة أعمال", "Entrepreneurship"), ["مشروع", "startup", "ابتكار", "innovation"]),
        (("مهارات خضراء", "Green Skills"), ["بيئة", "green", "مناخ", "طاقة", "استدامة"]),
    ]
    tags: List[str] = []
    for (ar_tag, en_tag), keywords in tag_map:
        if _contains_any(text, keywords):
            tags.append(ar_tag if language == "ar" else en_tag)
    default_tags = ["فرص", "تطوير مهني", "تعلم"] if language == "ar" else ["Opportunity", "Career Development", "Learning"]
    for tag in default_tags:
        if len(tags) >= 5:
            break
        if tag not in tags:
            tags.append(tag)
    return tags[:7]


def analyze_with_demo_fallback(text: str, language: str = "ar", reason: str | None = None) -> AnalysisResult:
    """Offline fallback so reviewers can open the UI without an API key.

    The real AI path is used automatically when OPENAI_API_KEY is provided.
    """
    opportunity_type = _classify_type(text, language)
    deadline = _extract_deadline(text, language)
    tags = _make_tags(text, language)
    words = text.split()
    first_sentence = re.split(r"[\.؟!\n]", text)[0].strip()

    if language == "ar":
        summary = first_sentence[:240] + ("..." if len(first_sentence) > 240 else "")
        audience = "الشباب أو الطلاب أو الخريجون المهتمون بهذه الفرصة حسب تفاصيل النص."
        region = "غير مذكور بوضوح" if not _contains_any(text, ["أوروبا", "مصر", "الأردن", "فلسطين", "العربية"]) else "مذكور داخل وصف الفرصة"
        eligibility = ["قراءة شروط التقديم كاملة", "تجهيز المستندات المطلوبة", "الالتزام بالموعد النهائي إن وجد"]
        benefits = ["تطوير المهارات", "تحسين فرص الوصول إلى التعليم أو العمل", "بناء خبرة مرتبطة بمجال الفرصة"]
        actions = ["مراجعة الشروط", "تحضير السيرة الذاتية أو رسالة الدافع", "التقديم عبر الرابط الرسمي للفرصة"]
        green = "ترتبط بقيمة فرص خضراء لأنها تساعد الشباب على الوصول إلى فرص تعليمية ومهنية وقد تدعم الاستدامة أو المهارات المستقبلية."
        provider = "Offline demo fallback - add OPENAI_API_KEY to enable real AI"
    else:
        summary = first_sentence[:240] + ("..." if len(first_sentence) > 240 else "")
        audience = "Youth, students, or graduates interested in the opportunity according to the description."
        region = "Not clearly mentioned"
        eligibility = ["Review the full eligibility criteria", "Prepare required documents", "Respect the deadline if available"]
        benefits = ["Skill development", "Better access to education or employment", "Experience related to the opportunity field"]
        actions = ["Review the conditions", "Prepare CV or motivation letter", "Apply through the official opportunity link"]
        green = "Relevant to Foras Khadra because it supports youth access to impactful learning and career opportunities."
        provider = "Offline demo fallback - add OPENAI_API_KEY to enable real AI"

    confidence = min(0.82, max(0.55, len(words) / 450))
    return AnalysisResult(
        summary=summary,
        opportunity_type=opportunity_type,
        tags=tags,
        target_audience=audience,
        country_or_region=region,
        deadline=deadline,
        eligibility=eligibility,
        benefits=benefits,
        required_actions=actions,
        green_relevance=green,
        confidence=round(confidence, 2),
        ai_provider=provider if not reason else f"{provider}. Reason: {reason[:140]}",
    )


def analyze_opportunity(text: str, language: str = "ar") -> AnalysisResult:
    if is_openai_configured():
        return analyze_with_openai(text, language)
    return analyze_with_demo_fallback(text, language)
