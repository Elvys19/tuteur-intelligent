import unicodedata
import logging

from django.db.models import Q
from django.db.utils import OperationalError, ProgrammingError
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.permissions import (
    IsAuthenticatedReadOnlyOrAdminWrite,
    IsEleveOrAdmin,
    ROLE_ADMIN,
    get_user_role,
)
from content.models import Lesson

from .models import Exercise, QuizAttempt, Submission
from .serializers import (
    ExerciseAdminSerializer,
    ExercisePublicSerializer,
    SubmissionSerializer,
    SubmitQuizSerializer,
)

logger = logging.getLogger(__name__)


def normalize_text(value):
    if value is None:
        return ""
    output = str(value).strip()
    output = unicodedata.normalize("NFKD", output)
    output = "".join(ch for ch in output if not unicodedata.combining(ch))
    output = output.lower()
    output = " ".join(output.split())
    return output


def format_user_name(user):
    full_name = f"{(user.first_name or '').strip()} {(user.last_name or '').strip()}".strip()
    return full_name or user.username


def _match_keywords(user_answer, correct_answer):
    expected = str(correct_answer or "").strip()
    if not expected:
        return bool(str(user_answer or "").strip())
    variants = [normalize_text(item) for item in expected.split("|") if str(item).strip()]
    actual = normalize_text(user_answer)
    if not variants:
        return bool(actual)
    return all(token in actual for token in variants)


def evaluate_exercise_answer(exercise, user_answer):
    interaction_type = getattr(exercise, "interaction_type", None) or exercise.type
    question = str(getattr(exercise, "question", "") or "").lower()
    if interaction_type == Exercise.TYPE_QCM and exercise.type == Exercise.TYPE_SHORT:
        if "dessin" in question or "trace" in question:
            interaction_type = Exercise.INTERACTION_DRAWING
        elif "comprehension" in question or "comprehension" in normalize_text(question):
            interaction_type = Exercise.INTERACTION_COMPREHENSION
        elif "application" in question:
            interaction_type = Exercise.INTERACTION_APPLICATION
        elif "ouverte" in question:
            interaction_type = Exercise.INTERACTION_OPEN
        else:
            interaction_type = Exercise.TYPE_SHORT
    if interaction_type == Exercise.TYPE_QCM:
        return normalize_text(user_answer) == normalize_text(exercise.correct_answer)
    if interaction_type == Exercise.TYPE_SHORT:
        return _match_keywords(user_answer, exercise.correct_answer)
    if interaction_type in {
        Exercise.INTERACTION_OPEN,
        Exercise.INTERACTION_COMPREHENSION,
        Exercise.INTERACTION_APPLICATION,
    }:
        return _match_keywords(user_answer, exercise.correct_answer)
    if interaction_type == Exercise.INTERACTION_DRAWING:
        return bool(str(user_answer or "").strip())
    return normalize_text(user_answer) == normalize_text(exercise.correct_answer)


class ExerciseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedReadOnlyOrAdminWrite]

    def get_serializer_class(self):
        if get_user_role(self.request.user) == ROLE_ADMIN:
            return ExerciseAdminSerializer
        return ExercisePublicSerializer

    def get_queryset(self):
        queryset = Exercise.objects.select_related("lesson").all()

        lesson_id = self.request.query_params.get("lesson_id")
        curriculum_tag = self.request.query_params.get("curriculum_tag")

        if lesson_id:
            queryset = queryset.filter(lesson_id=lesson_id)

        if curriculum_tag:
            queryset = queryset.filter(curriculum_tag=curriculum_tag)

        if get_user_role(self.request.user) != ROLE_ADMIN:
            queryset = queryset.filter(Q(ai_owner__isnull=True) | Q(ai_owner=self.request.user))

        return queryset.order_by("difficulty", "id")


class SubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = SubmissionSerializer
    permission_classes = [IsEleveOrAdmin]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        queryset = Submission.objects.select_related("exercise", "user").order_by("-id")
        if get_user_role(self.request.user) == ROLE_ADMIN:
            return queryset
        return queryset.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        # Quiz-style payload compatibility:
        # {lesson_id: int, answers: [{exercise_id|question_id, answer}]}
        if "lesson_id" in request.data and "answers" in request.data:
            quiz_serializer = SubmitQuizSerializer(data=request.data)
            try:
                quiz_serializer.is_valid(raise_exception=True)
            except Exception as exc:
                return Response(
                    {"detail": "Entree invalide", "errors": getattr(exc, "detail", str(exc))},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            lesson_id = quiz_serializer.validated_data["lesson_id"]
            answers = quiz_serializer.validated_data["answers"]

            try:
                lesson = Lesson.objects.get(id=lesson_id)
            except Lesson.DoesNotExist:
                return Response({"detail": "Lecon introuvable"}, status=status.HTTP_404_NOT_FOUND)

            try:
                exercises = list(Exercise.objects.filter(lesson=lesson).order_by("difficulty", "id"))
                if not exercises:
                    return Response({"detail": "Aucun exercice pour cette lecon."}, status=status.HTTP_404_NOT_FOUND)

                exercise_map = {exercise.id: exercise for exercise in exercises}
                score = 0
                correction = []
                for item in answers:
                    question_id = item.get("exercise_id") or item.get("question_id")
                    user_answer = item.get("answer", "")
                    exercise = exercise_map.get(question_id)
                    if not exercise:
                        continue
                    is_correct = evaluate_exercise_answer(exercise, user_answer)
                    if is_correct:
                        score += 1
                    correction.append(
                        {
                            "exercise_id": exercise.id,
                            "interaction_type": getattr(exercise, "interaction_type", exercise.type),
                            "question": exercise.question,
                            "user_answer": str(user_answer or ""),
                            "correct_answer": exercise.correct_answer,
                            "is_correct": is_correct,
                        }
                    )

                total = len(exercises)
                percentage = round((score / total) * 100, 2) if total else 0.0
                score_on_20 = int(round((score / total) * 20)) if total else 0
                if score_on_20 >= 15:
                    mention = "Excellent"
                elif score_on_20 >= 10:
                    mention = "Bien"
                elif score_on_20 >= 5:
                    mention = "Passable"
                else:
                    mention = "Insuffisant"

                return Response(
                    {
                        "score": score,
                        "total": total,
                        "score_on_20": score_on_20,
                        "percentage": percentage,
                        "mention": mention,
                        "correction": correction,
                    },
                    status=status.HTTP_200_OK,
                )
            except Exception:
                logger.exception("submissions_quiz_failed lesson_id=%s user_id=%s", lesson_id, getattr(request.user, "id", None))
                return Response(
                    {"detail": "Erreur interne lors de la soumission du quiz."},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        incoming = request.data.copy()
        if "exercise" not in incoming:
            if incoming.get("exercise_id") is not None:
                incoming["exercise"] = incoming.get("exercise_id")
            elif incoming.get("question_id") is not None:
                incoming["exercise"] = incoming.get("question_id")

        serializer = self.get_serializer(data=incoming)
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as exc:
            return Response(
                {"detail": "Entree invalide", "errors": getattr(exc, "detail", str(exc))},
                status=status.HTTP_400_BAD_REQUEST,
            )

        exercise = serializer.validated_data["exercise"]
        answer = serializer.validated_data["answer"]

        is_correct = evaluate_exercise_answer(exercise, answer)
        score = 1.0 if is_correct else 0.0
        if is_correct:
            feedback = "Bonne reponse. Continue comme ca."
        else:
            base_feedback = f"Mauvaise reponse. Reponse attendue : {exercise.correct_answer}"
            if exercise.ai_reason:
                feedback = f"{base_feedback} Indice: {exercise.ai_reason}"
            else:
                feedback = base_feedback

        submission = Submission.objects.create(
            user=request.user,
            exercise=exercise,
            answer=answer,
            is_correct=is_correct,
            score=score,
            feedback=feedback,
        )

        try:
            from progress.services import update_mastery_on_submission

            update_mastery_on_submission(request.user, exercise.lesson.subject, exercise.lesson, is_correct)
        except Exception:
            pass

        try:
            from gamification.services import on_submission_created  # type: ignore

            on_submission_created(submission)
        except (ImportError, OperationalError, ProgrammingError):
            pass
        except Exception:
            pass

        return Response(self.get_serializer(submission).data, status=status.HTTP_201_CREATED)


class SubmitQuizView(APIView):
    permission_classes = [IsEleveOrAdmin]

    @staticmethod
    def build_mention(score, total):
        if total <= 0:
            return "Insuffisant", "Commence avec quelques questions simples puis reessaie.", 0

        score_on_20 = int(round((score / total) * 20))
        if score_on_20 >= 16:
            return "Tres bien", "Excellent travail. Continue comme ca.", score_on_20
        if score_on_20 >= 14:
            return "Bien", "Bon resultat. Continue l entrainement.", score_on_20
        if score_on_20 >= 10:
            return "Assez bien", "Resultat correct. Continue pour progresser.", score_on_20
        if score_on_20 >= 6:
            return "Passable", "Tu progresses. Revois la lecon pour monter encore.", score_on_20
        return "Insuffisant", "Reprends la lecon puis refais le quiz.", score_on_20

    def post(self, request):
        try:
            serializer = SubmitQuizSerializer(data=request.data)
            try:
                serializer.is_valid(raise_exception=True)
            except Exception as exc:
                return Response(
                    {"detail": "Entree invalide", "errors": getattr(exc, "detail", str(exc))},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            lesson_id = serializer.validated_data["lesson_id"]
            answers = serializer.validated_data["answers"]
            duration_seconds = int(serializer.validated_data.get("duration_seconds", 0) or 0)

            try:
                lesson = Lesson.objects.get(id=lesson_id)
            except Lesson.DoesNotExist:
                return Response({"detail": "Lecon introuvable"}, status=status.HTTP_404_NOT_FOUND)

            exercises = list(Exercise.objects.filter(lesson=lesson).order_by("difficulty", "id"))
            exercise_map = {exercise.id: exercise for exercise in exercises}

            score = 0
            corrections = []
            for item in answers:
                question_id = item.get("exercise_id") or item.get("question_id")
                user_answer = item.get("answer", "")
                exercise = exercise_map.get(question_id)
                if not exercise:
                    continue
                is_correct = evaluate_exercise_answer(exercise, user_answer)
                if is_correct:
                    score += 1
                corrections.append(
                    {
                        "exercise_id": exercise.id,
                        "interaction_type": getattr(exercise, "interaction_type", exercise.type),
                        "question": exercise.question,
                        "user_answer": str(user_answer or ""),
                        "correct_answer": exercise.correct_answer,
                        "is_correct": is_correct,
                        "hint": "Parfait." if is_correct else (exercise.ai_reason or f"Relis la partie de la lecon: {lesson.title}."),
                    }
                )

            total = len(exercises)
            percentage = round((score / total) * 100, 2) if total else 0.0
            QuizAttempt.objects.create(
                user=request.user,
                lesson=lesson,
                score=score,
                total=total,
                duration_seconds=max(0, duration_seconds),
            )

            mention, message, score_on_20 = self.build_mention(score, total)

            return Response(
                {
                    "score": score,
                    "total": total,
                    "score_on_20": score_on_20,
                    "percentage": percentage,
                    "mention": mention,
                    "message": message,
                    "duration_seconds": max(0, duration_seconds),
                    "corrections": corrections,
                },
                status=status.HTTP_200_OK,
            )
        except Exception:
            return Response(
                {"detail": "Erreur interne lors de la soumission du quiz."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class QuizLeaderboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        lesson_id = request.query_params.get("lesson_id")
        if not lesson_id:
            return Response({"detail": "lesson_id requis"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            lesson_id_int = int(lesson_id)
        except ValueError:
            return Response({"detail": "lesson_id invalide"}, status=status.HTTP_400_BAD_REQUEST)

        rows = (
            QuizAttempt.objects.select_related("user")
            .filter(lesson_id=lesson_id_int)
            .order_by("-score", "duration_seconds", "created_at")[:20]
        )
        payload = [
            {
                "user": format_user_name(row.user),
                "score": row.score,
                "total": row.total,
                "duration_seconds": row.duration_seconds,
                "created_at": row.created_at,
            }
            for row in rows
        ]
        return Response(payload, status=status.HTTP_200_OK)


class QuizMyHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        lesson_id = request.query_params.get("lesson_id")
        queryset = QuizAttempt.objects.select_related("lesson").filter(user=request.user)
        if lesson_id:
            try:
                queryset = queryset.filter(lesson_id=int(lesson_id))
            except ValueError:
                return Response({"detail": "lesson_id invalide"}, status=status.HTTP_400_BAD_REQUEST)

        rows = queryset.order_by("-created_at", "-id")[:20]
        payload = [
            {
                "lesson_id": row.lesson_id,
                "lesson_title": row.lesson.title,
                "score": row.score,
                "total": row.total,
                "duration_seconds": row.duration_seconds,
                "created_at": row.created_at,
            }
            for row in rows
        ]
        return Response(payload, status=status.HTTP_200_OK)


