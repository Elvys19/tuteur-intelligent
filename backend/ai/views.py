import logging
import os
import json
from django.core.cache import cache
from django.http import StreamingHttpResponse
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.permissions import IsAdminRole
from assessment.models import Exercise, Submission
from assessment.serializers import ExerciseAdminSerializer, ExercisePublicSerializer
from content.models import Lesson, Subject
from progress.models import AdaptiveRecommendation, StudentMastery

from .models import ConversationMessage
from .serializers import (
    AdaptiveGenerateRequestSerializer,
    ChatRequestSerializer,
    ExplainRequestSerializer,
    GenerateRequestSerializer,
    HintRequestSerializer,
    LegacyChatRequestSerializer,
)
from .services import (
    AIConfigurationError,
    AIRateLimitError,
    AIServiceError,
    build_curriculum_tag,
    explain_lesson,
    explain_chat_reply,
    generate_adaptive_exercises,
    generate_exercises,
    get_cached_chat_response,
    get_cached_explain_response,
    hint_exercise,
    set_cached_chat_response,
    set_cached_explain_response,
    chat_tutor,
)

logger = logging.getLogger(__name__)


def get_conversation_context(user, lesson, limit=10):
    rows = ConversationMessage.objects.filter(user=user, lesson=lesson).order_by("-created_at", "-id")[:limit]
    rows = list(reversed(list(rows)))
    return [{"role": row.role, "text": row.text} for row in rows]


def _register_action_call(user_id, lesson_id, client_action_id):
    if not client_action_id:
        return 1
    key = f"ai:chat:action_calls:{user_id}:{lesson_id}:{client_action_id}"
    calls = cache.get(key) or 0
    calls += 1
    cache.set(key, calls, timeout=120)
    logger.info("ai_chat_action_calls user=%s lesson=%s action=%s calls=%s", user_id, lesson_id, client_action_id, calls)
    return calls


class AIChatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.warning("ai_chat_config_missing user=%s", request.user.id)
            return Response({"detail": "Configuration IA manquante"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        serializer = LegacyChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        lesson_id = serializer.validated_data["lesson_id"]
        message = serializer.validated_data["message"].strip()
        client_action_id = str(serializer.validated_data.get("client_action_id", "")).strip()
        raw_history = serializer.validated_data.get("history", []) or []

        try:
            lesson = Lesson.objects.select_related("subject__level").get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"detail": "Lecon introuvable"}, status=status.HTTP_404_NOT_FOUND)

        trimmed_history = []
        for item in raw_history[-8:]:
            role = item.get("role")
            content = str(item.get("content", "")).strip()
            if role in {"user", "assistant"} and content:
                trimmed_history.append({"role": role, "content": content})

        action_calls = _register_action_call(request.user.id, lesson.id, client_action_id)
        if action_calls > 1:
            logger.warning(
                "ai_chat_duplicate_action user=%s lesson=%s action=%s calls=%s",
                request.user.id,
                lesson.id,
                client_action_id,
                action_calls,
            )
            duplicate_cached = get_cached_chat_response(lesson.id, message)
            if duplicate_cached:
                response_history = (
                    trimmed_history + [{"role": "user", "content": message}, {"role": "assistant", "content": duplicate_cached}]
                )[-8:]
                return Response(
                    {"reply": duplicate_cached, "history": response_history, "cached": True, "duplicate_action": True},
                    status=status.HTTP_200_OK,
                )

        cached_reply = get_cached_chat_response(lesson.id, message)
        if cached_reply:
            logger.info("ai_chat_cache_hit user=%s lesson=%s", request.user.id, lesson_id)
            response_history = (trimmed_history + [{"role": "user", "content": message}, {"role": "assistant", "content": cached_reply}])[-8:]
            return Response({"reply": cached_reply, "history": response_history, "cached": True}, status=status.HTTP_200_OK)

        current_user_message = {"role": "user", "content": message}
        prompt_history = (trimmed_history + [current_user_message])[-8:]
        explain_messages = [{"role": row["role"], "text": row["content"]} for row in prompt_history]

        try:
            ConversationMessage.objects.create(
                user=request.user,
                lesson=lesson,
                role=ConversationMessage.ROLE_USER,
                text=message,
            )
            reply = explain_chat_reply(
                lesson=lesson,
                question=message,
                conversation_messages=explain_messages,
                api_key=api_key,
                max_output_tokens=220,
            )
            set_cached_chat_response(lesson.id, message, reply, timeout=600)
            ConversationMessage.objects.create(
                user=request.user,
                lesson=lesson,
                role=ConversationMessage.ROLE_ASSISTANT,
                text=reply,
            )
            response_history = (trimmed_history + [current_user_message, {"role": "assistant", "content": reply}])[-8:]
            logger.info("ai_chat_success user=%s lesson=%s", request.user.id, lesson_id)
            return Response({"reply": reply, "history": response_history}, status=status.HTTP_200_OK)
        except AIRateLimitError as exc:
            logger.warning("ai_chat_rate_limit user=%s lesson=%s err=%s", request.user.id, lesson_id, exc)
            return Response(
                {"detail": "IA occupee, reessaye."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except AIConfigurationError as exc:
            logger.warning("ai_chat_config_error user=%s lesson=%s err=%s", request.user.id, lesson_id, exc)
            return Response({"detail": "Configuration IA manquante"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except AIServiceError as exc:
            logger.warning("ai_chat_service_error user=%s lesson=%s err=%s", request.user.id, lesson_id, exc)
            return Response(
                {"detail": "Service IA indisponible. Reessaie plus tard."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


class ChatView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print("DATA:", request.data)
        message = str(request.data.get("message", "") or "").strip()
        context = request.data.get("context") or {}
        history = request.data.get("messages") or []

        if not message and isinstance(history, list):
            try:
                serializer = ChatRequestSerializer(data={"messages": history, "context": context})
                serializer.is_valid(raise_exception=True)
                message = str(serializer.validated_data["messages"][-1]["content"]).strip()
            except Exception:
                message = ""

        if not message:
            return Response({"error": "Message requis"}, status=status.HTTP_400_BAD_REQUEST)

        identity = request.user.id if getattr(request.user, "is_authenticated", False) else request.META.get("REMOTE_ADDR", "anon")
        cooldown_key = f"ai:chat:cooldown:{identity}"
        if not cache.add(cooldown_key, "1", timeout=7):
            return Response(
                {"error": "Le service IA est temporairement surcharge, reessaie dans quelques secondes"},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                conversation = [{"role": "user", "content": message}]
                if isinstance(history, list) and history:
                    try:
                        serializer = ChatRequestSerializer(data={"messages": history[-12:], "context": context})
                        serializer.is_valid(raise_exception=True)
                        conversation = serializer.validated_data["messages"]
                    except Exception:
                        conversation = [{"role": "user", "content": message}]
                reply = chat_tutor(messages=conversation, context=context, api_key=api_key)
            else:
                reply = f"Tu as dit : {message}"
            return Response({"reply": str(reply), "meta": {"cached": False}}, status=status.HTTP_200_OK)
        except Exception as exc:
            logger.exception("ai_chat_simple_failed err=%s", exc)
            return Response({"error": "Erreur serveur, reessaie"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AIChatStreamView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return Response({"detail": "Configuration IA manquante"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        serializer = LegacyChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        lesson_id = serializer.validated_data["lesson_id"]
        message = serializer.validated_data["message"].strip()
        client_action_id = str(serializer.validated_data.get("client_action_id", "")).strip()
        raw_history = serializer.validated_data.get("history", []) or []

        try:
            lesson = Lesson.objects.select_related("subject__level").get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"detail": "Lecon introuvable"}, status=status.HTTP_404_NOT_FOUND)

        action_calls = _register_action_call(request.user.id, lesson.id, client_action_id)
        if action_calls > 1:
            logger.warning(
                "ai_chat_stream_duplicate_action user=%s lesson=%s action=%s calls=%s",
                request.user.id,
                lesson.id,
                client_action_id,
                action_calls,
            )
            duplicate_cached = get_cached_chat_response(lesson.id, message)
            if duplicate_cached:
                def duplicate_stream():
                    yield f"data: {json.dumps({'delta': duplicate_cached})}\n\n"
                    yield "event: done\ndata: {}\n\n"

                response = StreamingHttpResponse(duplicate_stream(), content_type="text/event-stream")
                response["Cache-Control"] = "no-cache"
                response["X-Accel-Buffering"] = "no"
                return response

        trimmed_history = []
        for item in raw_history[-8:]:
            role = item.get("role")
            content = str(item.get("content", "")).strip()
            if role in {"user", "assistant"} and content:
                trimmed_history.append({"role": role, "content": content})

        cached_reply = get_cached_chat_response(lesson.id, message)
        if cached_reply:
            def cached_stream():
                yield f"data: {json.dumps({'delta': cached_reply})}\n\n"
                yield "event: done\ndata: {}\n\n"

            response = StreamingHttpResponse(cached_stream(), content_type="text/event-stream")
            response["Cache-Control"] = "no-cache"
            response["X-Accel-Buffering"] = "no"
            return response

        prompt_history = (trimmed_history + [{"role": "user", "content": message}])[-8:]
        explain_messages = [{"role": row["role"], "text": row["content"]} for row in prompt_history]

        try:
            ConversationMessage.objects.create(
                user=request.user,
                lesson=lesson,
                role=ConversationMessage.ROLE_USER,
                text=message,
            )
            reply = explain_chat_reply(
                lesson=lesson,
                question=message,
                conversation_messages=explain_messages,
                api_key=api_key,
                max_output_tokens=220,
            )
            set_cached_chat_response(lesson.id, message, reply, timeout=600)
            ConversationMessage.objects.create(
                user=request.user,
                lesson=lesson,
                role=ConversationMessage.ROLE_ASSISTANT,
                text=reply,
            )
        except AIRateLimitError:
            return Response({"detail": "IA occupee, reessaye."}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except AIConfigurationError:
            return Response({"detail": "Configuration IA manquante"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except AIServiceError:
            return Response({"detail": "Service IA indisponible. Reessaie plus tard."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception:
            return Response({"detail": "Service IA indisponible. Reessaie plus tard."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        def event_stream():
            words = reply.split(" ")
            for idx, word in enumerate(words):
                chunk = word if idx == len(words) - 1 else f"{word} "
                yield f"data: {json.dumps({'delta': chunk})}\n\n"
            yield "event: done\ndata: {}\n\n"

        response = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
        response["Cache-Control"] = "no-cache"
        response["X-Accel-Buffering"] = "no"
        return response


class ExplainView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.warning("ai_explain_config_missing user=%s", request.user.id)
            return Response({"detail": "Configuration IA manquante"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        serializer = ExplainRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lesson_id = serializer.validated_data["lesson_id"]
        question = str(serializer.validated_data.get("question", "") or "").strip()
        user_question = question or "Explique-moi cette lecon simplement."

        try:
            lesson = Lesson.objects.select_related("subject__level").get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"detail": "Lecon introuvable"}, status=status.HTTP_404_NOT_FOUND)

        cached_text = get_cached_explain_response(request.user.id, lesson_id, user_question)
        if cached_text:
            logger.info("ai_explain_cache_hit user=%s lesson=%s", request.user.id, lesson_id)
            return Response({"text": cached_text, "cached": True}, status=status.HTTP_200_OK)

        cooldown_key = f"ai:explain:cooldown:{request.user.id}"
        if cache.get(cooldown_key):
            logger.info("ai_explain_cooldown_block user=%s", request.user.id)
            return Response(
                {"detail": "Attends 10 secondes avant de reessayer."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        cache.set(cooldown_key, "1", timeout=10)

        try:
            ConversationMessage.objects.create(
                user=request.user,
                lesson=lesson,
                role=ConversationMessage.ROLE_USER,
                text=user_question,
            )
            context_messages = get_conversation_context(request.user, lesson, limit=10)
            text = explain_lesson(
                lesson=lesson,
                question=user_question,
                conversation_messages=context_messages,
                api_key=api_key,
            )
            set_cached_explain_response(request.user.id, lesson_id, user_question, text, timeout=600)
            ConversationMessage.objects.create(
                user=request.user,
                lesson=lesson,
                role=ConversationMessage.ROLE_ASSISTANT,
                text=text,
            )
            logger.info("ai_explain_success user=%s lesson=%s", request.user.id, lesson_id)
            return Response({"text": text}, status=status.HTTP_200_OK)
        except AIRateLimitError as exc:
            logger.warning("ai_explain_rate_limit user=%s lesson=%s err=%s", request.user.id, lesson_id, exc)
            return Response(
                {"detail": "Service IA temporairement surcharge. Reessaie dans quelques secondes."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except AIConfigurationError as exc:
            logger.warning("ai_explain_config_error user=%s lesson=%s err=%s", request.user.id, lesson_id, exc)
            return Response({"detail": "Configuration IA manquante"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except AIServiceError as exc:
            logger.warning("ai_explain_service_error user=%s lesson=%s err=%s", request.user.id, lesson_id, exc)
            return Response(
                {"detail": "Service IA indisponible. Reessaie plus tard."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception as exc:
            logger.warning("ai_explain_unexpected user=%s lesson=%s err=%s", request.user.id, lesson_id, exc)
            return Response(
                {"detail": "Service IA indisponible. Reessaie plus tard."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


class ConversationResetView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, lesson_id):
        deleted, _ = ConversationMessage.objects.filter(user=request.user, lesson_id=lesson_id).delete()
        return Response({"detail": "Conversation reinitialisee", "deleted": deleted}, status=status.HTTP_200_OK)


class HintView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = HintRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        exercise_id = serializer.validated_data["exercise_id"]
        user_answer = serializer.validated_data.get("user_answer", "")

        try:
            exercise = Exercise.objects.select_related("lesson__subject__level").get(id=exercise_id)
        except Exercise.DoesNotExist:
            return Response({"detail": "Exercice introuvable."}, status=status.HTTP_404_NOT_FOUND)

        try:
            text = hint_exercise(exercise=exercise, user_answer=user_answer)
            return Response({"text": text}, status=status.HTTP_200_OK)
        except AIRateLimitError:
            return Response(
                {"detail": "Le service IA est temporairement surcharge. Merci de reessayer dans quelques secondes."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except AIServiceError:
            return Response({"detail": "Erreur IA, reessayez"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class GenerateExercisesView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def post(self, request):
        serializer = GenerateRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        subject_id = serializer.validated_data["subject_id"]
        lesson_id = serializer.validated_data.get("lesson_id")
        difficulty = serializer.validated_data.get("difficulty", 3)
        count = serializer.validated_data.get("count", 5)
        curriculum_tag = serializer.validated_data.get("curriculum_tag")

        try:
            subject = Subject.objects.select_related("level").get(id=subject_id)
        except Subject.DoesNotExist:
            return Response({"detail": "Matiere introuvable."}, status=status.HTTP_404_NOT_FOUND)

        lesson = None
        if lesson_id is not None:
            try:
                lesson = Lesson.objects.get(id=lesson_id, subject_id=subject_id)
            except Lesson.DoesNotExist:
                return Response(
                    {"detail": "Lecon introuvable pour cette matiere."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            lesson = Lesson.objects.filter(subject_id=subject_id).order_by("-created_at").first()
            if lesson is None:
                return Response(
                    {"detail": "Aucune lecon disponible pour cette matiere."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        duplicate_qs = Exercise.objects.filter(lesson=lesson)
        if curriculum_tag:
            duplicate_qs = duplicate_qs.filter(curriculum_tag=curriculum_tag)
        else:
            duplicate_qs = duplicate_qs.filter(difficulty=difficulty)

        if duplicate_qs.count() >= count:
            return Response(
                {"detail": "Des exercices existent deja pour cette lecon. Supprimez-les ou changez la difficulte."},
                status=status.HTTP_409_CONFLICT,
            )

        try:
            generated_payloads = generate_exercises(
                subject=subject,
                lesson=lesson,
                difficulty=difficulty,
                count=count,
                curriculum_tag=curriculum_tag,
            )
            created = Exercise.objects.bulk_create(
                [
                    Exercise(
                        lesson=item["lesson"],
                        type=item["type"],
                        question=item["question"],
                        choices_json=item["choices_json"],
                        correct_answer=item["correct_answer"],
                        difficulty=item["difficulty"],
                        curriculum_tag=item["curriculum_tag"],
                        created_by_ai=True,
                    )
                    for item in generated_payloads
                ]
            )
            return Response(ExerciseAdminSerializer(created, many=True).data, status=status.HTTP_201_CREATED)
        except AIRateLimitError:
            return Response(
                {"detail": "Le service IA est temporairement surcharge. Merci de reessayer dans quelques secondes."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except AIServiceError:
            return Response({"detail": "Erreur IA, reessayez"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class AdaptiveExercisesView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AdaptiveGenerateRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        subject_id = serializer.validated_data["subject_id"]
        lesson_id = serializer.validated_data.get("lesson_id")
        count = serializer.validated_data.get("count", 5)

        try:
            subject = Subject.objects.select_related("level").get(id=subject_id)
        except Subject.DoesNotExist:
            return Response({"detail": "Matiere introuvable."}, status=status.HTTP_404_NOT_FOUND)

        if lesson_id is not None:
            try:
                lesson = Lesson.objects.select_related("subject__level").get(id=lesson_id, subject_id=subject_id)
            except Lesson.DoesNotExist:
                return Response({"detail": "Lecon introuvable pour cette matiere."}, status=status.HTTP_404_NOT_FOUND)
        else:
            lesson = Lesson.objects.filter(subject_id=subject_id).order_by("-created_at").first()
            if lesson is None:
                return Response({"detail": "Aucune lecon disponible pour cette matiere."}, status=status.HTTP_404_NOT_FOUND)

        rate_key = f"ai:adaptive:{request.user.id}:{subject.id}:{lesson.id}"
        if not cache.add(rate_key, "1", timeout=30):
            return Response(
                {"detail": "Veuillez patienter 30 secondes avant de regenerer des exercices."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        mastery = (
            StudentMastery.objects.filter(user=request.user, subject=subject, lesson=lesson).first()
            or StudentMastery.objects.filter(user=request.user, subject=subject, lesson__isnull=True).first()
        )
        difficulty = mastery.difficulty_hint if mastery else 2

        wrong_qs = (
            Submission.objects.filter(
                user=request.user,
                exercise__lesson__subject=subject,
                is_correct=False,
            )
            .select_related("exercise", "exercise__lesson")
            .order_by("-created_at")
        )
        if lesson_id is not None:
            wrong_qs = wrong_qs.filter(exercise__lesson=lesson)

        weaknesses = [
            {
                "question": row.exercise.question,
                "expected_answer": row.exercise.correct_answer,
                "user_answer": row.answer,
            }
            for row in wrong_qs[:10]
        ]

        try:
            generated = generate_adaptive_exercises(
                subject=subject,
                lesson=lesson,
                difficulty=difficulty,
                count=count,
                weaknesses=weaknesses,
            )
            curriculum_tag = build_curriculum_tag(subject.level.name, subject.name, "ADAPTIVE")
            to_create = [
                Exercise(
                    lesson=item["lesson"],
                    type=item["type"],
                    question=item["question"],
                    choices_json=item["choices_json"],
                    correct_answer=item["correct_answer"],
                    difficulty=item["difficulty"],
                    curriculum_tag=curriculum_tag,
                    created_by_ai=True,
                    ai_reason=item.get("reason"),
                    ai_owner=request.user,
                )
                for item in generated["exercises"]
            ]
            created = Exercise.objects.bulk_create(to_create, batch_size=200)

            AdaptiveRecommendation.objects.create(
                user=request.user,
                lesson=lesson,
                subject=subject,
                reason=generated.get("recommendation_reason", "Exercices adaptes a vos besoins du moment."),
                priority=4 if difficulty <= 2 else 2,
            )

            return Response(
                {
                    "difficulty": difficulty,
                    "recommendation_reason": generated.get("recommendation_reason", ""),
                    "exercises": ExercisePublicSerializer(created, many=True).data,
                },
                status=status.HTTP_201_CREATED,
            )
        except AIRateLimitError:
            return Response(
                {"detail": "Le service IA est temporairement surcharge. Merci de reessayer dans quelques secondes."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except AIServiceError:
            return Response({"detail": "Erreur IA, reessayez"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

