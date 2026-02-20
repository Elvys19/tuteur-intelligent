from django.contrib.auth.models import User
from django.contrib.auth.models import Group
from django.contrib.auth import authenticate
import logging
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .permissions import ROLE_ELEVE, ROLE_ADMIN
from .models import UserProfile
from .serializers import RegisterSerializer

logger = logging.getLogger(__name__)


def ensure_default_role_groups():
    Group.objects.get_or_create(name=ROLE_ELEVE)
    Group.objects.get_or_create(name=ROLE_ADMIN)
    # Backward compatibility for older datasets
    Group.objects.get_or_create(name="Eleve")
    Group.objects.get_or_create(name="Admin")


def ensure_user_profile(user):
    """Ensure user has a profile"""
    profile, created = UserProfile.objects.get_or_create(user=user)
    return profile


def serialize_user(user):
    profile = ensure_user_profile(user)
    level = getattr(profile, "level", None)
    is_admin = bool(user.is_staff) or bool(user.is_superuser)
    role = "admin" if is_admin else "student"
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "is_admin": is_admin,
        "is_staff": bool(user.is_staff),
        "is_superuser": bool(user.is_superuser),
        "role": role,
        "date_of_birth": getattr(profile, "date_of_birth", None),
        "level": {"id": level.id, "name": level.name} if level else None,
    }


def build_auth_payload(user):
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    refresh_token = str(refresh)
    return {
        "token": access_token,
        "access": access_token,
        "refresh": refresh_token,
        "user": serialize_user(user),
    }


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    ensure_default_role_groups()
    print(request.data)
    logger.info("register_payload_keys=%s", list(getattr(request, "data", {}).keys()))

    serializer = RegisterSerializer(data=request.data)
    if not serializer.is_valid():
        logger.info("register_validation_failed fields=%s", list(serializer.errors.keys()))
        return Response(
            {"detail": "Formulaire invalide.", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = serializer.save()
    eleve_group = Group.objects.get(name=ROLE_ELEVE)
    user.groups.add(eleve_group)
    
    # Create user profile
    profile = ensure_user_profile(user)
    profile.full_name = f'{user.first_name} {user.last_name}'.strip() if (user.first_name or user.last_name) else profile.full_name
    profile.save(update_fields=['full_name'])
    logger.info("register_success user_id=%s", user.id)
    
    return Response({"success": True, "user": user.username}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = str(request.data.get('username', '')).strip()
    password = str(request.data.get('password', ''))
    if not username or not password:
        fields = {}
        if not username:
            fields['username'] = ['Ce champ est obligatoire.']
        if not password:
            fields['password'] = ['Ce champ est obligatoire.']
        return Response(
            {'detail': 'username et password sont obligatoires.', 'fields': fields},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response(
            {
                'detail': 'Identifiants invalides.',
                'fields': {'username': ['Nom d utilisateur ou mot de passe incorrect.']},
            },
            status=status.HTTP_401_UNAUTHORIZED,
        )

    print("LOGIN USER:", user.username, bool(user.is_staff), bool(user.is_superuser))
    return Response(build_auth_payload(user), status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    user = request.user
    role = 'student'
    try:
        print("AUTH/ME", getattr(request.user, "username", ""), bool(getattr(request.user, "is_staff", False)), bool(getattr(request.user, "is_superuser", False)))
        is_admin = bool(getattr(user, "is_staff", False)) or bool(getattr(user, "is_superuser", False))
        role = 'admin' if is_admin else 'student'
        ensure_default_role_groups()
        if not user or not user.is_authenticated:
            return Response(
                {'detail': 'Authentification requise.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        profile = None
        level = None
        try:
            profile = ensure_user_profile(user)
            level = getattr(profile, 'level', None)
        except Exception:
            logger.exception("auth_me_profile_unavailable user_id=%s", user.id)

        payload = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'is_admin': is_admin,
            'is_staff': bool(user.is_staff),
            'is_superuser': bool(user.is_superuser),
            'role': role,
            'date_of_birth': getattr(profile, 'date_of_birth', None),
            'level': {'id': level.id, 'name': level.name} if level else None,
            'created_at': getattr(profile, 'created_at', None),
        }
        logger.info(
            "auth_me_debug username=%s is_staff=%s is_superuser=%s role=%s",
            getattr(user, "username", ""),
            bool(getattr(user, "is_staff", False)),
            bool(getattr(user, "is_superuser", False)),
            role,
        )
        logger.debug("auth_me user_id=%s username=%s", user.id, user.username)
        return Response(payload, status=status.HTTP_200_OK)
    except Exception:
        logger.exception("auth_me_failed")
        logger.info(
            "auth_me_debug_fallback username=%s is_staff=%s is_superuser=%s role=%s",
            getattr(user, "username", ""),
            bool(getattr(user, "is_staff", False)),
            bool(getattr(user, "is_superuser", False)),
            role,
        )
        # Fallback safe payload: never fail hard for /auth/me
        return Response(
            {
                'id': user.id if user and user.is_authenticated else None,
                'username': getattr(user, 'username', ''),
                'email': getattr(user, 'email', ''),
                'first_name': getattr(user, 'first_name', ''),
                'last_name': getattr(user, 'last_name', ''),
                'is_admin': bool(getattr(user, 'is_staff', False)) or bool(getattr(user, 'is_superuser', False)),
                'is_staff': bool(getattr(user, 'is_staff', False)),
                'is_superuser': bool(getattr(user, 'is_superuser', False)),
                'role': role,
                'level': None,
            },
            status=status.HTTP_200_OK,
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def whoami(request):
    return me(request)


# we will expose TokenObtainPairView and TokenRefreshView directly in urls
