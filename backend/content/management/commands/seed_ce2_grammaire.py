from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count

from assessment.models import Exercise
from content.models import Lesson, Level, Subject


def qcm(question, choices, correct):
    return {
        "type": Exercise.TYPE_QCM,
        "question": question,
        "choices_json": choices,
        "correct_answer": correct,
    }


def short(question, correct):
    return {
        "type": Exercise.TYPE_SHORT,
        "question": question,
        "choices_json": None,
        "correct_answer": correct,
    }


LESSONS_DATA = [
    {
        "title": "Les majuscules et les noms propres",
        "theme_slug": "MAJUSCULES",
        "content_html": """
<h2 style="color:#16a34a">Les majuscules et les noms propres</h2>
<p>Une phrase commence toujours par une <span style="color:#0ea5e9;font-weight:700">majuscule</span> et se termine par un <span style="color:#0ea5e9;font-weight:700">point</span> (.), un point d’interrogation (?) ou un point d’exclamation (!).</p>
<h3 style="color:#f97316">1) Quand met-on une majuscule ?</h3>
<ul>
  <li>Au début d’une phrase.</li>
  <li>Au début d’un <span style="color:#0ea5e9;font-weight:700">nom propre</span>.</li>
</ul>
<h3 style="color:#f97316">2) Les noms propres</h3>
<p>Un <b>nom propre</b> désigne une personne, un animal ou un lieu <b>précis</b>.</p>
<ul>
  <li>Personne : <b>Ali</b>, <b>Awa</b></li>
  <li>Animal : <b>Rex</b>, <b>Mimi</b></li>
  <li>Lieu : <b>Bobo-Dioulasso</b>, <b>Ouagadougou</b></li>
</ul>
<div style="background:#ecfeff;border:1px solid #67e8f9;padding:10px;border-radius:12px">
<b style="color:#0ea5e9">✅ À retenir</b><br/>
Majuscule au début de la phrase et aux noms propres.
</div>
""".strip(),
        "exercises": [
            qcm("Quel signe peut terminer une phrase ?", [";", ".", ":", "("], "."),
            qcm("Quel mot est un nom propre ?", ["chien", "Ali", "maison", "ville"], "Ali"),
            short("Mets une majuscule si besoin : ___wa va à l’école.", "Awa va à l’école."),
            short("Mets une majuscule si besoin : nous habitons à ___obo-dioulasso.", "Nous habitons à Bobo-dioulasso."),
            qcm(
                "Un nom propre désigne...",
                ["un objet", "quelqu’un/quelque chose de précis", "une action", "un adjectif"],
                "quelqu’un/quelque chose de précis",
            ),
            short("Écris un nom propre de ville du Burkina.", "Ouagadougou"),
            qcm("Choisis la phrase bien écrite", ["ali court.", "Ali court.", "ali Court.", "ALI court."], "Ali court."),
            short("Corrige : mamadou a un chien qui s’appelle rex.", "Mamadou a un chien qui s’appelle Rex."),
            qcm("Dans 'Awa joue', la majuscule est sur...", ["Awa", "joue", "aucun", "les deux"], "Awa"),
            short("Réécris avec majuscules : 'je vais à ouagadougou'.", "Je vais à Ouagadougou."),
        ],
    },
    {
        "title": "Le masculin et le féminin du nom",
        "theme_slug": "MASCULIN_FEMININ",
        "content_html": """
<h2 style="color:#16a34a">Le masculin et le féminin du nom</h2>
<p>Un nom peut être <span style="color:#0ea5e9;font-weight:700">masculin</span> ou <span style="color:#0ea5e9;font-weight:700">féminin</span>.</p>
<h3 style="color:#f97316">1) Comment reconnaître ?</h3>
<ul>
  <li>Masculin : <b>un</b> garçon, <b>le</b> cahier</li>
  <li>Féminin : <b>une</b> fille, <b>la</b> table</li>
</ul>
<h3 style="color:#f97316">2) Exemples</h3>
<ul>
  <li>un père / une mère</li>
  <li>un frère / une sœur</li>
  <li>un ami / une amie</li>
</ul>
<div style="background:#ecfeff;border:1px solid #67e8f9;padding:10px;border-radius:12px">
<b style="color:#0ea5e9">✅ À retenir</b><br/>
On regarde l’article : <b>un/le</b> (masculin) et <b>une/la</b> (féminin).
</div>
""".strip(),
        "exercises": [
            qcm("Quel article est masculin ?", ["la", "une", "le", "des"], "le"),
            qcm("Quel nom est féminin ?", ["cahier", "table", "stylo", "livre"], "table"),
            short("Écris l’article correct : ___ école.", "une école"),
            short("Écris l’article correct : ___ ballon.", "un ballon"),
            qcm("Masculin: ...", ["un maison", "le table", "un garçon", "une papa"], "un garçon"),
            short("Donne le féminin de 'un ami'.", "une amie"),
            short("Donne le masculin de 'une sœur'.", "un frère"),
            qcm(
                "Quel couple est correct ?",
                ["un mère/une père", "un frère/une sœur", "une père/un mère", "le fille/la garçon"],
                "un frère/une sœur",
            ),
            short("Écris : 'le' ou 'la' : ___ chaise.", "la chaise"),
            short("Écris : 'le' ou 'la' : ___ livre.", "le livre"),
        ],
    },
    {
        "title": "Le féminin des noms : règle générale",
        "theme_slug": "FEMININ_REGLE",
        "content_html": """
<h2 style="color:#16a34a">Le féminin des noms : règle générale</h2>
<p>Souvent, pour former le féminin, on ajoute un <span style="color:#0ea5e9;font-weight:700">-e</span> au masculin.</p>
<h3 style="color:#f97316">1) On ajoute -e</h3>
<ul>
  <li>un ami → une ami<b>e</b></li>
  <li>un voisin → une voisin<b>e</b></li>
</ul>
<h3 style="color:#f97316">2) Parfois le mot change</h3>
<ul>
  <li>un acteur → une actrice</li>
  <li>un serveur → une serveuse</li>
</ul>
<div style="background:#ecfeff;border:1px solid #67e8f9;padding:10px;border-radius:12px">
<b style="color:#0ea5e9">✅ À retenir</b><br/>
Règle simple : on ajoute souvent <b>-e</b>, mais certains mots changent.
</div>
""".strip(),
        "exercises": [
            qcm("Féminin de 'un ami' ?", ["une amie", "une ami", "un amie", "la ami"], "une amie"),
            short("Donne le féminin : un voisin.", "une voisine"),
            short("Donne le féminin : un élève.", "une élève"),
            qcm("Féminin de 'acteur' ?", ["acteure", "actrice", "actrisse", "acteuse"], "actrice"),
            short("Donne le féminin : un serveur.", "une serveuse"),
            qcm(
                "Quel féminin est correct ?",
                ["une boulangère", "une boulangere", "un boulangère", "la boulangère"],
                "une boulangère",
            ),
            short("Donne le féminin : un marchand.", "une marchande"),
            short("Donne le féminin : un cousin.", "une cousine"),
            qcm("On ajoute souvent...", ["-a", "-i", "-e", "-u"], "-e"),
            short("Écris au féminin : 'un voisin gentil'.", "une voisine gentille"),
        ],
    },
    {
        "title": "Accord du verbe avec son sujet (sujet commun)",
        "theme_slug": "ACCORD_SUJET_COMMUN",
        "content_html": """
<h2 style="color:#16a34a">Accord du verbe avec son sujet</h2>
<p>Le verbe change selon le <span style="color:#0ea5e9;font-weight:700">sujet</span>.</p>
<h3 style="color:#f97316">1) Sujet singulier</h3>
<p>Si le sujet est <b>un seul</b>, le verbe est au singulier.</p>
<ul>
  <li>Le garçon <b>mange</b>.</li>
  <li>Ma sœur <b>joue</b>.</li>
</ul>
<h3 style="color:#f97316">2) Sujet pluriel</h3>
<p>Si le sujet est <b>plusieurs</b>, le verbe est au pluriel.</p>
<ul>
  <li>Les garçons <b>mangent</b>.</li>
  <li>Mes sœurs <b>jouent</b>.</li>
</ul>
<div style="background:#ecfeff;border:1px solid #67e8f9;padding:10px;border-radius:12px">
<b style="color:#0ea5e9">✅ À retenir</b><br/>
<b>Un</b> sujet → verbe <b>singulier</b>. <b>Plusieurs</b> sujets → verbe <b>pluriel</b>.
</div>
""".strip(),
        "exercises": [
            qcm(
                "Choisis la bonne phrase",
                ["Les enfants joue.", "Les enfants jouent.", "Les enfant jouent.", "Les enfants joues."],
                "Les enfants jouent.",
            ),
            short("Complète : Le chien ___ (court/courent).", "court"),
            short("Complète : Les chiens ___ (court/courent).", "courent"),
            qcm("Sujet pluriel ?", ["La fille", "Mon ami", "Les élèves", "Un bébé"], "Les élèves"),
            short("Accorde : Ma mère (chanter) ___.", "chante"),
            short("Accorde : Mes parents (chanter) ___.", "chantent"),
            qcm("Le verbe avec 'Les garçons' :", ["mange", "mangent", "manges", "mangeons"], "mangent"),
            short("Écris la phrase correcte : 'Les oiseaux (voler)'.", "Les oiseaux volent."),
            short("Écris la phrase correcte : 'Le maître (parler)'.", "Le maître parle."),
            qcm("Avec 'L’enfant', on écrit:", ["jouent", "joue", "joues", "jouons"], "joue"),
        ],
    },
    {
        "title": "Accord du verbe (cas des sujets partiels)",
        "theme_slug": "SUJETS_PARTIELS",
        "content_html": """
<h2 style="color:#16a34a">Accord du verbe : cas des sujets partiels</h2>
<p>Parfois le sujet est un groupe de mots : <span style="color:#0ea5e9;font-weight:700">une partie</span> d’un ensemble.</p>
<h3 style="color:#f97316">1) Exemples</h3>
<ul>
  <li><b>Une partie</b> des élèves <b>travaille</b>.</li>
  <li><b>La plupart</b> des enfants <b>jouent</b>.</li>
</ul>
<p>Souvent, on regarde le mot principal :</p>
<ul>
  <li><b>une partie</b> (singulier) → verbe souvent singulier</li>
  <li><b>la plupart</b> (idée de plusieurs) → verbe souvent pluriel</li>
</ul>
<div style="background:#ecfeff;border:1px solid #67e8f9;padding:10px;border-radius:12px">
<b style="color:#0ea5e9">✅ À retenir</b><br/>
On accorde selon le sens : <b>une partie</b> (souvent singulier) ; <b>la plupart</b> (souvent pluriel).
</div>
""".strip(),
        "exercises": [
            qcm("Une partie des élèves ___.", ["travaille", "travaillent"], "travaille"),
            qcm("La plupart des élèves ___.", ["travaille", "travaillent"], "travaillent"),
            short("Complète : Une partie des mangues ___ mûre. (est/sont)", "est"),
            short("Complète : La plupart des mangues ___ mûres. (est/sont)", "sont"),
            qcm(
                "Choisis la bonne phrase",
                ["La plupart des enfants joue.", "La plupart des enfants jouent."],
                "La plupart des enfants jouent.",
            ),
            short("Complète : Une partie de la classe ___ calme. (reste/restent)", "reste"),
            short("Complète : La plupart des élèves ___ contents. (est/sont)", "sont"),
            qcm("Avec 'une partie', on met souvent le verbe...", ["au pluriel", "au singulier"], "au singulier"),
            qcm("Avec 'la plupart', on met souvent le verbe...", ["au pluriel", "au singulier"], "au pluriel"),
            short("Accorde : La plupart des oiseaux (voler) ___.", "volent"),
        ],
    },
    {
        "title": "Les adjectifs démonstratifs",
        "theme_slug": "DEMONSTRATIFS",
        "content_html": """
<h2 style="color:#16a34a">Les adjectifs démonstratifs</h2>
<p>Ils servent à <span style="color:#0ea5e9;font-weight:700">montrer</span> : ce, cet, cette, ces.</p>
<h3 style="color:#f97316">1) Le choix</h3>
<ul>
  <li><b>ce</b> + nom masculin : ce garçon</li>
  <li><b>cet</b> + nom masculin devant voyelle/h muet : cet ami</li>
  <li><b>cette</b> + nom féminin : cette fille</li>
  <li><b>ces</b> + pluriel : ces enfants</li>
</ul>
<div style="background:#ecfeff;border:1px solid #67e8f9;padding:10px;border-radius:12px">
<b style="color:#0ea5e9">✅ À retenir</b><br/>
ce (masc), cet (masc + voyelle), cette (fém), ces (pluriel).
</div>
""".strip(),
        "exercises": [
            qcm("___ école", ["ce", "cet", "cette", "ces"], "cette"),
            qcm("___ ami", ["ce", "cet", "cette", "ces"], "cet"),
            qcm("___ garçon", ["ce", "cet", "cette", "ces"], "ce"),
            qcm("___ enfants", ["ce", "cet", "cette", "ces"], "ces"),
            short("Complète : ___ histoire est belle. (ce/cet/cette/ces)", "cette"),
            short("Complète : ___ arbre est grand. (ce/cet/cette/ces)", "cet"),
            short("Complète : ___ cahier est neuf. (ce/cet/cette/ces)", "ce"),
            short("Complète : ___ fleurs sont rouges. (ce/cet/cette/ces)", "ces"),
            qcm("On utilise 'cet' quand...", ["nom féminin", "pluriel", "masculin devant voyelle"], "masculin devant voyelle"),
            short("Écris une phrase avec 'ces'.", "Ces enfants jouent."),
        ],
    },
    {
        "title": "Le complément du verbe",
        "theme_slug": "COMPLEMENT_VERBE",
        "content_html": """
<h2 style="color:#16a34a">Le complément du verbe</h2>
<p>Dans une phrase, le verbe peut avoir un <span style="color:#0ea5e9;font-weight:700">complément</span>.</p>
<h3 style="color:#f97316">1) À quoi sert-il ?</h3>
<p>Il complète le sens du verbe : il répond souvent à <b>qui ?</b> ou <b>quoi ?</b>.</p>
<ul>
  <li>Awa mange <b>du riz</b>. (quoi ?)</li>
  <li>Ali appelle <b>sa sœur</b>. (qui ?)</li>
</ul>
<div style="background:#ecfeff;border:1px solid #67e8f9;padding:10px;border-radius:12px">
<b style="color:#0ea5e9">✅ À retenir</b><br/>
Complément du verbe = répond souvent à <b>qui ?</b> ou <b>quoi ?</b>.
</div>
""".strip(),
        "exercises": [
            qcm("Dans 'Awa mange du riz', le complément est...", ["Awa", "mange", "du riz", "riz"], "du riz"),
            short("Trouve le complément : 'Ali lit un livre'.", "un livre"),
            short("Trouve le complément : 'Maman appelle la fille'.", "la fille"),
            qcm("Le complément répond à...", ["où ?", "qui/quoi ?", "quand ?", "comment ?"], "qui/quoi ?"),
            short("Complète : Le chat boit ___.", "de l’eau"),
            short("Complète : Le maître corrige ___.", "les cahiers"),
            qcm(
                "Phrase avec complément",
                ["Il dort.", "Ils courent.", "Elle mange une mangue.", "Je viens."],
                "Elle mange une mangue.",
            ),
            short("Dans 'Nous regardons la télé', le complément est...", "la télé"),
            short("Écris une phrase : verbe + complément.", "Je mange du pain."),
            qcm("Dans 'Le bébé aime sa maman', le complément est...", ["Le bébé", "aime", "sa maman", "maman"], "sa maman"),
        ],
    },
]


class Command(BaseCommand):
    help = "Supprime puis recrée CE2 > Grammaire avec 7 leçons et 10 exercices par leçon."

    @transaction.atomic
    def handle(self, *args, **options):
        ce2_levels = list(Level.objects.filter(name__iexact="CE2").order_by("id"))
        if ce2_levels:
            level = ce2_levels[0]
            if level.name != "CE2":
                level.name = "CE2"
            if level.order != 4:
                level.order = 4
            if level.category != "PRIMARY":
                level.category = "PRIMARY"
            level.save(update_fields=["name", "order", "category"])
        else:
            level = Level.objects.create(name="CE2", order=4, category="PRIMARY")
            ce2_levels = [level]

        grammar_subjects = Subject.objects.filter(level__in=ce2_levels, name__iexact="Grammaire")

        lessons_to_delete = Lesson.objects.filter(subject__in=grammar_subjects)
        deleted_exercises, _ = Exercise.objects.filter(lesson__in=lessons_to_delete).delete()
        deleted_lessons, _ = lessons_to_delete.delete()
        deleted_subjects, _ = grammar_subjects.delete()

        subject = Subject.objects.create(level=level, name="Grammaire")

        created_lessons = 0
        created_exercises = 0

        for lesson_data in LESSONS_DATA:
            lesson = Lesson.objects.create(
                title=lesson_data["title"],
                content=lesson_data["content_html"],
                subject=subject,
            )
            created_lessons += 1

            curriculum_tag = f"BF_CE2_GRAMMAIRE_{lesson_data['theme_slug']}"
            rows = []
            for index, row in enumerate(lesson_data["exercises"], start=1):
                difficulty = 1 if index <= 4 else 2 if index <= 8 else 3
                rows.append(
                    Exercise(
                        lesson=lesson,
                        type=row["type"],
                        question=row["question"],
                        choices_json=row["choices_json"],
                        correct_answer=row["correct_answer"],
                        difficulty=difficulty,
                        curriculum_tag=curriculum_tag,
                    )
                )
            Exercise.objects.bulk_create(rows, batch_size=100)
            created_exercises += len(rows)

        lessons_count = Lesson.objects.filter(subject=subject).count()
        exercises_count = Exercise.objects.filter(lesson__subject=subject).count()
        per_lesson = (
            Lesson.objects.filter(subject=subject)
            .annotate(ex_count=Count("exercises"))
            .values_list("title", "ex_count")
            .order_by("id")
        )

        self.stdout.write(self.style.SUCCESS("CE2 > Grammaire régénéré avec succès."))
        self.stdout.write(f"Subjects supprimés: {deleted_subjects}")
        self.stdout.write(f"Leçons supprimées: {deleted_lessons}")
        self.stdout.write(f"Exercices supprimés: {deleted_exercises}")
        self.stdout.write(f"Leçons créées: {created_lessons}")
        self.stdout.write(f"Exercices créés: {created_exercises}")
        self.stdout.write(f"Total leçons CE2/Grammaire: {lessons_count}")
        self.stdout.write(f"Total exercices CE2/Grammaire: {exercises_count}")
        for title, ex_count in per_lesson:
            self.stdout.write(f"- {title}: {ex_count} exercices")
