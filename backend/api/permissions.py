from rest_framework.permissions import BasePermission, SAFE_METHODS


ROLE_ADMIN = "ROLE_ADMIN"
ROLE_ELEVE = "ROLE_ELEVE"

ADMIN_ALIASES = {"ADMIN", "ROLE_ADMIN", "Admin"}
ELEVE_ALIASES = {"ELEVE", "ROLE_ELEVE", "Eleve", "STUDENT"}


def get_user_role(user):
    if not user or not user.is_authenticated:
        return None
    group_names = set(user.groups.values_list("name", flat=True))

    if user.is_superuser or user.is_staff or group_names.intersection(ADMIN_ALIASES):
        return ROLE_ADMIN
    if group_names.intersection(ELEVE_ALIASES):
        return ROLE_ELEVE
    return ROLE_ELEVE


class IsAuthenticatedReadOnlyOrAdminWrite(BasePermission):
    """
    - GET/HEAD/OPTIONS: any authenticated user (eleve/admin)
    - POST/PUT/PATCH/DELETE: admin only
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return get_user_role(user) == ROLE_ADMIN


class IsEleveOrAdmin(BasePermission):
    """
    Authenticated user allowed for actions reserved to learning flow.
    """

    def has_permission(self, request, view):
        role = get_user_role(request.user)
        return role in {ROLE_ELEVE, ROLE_ADMIN}


class IsAdminUserRole(BasePermission):
    """
    Permission admin stricte:
    - True si request.user.role == "ADMIN"
    - Fallback groupes/staff/superuser si l'attribut role n'existe pas
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        raw_role = getattr(user, "role", None)
        if raw_role is not None:
            return str(raw_role).upper() in {"ADMIN", "ROLE_ADMIN"}

        return str(get_user_role(user)).upper() == ROLE_ADMIN


class IsAdminRole(BasePermission):
    """
    Permission admin attendue pour les endpoints CRUD admin.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        raw_role = getattr(user, "role", None)
        if raw_role is not None:
            return str(raw_role).upper() in {"ADMIN", "ROLE_ADMIN"}

        return str(get_user_role(user)).upper() == ROLE_ADMIN


class IsAdminUserCustom(BasePermission):
    """
    Admin si staff/superuser/groupe admin, compatible avec front role=admin.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        raw_role = getattr(user, "role", None)
        if raw_role is not None and str(raw_role).lower() == "admin":
            return True

        return bool(getattr(user, "is_staff", False)) or bool(getattr(user, "is_superuser", False)) or str(get_user_role(user)).upper() == ROLE_ADMIN
