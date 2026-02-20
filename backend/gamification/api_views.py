from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import GamificationProfile, UserBadge


class MyGamificationView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        profile, _ = GamificationProfile.objects.get_or_create(user=user)

        badges_qs = UserBadge.objects.filter(user=user).select_related('badge')
        badges = [
            {
                'name': ub.badge.name,
                'description': ub.badge.description,
                'icon': ub.badge.icon,
                'awarded_at': ub.awarded_at,
            }
            for ub in badges_qs
        ]

        data = {
            'xp_total': profile.xp_total or 0,
            'streak_days': profile.streak_days or 0,
            'last_activity_date': profile.last_activity_date,
            'badges': badges,
        }

        return Response(data)
