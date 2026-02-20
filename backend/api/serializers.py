from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile
from gamification.models import GamificationProfile, UserBadge
from progress.models import Mastery


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)

    def validate(self, attrs):
        username = attrs.get("username", "").strip()
        if User.objects.filter(username=username).exists():
            raise serializers.ValidationError({"username": ["nom d utilisateur deja existant"]})
        attrs["username"] = username
        attrs["email"] = attrs.get("email", "").strip()
        attrs["first_name"] = attrs.get("first_name", "").strip()
        attrs["last_name"] = attrs.get("last_name", "").strip()
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
        )


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile"""
    level_name = serializers.CharField(source='level.name', read_only=True)
    level_id = serializers.IntegerField(source='level.id', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ('id', 'user', 'full_name', 'bio', 'avatar', 'level', 'level_id', 'level_name',
                  'date_of_birth',
                  'theme', 'notifications_enabled', 'email_notifications', 
                  'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')


class BadgeDetailSerializer(serializers.Serializer):
    """Serializer for user badges"""
    name = serializers.CharField()
    description = serializers.CharField()
    icon = serializers.CharField()
    awarded_at = serializers.DateTimeField()


class UserDetailedSerializer(serializers.ModelSerializer):
    """Detailed user info with gamification and progress"""
    profile = UserProfileSerializer(read_only=True)
    gamification = serializers.SerializerMethodField()
    masteries = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    date_of_birth = serializers.DateField(source='profile.date_of_birth', read_only=True)
    level = serializers.SerializerMethodField()
    is_admin = serializers.SerializerMethodField()
    is_staff = serializers.BooleanField(read_only=True)
    is_superuser = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'date_of_birth',
            'level',
            'is_admin',
            'is_staff',
            'is_superuser',
            'role',
            'profile',
            'gamification',
            'masteries',
        )
        read_only_fields = ('id', 'username')
    
    def get_gamification(self, obj):
        """Get user's XP, badges, and streak"""
        try:
            profile = GamificationProfile.objects.get(user=obj)
            badges_qs = UserBadge.objects.filter(user=obj).select_related('badge')
            badges = [
                {
                    'name': ub.badge.name,
                    'description': ub.badge.description,
                    'icon': ub.badge.icon,
                    'awarded_at': ub.awarded_at,
                }
                for ub in badges_qs
            ]
            return {
                'xp_total': profile.xp_total or 0,
                'streak_days': profile.streak_days or 0,
                'last_activity_date': profile.last_activity_date,
                'badges': badges,
            }
        except GamificationProfile.DoesNotExist:
            return {
                'xp_total': 0,
                'streak_days': 0,
                'last_activity_date': None,
                'badges': [],
            }
    
    def get_masteries(self, obj):
        """Get user's subject masteries"""
        masteries = Mastery.objects.filter(user=obj).select_related('subject')
        return [
            {
                'subject': m.subject.name,
                'mastery_score': m.mastery_score,
            }
            for m in masteries
        ]

    def get_role(self, obj):
        return "admin" if bool(getattr(obj, "is_staff", False)) or bool(getattr(obj, "is_superuser", False)) else "student"

    def get_is_admin(self, obj):
        return bool(getattr(obj, "is_staff", False)) or bool(getattr(obj, "is_superuser", False))

    def get_level(self, obj):
        profile = getattr(obj, 'profile', None)
        level = getattr(profile, 'level', None)
        if not level:
            return None
        return {'id': level.id, 'name': level.name}
