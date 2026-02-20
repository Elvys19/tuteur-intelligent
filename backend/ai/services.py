import json
import hashlib
import logging
import os
import re
import time
import unicodedata
from html import unescape
import os
from openai import OpenAI

from django.core.cache import cache
from django.utils.html import strip_tags
from openai import OpenAI
from openai import APIError, RateLimitError


DEFAULT_MODEL = "gpt-4o-mini"
logger = logging.getLogger(__name__)


class AIRateLimitError(Exception):
    def __init__(self, message="Service IA surcharge", *, status_code=429, cause=None):
        super().__init__(message)
        self.status_code = status_code
        self.cause = cause


class AIServiceError(Exception):
    def __init__(self, message="Service IA indisponible", *, status_code=503, cause=None):
        super().__init__(message)
        self.status_code = status_code
        self.cause = cause


class AIConfigurationError(Exception):
    def __init__(self, message="Configuration IA manquante", *, cause=None):
        super().__init__(message)
        self.cause = cause


def _is_retryable_openai_error(exc):
    status_code = getattr(exc, "status_code", None)
    if status_code in {429, 503}:
        return True

    message = str(exc).lower()
    retry_keywords = [
        "rate limit",
        "overload",
        "overloaded",
        "temporarily unavailable",
        "unavailable",
        "service busy",
        "try again",
        "503",
        "429",
    ]
    return any(keyword in message for keyword in retry_keywords)


def _clean_text(raw_text):
    text = strip_tags(raw_text or "")
    text = unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _normalize_for_tag(value):
    ascii_text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode("ascii")
    normalized = re.sub(r"[^A-Za-z0-9]+", "_", ascii_text).strip("_")
    return normalized.upper() or "GENERIC"


def build_curriculum_tag(level_name, subject_name, suffix="AUTO"):
    return f"BF_{_normalize_for_tag(level_name)}_{_normalize_for_tag(subject_name)}_{_normalize_for_tag(suffix)}"


def _call_openai(messages, max_output_tokens=320, api_key=None):
    if api_key is None:
        api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise AIConfigurationError("OPENAI_API_KEY manquant")

    client = OpenAI(api_key=api_key)
    max_attempts = 3
    backoffs = [1, 2, 4]

    for attempt in range(max_attempts):
        try:
            response = client.responses.create(
                model=DEFAULT_MODEL,
                input=messages,
                max_output_tokens=max_output_tokens,
                timeout=30,
            )
            text = getattr(response, "output_text", "") or ""
            text = text.strip()
            if not text:
                raise AIServiceError("Reponse IA vide")
            return text
        except RateLimitError as exc:
            if attempt < max_attempts - 1:
                wait_seconds = backoffs[min(attempt, len(backoffs) - 1)]
                logger.warning("ai_openai_rate_limit_retry attempt=%s wait=%ss", attempt + 1, wait_seconds)
                time.sleep(wait_seconds)
                continue
            raise AIRateLimitError("Rate limit OpenAI atteint", cause=exc) from exc
        except APIError as exc:
            if _is_retryable_openai_error(exc) and attempt < max_attempts - 1:
                wait_seconds = backoffs[min(attempt, len(backoffs) - 1)]
                logger.warning(
                    "ai_openai_api_retry attempt=%s status=%s wait=%ss",
                    attempt + 1,
                    getattr(exc, "status_code", "n/a"),
                    wait_seconds,
                )
                time.sleep(wait_seconds)
                continue
            if _is_retryable_openai_error(exc):
                raise AIRateLimitError("Service IA temporairement surcharge", cause=exc) from exc
            raise AIServiceError("Erreur API OpenAI", cause=exc) from exc
        except Exception as exc:
            if _is_retryable_openai_error(exc) and attempt < max_attempts - 1:
                wait_seconds = backoffs[min(attempt, len(backoffs) - 1)]
                logger.warning("ai_openai_unknown_retry attempt=%s wait=%ss", attempt + 1, wait_seconds)
                time.sleep(wait_seconds)
                continue
            if _is_retryable_openai_error(exc):
                raise AIRateLimitError("Service IA temporairement surcharge", cause=exc) from exc
            raise AIServiceError("Erreur IA inattendue", cause=exc) from exc

    raise AIRateLimitError("Service IA temporairement surcharge")


def build_explain_cache_key(user_id, lesson_id, question):
    normalized_question = str(question or "").strip().lower()
    digest = hashlib.md5(normalized_question.encode("utf-8")).hexdigest()[:16]
    return f"ai:explain:resp:{user_id}:{lesson_id}:{digest}"


def get_cached_explain_response(user_id, lesson_id, question):
    return cache.get(build_explain_cache_key(user_id, lesson_id, question))


def set_cached_explain_response(user_id, lesson_id, question, text, timeout=600):
    cache.set(build_explain_cache_key(user_id, lesson_id, question), text, timeout=timeout)


def build_chat_cache_key(lesson_id, last_user_message):
    normalized = str(last_user_message or "").strip().lower()
    digest = hashlib.md5(normalized.encode("utf-8")).hexdigest()[:16]
    return f"ai:chat:resp:{lesson_id}:{digest}"


def get_cached_chat_response(lesson_id, last_user_message):
    return cache.get(build_chat_cache_key(lesson_id, last_user_message))


def set_cached_chat_response(lesson_id, last_user_message, text, timeout=600):
    cache.set(build_chat_cache_key(lesson_id, last_user_message), text, timeout=timeout)


def build_lesson_context_short(lesson, max_lines=12, line_len=160):
    cache_key = f"ai:lesson_context_short:{lesson.id}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    clean = _clean_text(lesson.content)
    if not clean:
        context_short = f"{lesson.title} - {lesson.subject.name} - {lesson.subject.level.name}"
        cache.set(cache_key, context_short, timeout=3600)
        return context_short

    sentences = re.split(r"(?<=[.!?])\s+", clean)
    lines = []
    for sentence in sentences:
        text = sentence.strip()
        if not text:
            continue
        if len(text) > line_len:
            text = text[:line_len].rstrip() + "..."
        lines.append(text)
        if len(lines) >= max_lines:
            break

    context_short = "\n".join(lines)
    cache.set(cache_key, context_short, timeout=3600)
    return context_short


def explain_chat_reply(lesson, question="", conversation_messages=None, api_key=None, max_output_tokens=220):
    user_question = (question or "").strip()
    short_context = build_lesson_context_short(lesson)
    cached = get_cached_chat_response(lesson.id, user_question)
    if cached:
        return cached

    system_prompt = (
        "Tu es un tuteur scolaire pour le Burkina Faso. "
        "Reponds en francais simple. Reponse courte et claire (4 a 8 phrases)."
    )
    context_header = (
        f"Contexte court lecon:\n"
        f"- Titre: {lesson.title}\n"
        f"- Matiere: {lesson.subject.name}\n"
        f"- Niveau: {lesson.subject.level.name}\n"
        f"- lesson_context_short:\n{short_context}\n"
        "Contrainte: phrases simples, utiles, pedagogiques."
    )
    messages = [{"role": "system", "content": system_prompt}, {"role": "system", "content": context_header}]
    for item in (conversation_messages or [])[-8:]:
        role = item.get("role")
        text_value = (item.get("text") or "").strip()
        if role not in {"user", "assistant"} or not text_value:
            continue
        messages.append({"role": role, "content": text_value})

    if not user_question:
        messages.append({"role": "user", "content": "Explique-moi simplement."})

    text = _call_openai(messages, max_output_tokens=max_output_tokens, api_key=api_key)
    set_cached_chat_response(lesson.id, user_question, text, timeout=600)
    return text


def explain_lesson(lesson, question="", conversation_messages=None, api_key=None):
    user_question = (question or "").strip()
    context_seed = "||".join(
        f"{item.get('role','')}:{(item.get('text') or '').strip()[:120]}"
        for item in (conversation_messages or [])
    )
    context_hash = hashlib.md5(context_seed.encode("utf-8")).hexdigest()[:12] if context_seed else "noctx"
    cache_key = f"ai:explain:{lesson.id}:{context_hash}:{user_question.lower()[:120]}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    lesson_text = _clean_text(lesson.content)[:2200]
    system_prompt = (
        "Tu es un tuteur scolaire pour le Burkina Faso. "
        "Reponds uniquement en francais simple, ton pedagogique, phrases courtes, "
        "niveau primaire et secondaire."
    )
    task_instruction = (
        "Reponds a la question en t appuyant sur la lecon."
        if user_question
        else "Explique la lecon de maniere simple."
    )
    context_header = (
        f"Contexte lecon:\n"
        f"- Titre: {lesson.title}\n"
        f"- Matiere: {lesson.subject.name}\n"
        f"- Niveau: {lesson.subject.level.name}\n"
        f"- Contenu: {lesson_text}\n"
        f"- Tache: {task_instruction}\n"
        "Contrainte: 250 a 400 mots maximum, style clair, pedagogique, adapte au programme du Burkina."
    )
    messages = [{"role": "system", "content": system_prompt}, {"role": "system", "content": context_header}]
    for item in (conversation_messages or []):
        role = item.get("role")
        text_value = (item.get("text") or "").strip()
        if role not in {"user", "assistant"} or not text_value:
            continue
        messages.append({"role": role, "content": text_value})

    if not user_question:
        messages.append({"role": "user", "content": "Explique-moi cette lecon simplement."})

    text = _call_openai(messages, max_output_tokens=340, api_key=api_key)
    cache.set(cache_key, text, timeout=600)
    return text


def hint_exercise(exercise, user_answer=""):
    answer = (user_answer or "").strip()
    system_prompt = (
        "Tu es un tuteur scolaire du Burkina Faso. "
        "Donne un indice en francais simple sans donner la reponse finale."
    )
    user_prompt = (
        f"Lecon: {exercise.lesson.title}\n"
        f"Matiere: {exercise.lesson.subject.name}\n"
        f"Niveau: {exercise.lesson.subject.level.name}\n"
        f"Type exercice: {exercise.type}\n"
        f"Question: {exercise.question}\n"
        f"Reponse eleve (optionnelle): {answer or 'Aucune'}\n"
        "Donne 1 ou 2 indices progressifs, et rappelle la methode, sans jamais dire la bonne reponse."
    )
    return _call_openai(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_output_tokens=180,
    )


def chat_tutor(messages, context=None, api_key=None):
    context = context or {}
    cleaned_messages = []
    for item in list(messages or [])[-12:]:
        role = str(item.get("role", "")).strip().lower()
        if role not in {"user", "assistant"}:
            continue
        content = _clean_text(item.get("content", ""))
        if not content:
            continue
        cleaned_messages.append({"role": role, "content": content[:1200]})

    if not cleaned_messages:
        raise AIServiceError("Aucun message valide pour le chat.")

    system_prompt = (
        "Tu es un tuteur scolaire du Burkina Faso. "
        "Tu reponds uniquement en francais simple, niveau eleve primaire. "
        "Tu es bienveillant et encourageant."
    )
    style_guide = (
        "Regles de reponse:\n"
        "1) Utilise des phrases courtes.\n"
        "2) Donne des etapes numerotees quand c est utile.\n"
        "3) Donne un exemple tres simple.\n"
        "4) Reste concis (3 a 8 lignes)."
    )

    level_id = context.get("level_id")
    subject_id = context.get("subject_id")
    lesson_id = context.get("lesson_id")
    context_header = (
        f"Contexte facultatif: level_id={level_id or '-'}, subject_id={subject_id or '-'}, lesson_id={lesson_id or '-'}."
    )

    prompt_messages = [
        {"role": "system", "content": system_prompt},
        {"role": "system", "content": style_guide},
        {"role": "system", "content": context_header},
    ]
    prompt_messages.extend(cleaned_messages)

    text = _call_openai(prompt_messages, max_output_tokens=260, api_key=api_key)
    return _clean_text(text)


def generate_exercises(subject, lesson, difficulty, count, curriculum_tag=None):
    target_lesson = lesson
    if target_lesson is None:
        target_lesson = subject.lessons.order_by("-created_at").first()
    if target_lesson is None:
        raise AIServiceError("Aucune lecon disponible pour cette matiere.")

    auto_curriculum_tag = (
        curriculum_tag.strip()
        if isinstance(curriculum_tag, str) and curriculum_tag.strip()
        else build_curriculum_tag(subject.level.name, subject.name, "AUTO")
    )

    system_prompt = (
        "Tu es un generateur d exercices scolaires du Burkina Faso. "
        "Retourne uniquement un JSON valide."
    )
    user_prompt = (
        f"Matiere: {subject.name}\n"
        f"Niveau: {subject.level.name}\n"
        f"Lecon cible: {target_lesson.title}\n"
        f"Difficulte cible: {difficulty}\n"
        f"Nombre d exercices: {count}\n"
        f"Curriculum tag par defaut: {auto_curriculum_tag}\n"
        "Genere une liste d objets JSON avec: "
        "type (qcm ou short), question, choices_json (liste si qcm sinon null), "
        "correct_answer, difficulty (1-5), curriculum_tag (format BF_NIVEAU_MATIERE_THEME). "
        "N ecris rien d autre que le JSON."
    )
    raw = _call_openai(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_output_tokens=900,
    )

    data = None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end > start:
            data = json.loads(raw[start : end + 1])
        else:
            raise AIServiceError("La reponse IA n est pas un JSON valide.")

    exercises = data.get("exercises")
    if not isinstance(exercises, list) or not exercises:
        raise AIServiceError("La reponse IA ne contient pas de liste d exercices.")

    sanitized = []
    for item in exercises[:count]:
        ex_type = item.get("type", "short")
        ex_type = "qcm" if str(ex_type).lower() == "qcm" else "short"
        choices = item.get("choices_json")
        if ex_type == "qcm":
            if not isinstance(choices, list):
                choices = []
            choices = [str(c).strip() for c in choices if str(c).strip()][:5]
            if len(choices) < 2:
                continue
        else:
            choices = None

        question = str(item.get("question", "")).strip()
        correct_answer = str(item.get("correct_answer", "")).strip()
        if not question or not correct_answer:
            continue

        raw_diff = item.get("difficulty", difficulty)
        try:
            diff = int(raw_diff)
        except (TypeError, ValueError):
            diff = difficulty
        diff = max(1, min(5, diff))

        generated_tag = str(item.get("curriculum_tag", "")).strip()
        generated_tag = generated_tag or auto_curriculum_tag

        sanitized.append(
            {
                "lesson": target_lesson,
                "type": ex_type,
                "question": question,
                "choices_json": choices,
                "correct_answer": correct_answer,
                "difficulty": diff,
                "curriculum_tag": generated_tag,
            }
        )

    if not sanitized:
        raise AIServiceError("Aucun exercice exploitable n a ete genere.")

    return sanitized


def generate_adaptive_exercises(subject, lesson, difficulty, count, weaknesses):
    target_lesson = lesson
    if target_lesson is None:
        target_lesson = subject.lessons.order_by("-created_at").first()
    if target_lesson is None:
        raise AIServiceError("Aucune lecon disponible pour cette matiere.")

    lesson_text = _clean_text(target_lesson.content)[:2200]
    curriculum_tag = build_curriculum_tag(subject.level.name, subject.name, "ADAPTIVE")

    weakness_lines = []
    for idx, item in enumerate(weaknesses[:10], start=1):
        weakness_lines.append(
            f"{idx}. Question: {item.get('question','')} | Reponse attendue: {item.get('expected_answer','')} | Reponse eleve: {item.get('user_answer','')}"
        )
    weakness_block = "\n".join(weakness_lines) if weakness_lines else "Aucune faiblesse detaillee fournie."

    system_prompt = (
        "Tu es un tuteur scolaire du Burkina Faso. "
        "Tu generes des exercices adaptes au niveau de l eleve. "
        "Retourne uniquement du JSON valide."
    )
    user_prompt = (
        f"Niveau: {subject.level.name}\n"
        f"Matiere: {subject.name}\n"
        f"Lecon: {target_lesson.title}\n"
        f"Contenu lecon: {lesson_text}\n"
        f"Difficulte cible (1-5): {difficulty}\n"
        f"Nombre d exercices: {count}\n"
        f"Curriculum tag: {curriculum_tag}\n"
        f"Faiblesses recentes:\n{weakness_block}\n\n"
        "Genere JSON avec format exact:\n"
        "{\n"
        '  "recommendation_reason": "texte court en francais",\n'
        '  "exercises": [\n'
        "    {\n"
        '      "type": "qcm|short",\n'
        '      "question": "texte",\n'
        '      "choices_json": ["..."] ou null,\n'
        '      "correct_answer": "texte",\n'
        '      "difficulty": 1,\n'
        '      "curriculum_tag": "BF_..._ADAPTIVE",\n'
        '      "reason": "pourquoi cet exercice aide l eleve"\n'
        "    }\n"
        "  ]\n"
        "}\n"
        "Pas de texte hors JSON."
    )

    raw = _call_openai(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_output_tokens=1100,
    )

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end > start:
            data = json.loads(raw[start : end + 1])
        else:
            raise AIServiceError("La reponse IA n est pas un JSON valide.")

    recommendation_reason = str(data.get("recommendation_reason", "")).strip() or (
        "Exercices proposes pour renforcer les notions ou des erreurs ont ete observees."
    )
    exercises = data.get("exercises")
    if not isinstance(exercises, list) or not exercises:
        raise AIServiceError("La reponse IA ne contient pas d exercices.")

    sanitized = []
    for item in exercises[:count]:
        ex_type = str(item.get("type", "short")).strip().lower()
        ex_type = "qcm" if ex_type == "qcm" else "short"

        question = str(item.get("question", "")).strip()
        correct_answer = str(item.get("correct_answer", "")).strip()
        reason = str(item.get("reason", "")).strip() or "Cet exercice renforce une competence faible observee."
        if not question or not correct_answer:
            continue

        raw_diff = item.get("difficulty", difficulty)
        try:
            diff = int(raw_diff)
        except (TypeError, ValueError):
            diff = difficulty
        diff = max(1, min(5, diff))

        choices = item.get("choices_json")
        if ex_type == "qcm":
            if not isinstance(choices, list):
                choices = []
            choices = [str(c).strip() for c in choices if str(c).strip()][:5]
            if len(choices) < 2:
                continue
        else:
            choices = None

        ex_tag = str(item.get("curriculum_tag", "")).strip() or curriculum_tag

        sanitized.append(
            {
                "lesson": target_lesson,
                "type": ex_type,
                "question": question,
                "choices_json": choices,
                "correct_answer": correct_answer,
                "difficulty": diff,
                "curriculum_tag": ex_tag,
                "reason": reason,
            }
        )

    if not sanitized:
        raise AIServiceError("Aucun exercice adaptatif exploitable n a ete genere.")

    return {
        "difficulty": difficulty,
        "recommendation_reason": recommendation_reason,
        "exercises": sanitized,
    }




client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_ai(message):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Tu es un professeur gentil."},
            {"role": "user", "content": message}
        ]
    )
    return response.choices[0].message.content
