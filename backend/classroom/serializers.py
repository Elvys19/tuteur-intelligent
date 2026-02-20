from rest_framework import serializers

from content.models import Lesson, Subject

from .models import ClassAssignment, ClassGroup, ClassMembership


class ClassGroupSerializer(serializers.ModelSerializer):
    level_name = serializers.CharField(source="level.name", read_only=True)
    students_count = serializers.SerializerMethodField()

    class Meta:
        model = ClassGroup
        fields = ("id", "name", "level", "level_name", "created_by", "created_at", "students_count")
        read_only_fields = ("created_by", "created_at", "students_count", "level_name")

    def get_students_count(self, obj):
        return obj.memberships.count()


class ClassMembershipSerializer(serializers.ModelSerializer):
    student_username = serializers.CharField(source="student.username", read_only=True)
    student_email = serializers.CharField(source="student.email", read_only=True)

    class Meta:
        model = ClassMembership
        fields = ("id", "class_group", "student", "student_username", "student_email", "role", "joined_at")
        read_only_fields = ("joined_at", "student_username", "student_email")


class ClassStudentActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=("add", "remove"), default="add")
    user_id = serializers.IntegerField(required=False)
    email = serializers.EmailField(required=False)
    role = serializers.CharField(required=False, default=ClassMembership.ROLE_STUDENT)

    def validate(self, attrs):
        if not attrs.get("user_id") and not attrs.get("email"):
            raise serializers.ValidationError("Fournir user_id ou email.")
        return attrs


class ClassAssignmentSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    lesson_title = serializers.CharField(source="lesson.title", read_only=True)

    class Meta:
        model = ClassAssignment
        fields = (
            "id",
            "class_group",
            "subject",
            "subject_name",
            "lesson",
            "lesson_title",
            "assigned_at",
            "notes",
        )
        read_only_fields = ("assigned_at", "subject_name", "lesson_title")

    def validate(self, attrs):
        subject = attrs.get("subject")
        lesson = attrs.get("lesson")

        if not subject and not lesson:
            raise serializers.ValidationError("Selectionner au moins une matiere ou une lecon.")

        if lesson and subject and lesson.subject_id != subject.id:
            raise serializers.ValidationError("La lecon ne correspond pas a la matiere selectionnee.")

        return attrs


class ClassAssignmentCreateSerializer(serializers.Serializer):
    subject_id = serializers.IntegerField(required=False)
    lesson_id = serializers.IntegerField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def validate(self, attrs):
        subject_id = attrs.get("subject_id")
        lesson_id = attrs.get("lesson_id")
        if not subject_id and not lesson_id:
            raise serializers.ValidationError("Selectionner une matiere ou une lecon.")

        subject = None
        lesson = None

        if subject_id:
            try:
                subject = Subject.objects.select_related("level").get(id=subject_id)
            except Subject.DoesNotExist as exc:
                raise serializers.ValidationError("Matiere introuvable.") from exc

        if lesson_id:
            try:
                lesson = Lesson.objects.select_related("subject").get(id=lesson_id)
            except Lesson.DoesNotExist as exc:
                raise serializers.ValidationError("Lecon introuvable.") from exc

        if lesson and subject and lesson.subject_id != subject.id:
            raise serializers.ValidationError("La lecon ne correspond pas a la matiere selectionnee.")

        if lesson and not subject:
            subject = lesson.subject

        attrs["subject"] = subject
        attrs["lesson"] = lesson
        return attrs


class MeClassAssignmentSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    lesson_title = serializers.CharField(source="lesson.title", read_only=True)

    class Meta:
        model = ClassAssignment
        fields = ("id", "subject", "subject_name", "lesson", "lesson_title", "assigned_at", "notes")


class MeClassSerializer(serializers.ModelSerializer):
    level_name = serializers.CharField(source="level.name", read_only=True)
    assignments = serializers.SerializerMethodField()

    class Meta:
        model = ClassGroup
        fields = ("id", "name", "level", "level_name", "created_at", "assignments")

    def get_assignments(self, obj):
        rows = obj.assignments.select_related("subject", "lesson").all()
        return MeClassAssignmentSerializer(rows, many=True).data
