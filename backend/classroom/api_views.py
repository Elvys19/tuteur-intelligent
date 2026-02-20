from django.contrib.auth.models import User
from django.db.models import Prefetch
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.permissions import IsAdminRole

from .models import ClassAssignment, ClassGroup, ClassMembership
from .serializers import (
    ClassAssignmentCreateSerializer,
    ClassAssignmentSerializer,
    ClassGroupSerializer,
    ClassMembershipSerializer,
    ClassStudentActionSerializer,
    MeClassSerializer,
)


class AdminClassListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def get(self, request):
        rows = ClassGroup.objects.select_related("level", "created_by").prefetch_related("memberships")
        return Response(ClassGroupSerializer(rows, many=True).data)

    def post(self, request):
        serializer = ClassGroupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AdminClassDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def get_object(self, class_id):
        return ClassGroup.objects.select_related("level", "created_by").get(id=class_id)

    def get(self, request, class_id):
        try:
            class_group = self.get_object(class_id)
        except ClassGroup.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=status.HTTP_404_NOT_FOUND)

        payload = ClassGroupSerializer(class_group).data
        payload["students"] = ClassMembershipSerializer(
            class_group.memberships.select_related("student").all(),
            many=True,
        ).data
        payload["assignments"] = ClassAssignmentSerializer(
            class_group.assignments.select_related("subject", "lesson").all(),
            many=True,
        ).data
        return Response(payload)

    def put(self, request, class_id):
        try:
            class_group = self.get_object(class_id)
        except ClassGroup.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ClassGroupSerializer(class_group, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, class_id):
        try:
            class_group = self.get_object(class_id)
        except ClassGroup.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=status.HTTP_404_NOT_FOUND)
        class_group.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminClassStudentsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def get_class(self, class_id):
        return ClassGroup.objects.get(id=class_id)

    def get(self, request, class_id):
        try:
            class_group = self.get_class(class_id)
        except ClassGroup.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=status.HTTP_404_NOT_FOUND)

        rows = class_group.memberships.select_related("student").order_by("student__username")
        return Response(ClassMembershipSerializer(rows, many=True).data)

    def post(self, request, class_id):
        try:
            class_group = self.get_class(class_id)
        except ClassGroup.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=status.HTTP_404_NOT_FOUND)

        action_serializer = ClassStudentActionSerializer(data=request.data)
        action_serializer.is_valid(raise_exception=True)
        data = action_serializer.validated_data

        user = None
        if data.get("user_id"):
            user = User.objects.filter(id=data["user_id"]).first()
        if user is None and data.get("email"):
            user = User.objects.filter(email__iexact=data["email"]).first()

        if user is None:
            return Response({"detail": "Utilisateur introuvable."}, status=status.HTTP_404_NOT_FOUND)

        action = data["action"]
        if action == "add":
            membership, created = ClassMembership.objects.get_or_create(
                class_group=class_group,
                student=user,
                defaults={"role": data.get("role") or ClassMembership.ROLE_STUDENT},
            )
            if not created and data.get("role") and membership.role != data.get("role"):
                membership.role = data["role"]
                membership.save(update_fields=["role"])
            detail = "Eleve ajoute a la classe." if created else "Eleve deja present dans la classe."
        else:
            deleted, _ = ClassMembership.objects.filter(class_group=class_group, student=user).delete()
            if deleted:
                detail = "Eleve retire de la classe."
            else:
                detail = "Eleve non present dans la classe."

        rows = class_group.memberships.select_related("student").order_by("student__username")
        return Response({"detail": detail, "students": ClassMembershipSerializer(rows, many=True).data})


class AdminClassAssignmentsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def get_class(self, class_id):
        return ClassGroup.objects.get(id=class_id)

    def get(self, request, class_id):
        try:
            class_group = self.get_class(class_id)
        except ClassGroup.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=status.HTTP_404_NOT_FOUND)

        rows = class_group.assignments.select_related("subject", "lesson")
        return Response(ClassAssignmentSerializer(rows, many=True).data)

    def post(self, request, class_id):
        try:
            class_group = self.get_class(class_id)
        except ClassGroup.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ClassAssignmentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        assignment = ClassAssignment.objects.create(
            class_group=class_group,
            subject=data.get("subject"),
            lesson=data.get("lesson"),
            notes=data.get("notes") or "",
        )
        return Response(ClassAssignmentSerializer(assignment).data, status=status.HTTP_201_CREATED)


class MyClassesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        memberships = (
            ClassMembership.objects.filter(student=request.user)
            .select_related("class_group__level")
            .prefetch_related(
                Prefetch(
                    "class_group__assignments",
                    queryset=ClassAssignment.objects.select_related("subject", "lesson"),
                )
            )
        )
        classes = [membership.class_group for membership in memberships]
        return Response({"classes": MeClassSerializer(classes, many=True).data})
