from django.core.management.base import BaseCommand
from django.db import transaction

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


CURRICULUM_PREFIX = "BF_6EME_ENGLISH"

LESSON_TITLES = [
    "Speaking — Formal and Informal Greetings",
    "Grammar — Simple Present of To Be and To Have (Affirmative)",
    "Grammar — Personal Pronouns Subject",
    "Grammar — Possessive Adjectives",
    "Vocabulary — My Schoolbag",
    "Vocabulary — In My Classroom",
    "Grammar — Possessive Pronouns",
    "Grammar — Demonstrative Pronouns",
    "Vocabulary — Cardinal Numbers",
    "Grammar — Locating Prepositions",
    "Vocabulary — Days of the Week",
    "Grammar — Present Progressive Affirmative",
    "Grammar — Present Progressive Interrogative",
    "Vocabulary — Parts of the Day",
    "Grammar — Formation of Simple Future",
    "Grammar — Simple Future Forms",
    "Vocabulary — Telling Time",
    "Grammar — Simple Past Forms",
    "Grammar — Simple Past Affirmative",
    "Speaking — Time Expressions with Past Simple",
    "Grammar — Comparative of Equality",
    "Grammar — Comparative of Inferiority",
    "Grammar — Comparative of Superiority",
    "Vocabulary — Describing People (Mood + Appearance)",
    "Vocabulary — Computer Vocabulary",
    "Vocabulary — Means of Information",
    "Vocabulary — Role of Information",
]


def lesson_svg(title):
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'>"
        "<rect width='320' height='180' fill='#ecfeff'/>"
        "<rect x='20' y='20' width='280' height='140' rx='12' fill='#bfdbfe'/>"
        "<rect x='34' y='40' width='252' height='24' rx='8' fill='#a7f3d0'/>"
        "<rect x='34' y='76' width='252' height='16' rx='6' fill='#fde68a'/>"
        f"<text x='42' y='56' font-size='11' fill='#0f172a'>{title[:34]}</text>"
        "<text x='42' y='89' font-size='10' fill='#0f172a'>Beginner English - Grade 6</text>"
        "</svg>"
    )


def build_lesson_content(title):
    lines = [
        f"<h2 style='color:#0f766e'>{title}</h2>",
        "<p>1. Definition: This lesson is for beginner English students.</p>",
        f"<p>2. Topic: We study {title}.</p>",
        "<p>3. Goal: You can understand and use this topic in simple English.</p>",
        "<p>4. Rule: Read short sentences. Use clear words.</p>",
        "<p>5. Rule: Speak slowly. Write simple correct sentences.</p>",
        "<p>6. Pattern: Subject + verb + small information.</p>",
        "<p>7. Pattern: Question form is possible with short words.</p>",
        "<p>8. Vocabulary help: Use common school and home words.</p>",
        "<p>9. Basic example 1: I am a student.</p>",
        "<p>10. Basic example 2: You are my friend.</p>",
        "<p>11. Basic example 3: He has a pencil.</p>",
        "<p>12. Basic example 4: We study English.</p>",
        "<p>13. Basic example 5: They are in class.</p>",
        "<p>14. Context example 1: In the morning, we greet the teacher.</p>",
        "<p>15. Context example 2: In class, I open my notebook.</p>",
        "<p>16. Context example 3: At home, I do my homework.</p>",
        "<p>17. Context example 4: After school, we talk with friends.</p>",
        "<p>18. Context example 5: On Monday, we have English.</p>",
        "<p>19. Mini dialogue:</p>",
        "<p>20. A: Hello! Good morning.</p>",
        "<p>21. B: Good morning. How are you?</p>",
        "<p>22. A: I am fine, thank you.</p>",
        "<p>23. B: Great. Let's start the lesson.</p>",
        "<p>24. Common mistake 1: Very long sentence with many new words.</p>",
        "<p>25. Common mistake 2: Missing verb in the sentence.</p>",
        "<p>26. Common mistake 3: Wrong order of words.</p>",
        "<p>27. Learning tip 1: Read the examples two times.</p>",
        "<p>28. Learning tip 2: Speak with a classmate for one minute.</p>",
        "<p>29. Learning tip 3: Write one new sentence every day.</p>",
        "<p>30. Summary: Understand the rule, use easy words, and practice daily.</p>",
        "<p>31. Summary: You can improve with short and regular practice.</p>",
        lesson_svg(title),
    ]
    return "\n".join(lines)


def qcm(question, choices, answer, correction):
    return {
        "type": Exercise.TYPE_QCM,
        "interaction_type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": choices,
        "correct_answer": answer,
        "ai_reason": correction,
    }


def short_ex(question, answer, correction, interaction=Exercise.INTERACTION_APPLICATION):
    return {
        "type": Exercise.TYPE_SHORT,
        "interaction_type": interaction,
        "question": question,
        "choices_json": None,
        "correct_answer": answer,
        "ai_reason": correction,
    }


def build_exercises(title):
    return [
        qcm(
            f"Multiple choice: Choose the best sentence for '{title}'.",
            ["I am happy.", "I happy am.", "Am I happy."],
            "I am happy.",
            "Use Subject + be verb + adjective.",
        ),
        short_ex(
            "Fill in the blank: I ____ a student.",
            "am",
            "With 'I', we use 'am'.",
            Exercise.INTERACTION_COMPREHENSION,
        ),
        short_ex(
            "Matching: Match words with meanings (write one correct pair).",
            "correct pair",
            "A correct pair shows you understand the vocabulary.",
            Exercise.INTERACTION_APPLICATION,
        ),
        short_ex(
            "Reordering sentence: Reorder the words -> school / at / is / she.",
            "she is at school",
            "Correct order: Subject + verb + place.",
            Exercise.INTERACTION_APPLICATION,
        ),
        short_ex(
            "Write sentence: Write one simple sentence about your class.",
            "simple sentence",
            "A good answer has subject + verb and clear meaning.",
            Exercise.INTERACTION_OPEN,
        ),
        short_ex(
            "Speaking practice: Say one greeting sentence and write it.",
            "greeting sentence",
            "Use a polite greeting like 'Good morning'.",
            Exercise.INTERACTION_OPEN,
        ),
        short_ex(
            "Translation easy: Translate to English -> Je suis fatigue.",
            "i am tired",
            "Correct translation: I am tired.",
            Exercise.INTERACTION_APPLICATION,
        ),
        short_ex(
            "True/False: 'We is in class.'",
            "false",
            "It is false. Correct form: We are in class.",
            Exercise.INTERACTION_COMPREHENSION,
        ),
        short_ex(
            "Identify rule: What rule is correct? (write one short rule).",
            "subject + verb",
            "The basic rule is subject then correct verb form.",
            Exercise.INTERACTION_COMPREHENSION,
        ),
        short_ex(
            "Create example: Create one new sentence with this lesson topic.",
            "new sentence",
            "A valid example must be simple and grammatically correct.",
            Exercise.INTERACTION_APPLICATION,
        ),
    ]


class Command(BaseCommand):
    help = "Replace all English 6eme lessons with a full beginner program (27 lessons, 10 exercises each)."

    @transaction.atomic
    def handle(self, *args, **options):
        level = (
            Level.objects.filter(name__iexact="6eme").order_by("id").first()
            or Level.objects.filter(name__iexact="6e").order_by("id").first()
            or Level.objects.filter(name__iexact="6ème").order_by("id").first()
        )
        if level is None:
            level = Level.objects.create(name="6eme", order=10, category="MIDDLE")
        elif level.category != "MIDDLE":
            level.category = "MIDDLE"
            level.save(update_fields=["category"])

        subject = Subject.objects.filter(level=level, name__iexact="English").order_by("id").first()
        if subject is None:
            subject = Subject.objects.create(level=level, name="English")

        old_lessons = Lesson.objects.filter(subject__level=level, subject__name__iexact="English")
        Exercise.objects.filter(lesson__in=old_lessons).delete()
        old_lessons.delete()

        lessons_created = 0
        exercises_created = 0

        for idx, title in enumerate(LESSON_TITLES, start=1):
            lesson = Lesson.objects.create(
                title=title,
                description=f"Beginner English lesson for grade 6: {title}.",
                content=build_lesson_content(title),
                visual_assets_json=[
                    {
                        "kind": "illustration",
                        "title": f"Illustration - {title}",
                        "caption": "Look at the picture and read the short examples.",
                        "inline_svg": lesson_svg(title),
                    }
                ],
                subject=subject,
            )
            lessons_created += 1

            rows = []
            for q_idx, ex in enumerate(build_exercises(title), start=1):
                difficulty = 1 if q_idx <= 4 else (2 if q_idx <= 7 else 3)
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=ex["type"],
                        interaction_type=ex["interaction_type"],
                        question=ex["question"],
                        choices_json=ex["choices_json"],
                        media_json=None,
                        correct_answer=ex["correct_answer"],
                        ai_reason=ex["ai_reason"],
                        difficulty=difficulty,
                        curriculum_tag=f"{CURRICULUM_PREFIX}_L{idx:02d}_Q{q_idx}",
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=200)
            exercises_created += len(rows)

        self.stdout.write(self.style.SUCCESS("English 6eme module replaced successfully"))
        self.stdout.write(f"Lessons created: {lessons_created}")
        self.stdout.write(f"Exercises created: {exercises_created}")
        self.stdout.write(f"level_id={level.id}")
        self.stdout.write(f"subject_id={subject.id}")
