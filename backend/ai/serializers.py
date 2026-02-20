from rest_framework import serializers


class ExplainRequestSerializer(serializers.Serializer):
    lesson_id = serializers.IntegerField()
    question = serializers.CharField(required=False, allow_blank=True, max_length=400)


class HintRequestSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    user_answer = serializers.CharField(required=False, allow_blank=True, max_length=400)


class GenerateRequestSerializer(serializers.Serializer):
    subject_id = serializers.IntegerField()
    lesson_id = serializers.IntegerField(required=False, allow_null=True)
    difficulty = serializers.IntegerField(required=False, min_value=1, max_value=5, default=3)
    count = serializers.IntegerField(required=False, min_value=1, max_value=10, default=5)
    curriculum_tag = serializers.CharField(required=False, allow_blank=True, allow_null=True, max_length=128)


class AdaptiveGenerateRequestSerializer(serializers.Serializer):
    subject_id = serializers.IntegerField()
    lesson_id = serializers.IntegerField(required=False, allow_null=True)
    count = serializers.IntegerField(required=False, min_value=1, max_value=10, default=5)


class ChatHistoryItemSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=["user", "assistant"])
    content = serializers.CharField(max_length=2000)


class LegacyChatRequestSerializer(serializers.Serializer):
    lesson_id = serializers.IntegerField()
    message = serializers.CharField(max_length=2000)
    client_action_id = serializers.CharField(required=False, allow_blank=True, max_length=80)
    history = ChatHistoryItemSerializer(many=True, required=False)

    def validate_message(self, value):
        clean = str(value or "").strip()
        if not clean:
            raise serializers.ValidationError("Le message ne peut pas etre vide.")
        return clean


class ChatMessageSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=["user", "assistant"])
    content = serializers.CharField(min_length=1, max_length=1200)

    def validate_content(self, value):
        clean = str(value or "").strip()
        if not clean:
            raise serializers.ValidationError("Le contenu du message est obligatoire.")
        return clean


class ChatRequestSerializer(serializers.Serializer):
    messages = serializers.ListField(
        child=ChatMessageSerializer(),
        min_length=1,
        max_length=12,
    )
    context = serializers.DictField(required=False)
