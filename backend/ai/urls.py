from django.urls import path

from .views import AIChatStreamView, AIChatView, AdaptiveExercisesView, ChatView, ConversationResetView, ExplainView, GenerateExercisesView, HintView


urlpatterns = [
    path("explain/", ExplainView.as_view(), name="ai_explain"),
    path("chat/", ChatView.as_view(), name="ai_chat"),
    path("chat-legacy/", AIChatView.as_view(), name="ai_chat_legacy"),
    path("chat/stream/", AIChatStreamView.as_view(), name="ai_chat_stream"),
    path("hint/", HintView.as_view(), name="ai_hint"),
    path("generate/", GenerateExercisesView.as_view(), name="ai_generate"),
    path("generate-exercises/", GenerateExercisesView.as_view(), name="ai_generate_exercises"),
    path("adaptive-exercises/", AdaptiveExercisesView.as_view(), name="ai_adaptive_exercises"),
    path("conversation/<int:lesson_id>/", ConversationResetView.as_view(), name="ai_conversation_reset"),
]
