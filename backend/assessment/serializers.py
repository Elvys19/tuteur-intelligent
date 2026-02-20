from rest_framework import serializers

from .models import Exercise, Submission
from .utils import validate_curriculum_tag


class ExerciseBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = (
            "id",
            "lesson",
            "type",
            "interaction_type",
            "question",
            "choices_json",
            "media_json",
            "difficulty",
            "curriculum_tag",
            "created_by_ai",
            "ai_reason",
        )

    def validate_curriculum_tag(self, value):
        if value and not validate_curriculum_tag(value):
            raise serializers.ValidationError("Format curriculum_tag invalide. Attendu : 'BF_[LEVEL]_[SUBJECT]_[TOPIC]'.")
        return value

    def validate(self, attrs):
        exercise_type = attrs.get("type", getattr(self.instance, "type", None))
        interaction_type = attrs.get("interaction_type", getattr(self.instance, "interaction_type", None))
        choices = attrs.get("choices_json", getattr(self.instance, "choices_json", None))
        if exercise_type == Exercise.TYPE_SHORT and interaction_type == Exercise.TYPE_QCM:
            attrs["interaction_type"] = Exercise.TYPE_SHORT
            interaction_type = Exercise.TYPE_SHORT

        if exercise_type == Exercise.TYPE_QCM and (not isinstance(choices, list) or len(choices) < 2):
            raise serializers.ValidationError("Un QCM doit avoir au moins 2 choix.")
        if interaction_type == Exercise.TYPE_QCM and (not isinstance(choices, list) or len(choices) < 2):
            raise serializers.ValidationError("Un exercice interactif de type QCM doit avoir au moins 2 choix.")

        return attrs


class ExercisePublicSerializer(ExerciseBaseSerializer):
    pass


class ExerciseAdminSerializer(ExerciseBaseSerializer):
    correct_answer = serializers.CharField(required=False, allow_blank=True)

    class Meta(ExerciseBaseSerializer.Meta):
        fields = ExerciseBaseSerializer.Meta.fields + ("correct_answer",)

    def validate(self, attrs):
        attrs = super().validate(attrs)
        exercise_type = attrs.get("type", getattr(self.instance, "type", None))
        interaction_type = attrs.get("interaction_type", getattr(self.instance, "interaction_type", None))
        choices = attrs.get("choices_json", getattr(self.instance, "choices_json", None))
        correct_answer = attrs.get("correct_answer", getattr(self.instance, "correct_answer", None))

        if exercise_type == Exercise.TYPE_QCM and correct_answer is not None and choices and correct_answer not in choices:
            raise serializers.ValidationError("La bonne reponse doit etre dans choices_json pour un QCM.")
        if interaction_type == Exercise.TYPE_QCM and correct_answer is not None and choices and correct_answer not in choices:
            raise serializers.ValidationError("La bonne reponse doit etre dans choices_json pour un QCM interactif.")

        if correct_answer in (None, "") and not getattr(self.instance, "correct_answer", None):
            raise serializers.ValidationError("Le champ correct_answer est obligatoire.")

        return attrs


class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ("id", "user", "exercise", "answer", "is_correct", "score", "feedback", "created_at")
        read_only_fields = ("user", "is_correct", "score", "feedback", "created_at")


class QuizAnswerItemSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField(required=False)
    question_id = serializers.IntegerField(required=False)
    answer = serializers.CharField(allow_blank=True)

    def validate(self, attrs):
        if attrs.get("exercise_id") is None and attrs.get("question_id") is None:
            raise serializers.ValidationError("exercise_id ou question_id est requis.")
        return attrs


class SubmitQuizSerializer(serializers.Serializer):
    lesson_id = serializers.IntegerField()
    answers = QuizAnswerItemSerializer(many=True)
    duration_seconds = serializers.IntegerField(required=False, min_value=0, default=0)
