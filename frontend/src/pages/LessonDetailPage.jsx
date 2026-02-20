import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';
import Button from '../components/ui/Button';
import Spinner from '../components/ui/Spinner';
import Alert from '../components/ui/Alert';
import EmptyState from '../components/ui/EmptyState';
import LessonSection from '../components/LessonSection';
import LessonBlock from '../components/LessonBlock';
import ReadingProgressBar from '../components/ReadingProgressBar';
import BackButton from '../components/ui/BackButton';

function historyKey(lessonId) {
  return `lesson_ai_history_${lessonId}`;
}

function splitLongParagraph(text) {
  const compact = String(text || '').trim();
  if (!compact) return [];
  if (compact.length <= 280) return [compact];
  const sentences = compact.split(/(?<=[.!?])\s+/).filter(Boolean);
  if (sentences.length <= 1) return [compact];

  const chunks = [];
  let current = '';
  sentences.forEach((sentence) => {
    if ((`${current} ${sentence}`.trim().length > 220) && current) {
      chunks.push(current.trim());
      current = sentence;
    } else {
      current = `${current} ${sentence}`.trim();
    }
  });
  if (current) chunks.push(current.trim());
  return chunks;
}

function getPlainTextFromHtml(html) {
  if (!html) return '';
  const doc = new DOMParser().parseFromString(html, 'text/html');
  return (doc.body.textContent || '').replace(/\s+/g, ' ').trim();
}

const READER_PREF_KEY = 'lesson_reader_pref_v1';
const COPY_FONT_PREF_KEY = 'font_pref_copie_ecriture';
const COPY_PAPER_PREF_KEY = 'copy_paper_pref_copie_ecriture';

function normalizeLabel(value) {
  return String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();
}

function toSlug(value, index = 0) {
  const base = normalizeLabel(value).replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
  return `${base || 'section'}-${index + 1}`;
}

function sanitizeLessonHtml(html) {
  const doc = new DOMParser().parseFromString(html || '', 'text/html');
  doc.querySelectorAll('script,style,iframe,object,embed').forEach((node) => node.remove());
  doc.querySelectorAll('*').forEach((node) => {
    [...node.attributes].forEach((attr) => {
      const key = String(attr.name || '').toLowerCase();
      const value = String(attr.value || '');
      if (key.startsWith('on')) {
        node.removeAttribute(attr.name);
      } else if ((key === 'href' || key === 'src') && /^javascript:/i.test(value)) {
        node.removeAttribute(attr.name);
      }
    });
  });
  return doc;
}

function getCalloutType(text) {
  const value = normalizeLabel(text);
  if (/^a retenir\s*[:-]/.test(value)) return 'retain';
  if (/^exemple\s*[:-]/.test(value)) return 'example';
  if (/^attention\s*[:-]/.test(value)) return 'warning';
  return '';
}

function transformLessonDoc(doc) {
  const toc = [];

  doc.querySelectorAll('h2, h3').forEach((heading, index) => {
    const text = String(heading.textContent || '').trim();
    if (!text) return;
    const id = heading.id || toSlug(text, index);
    heading.id = id;
    toc.push({
      id,
      text,
      level: heading.tagName === 'H3' ? 3 : 2,
    });
  });

  doc.querySelectorAll('p').forEach((node) => {
    const raw = String(node.textContent || '').trim();
    const type = getCalloutType(raw);
    if (!type) return;

    const content = raw.replace(/^[^:]+:\s*/i, '').trim() || raw;
    const callout = doc.createElement('div');
    callout.className = `lesson-callout lesson-callout-${type}`;

    const title = doc.createElement('p');
    title.className = 'lesson-callout-title';
    title.textContent = type === 'retain' ? 'A retenir' : type === 'example' ? 'Exemple' : 'Attention';

    const body = doc.createElement('p');
    body.textContent = content;

    callout.appendChild(title);
    callout.appendChild(body);
    node.replaceWith(callout);
  });

  return {
    html: doc.body.innerHTML || '',
    toc,
  };
}

function extractMarkerBlock(text) {
  const rules = [
    { type: 'summary', regex: /^resume\s*[:-]\s*/i },
    { type: 'tip', regex: /^(astuce|conseil)\s*[:-]\s*/i },
    { type: 'warning', regex: /^(attention)\s*[:-]\s*/i },
    { type: 'example', regex: /^(exemple)\s*[:-]\s*/i },
  ];
  const value = String(text || '').trim();
  for (const rule of rules) {
    if (rule.regex.test(value)) {
      return {
        type: rule.type,
        text: value.replace(rule.regex, '').trim(),
      };
    }
  }
  return null;
}

function extractKeyPoint(text) {
  const value = String(text || '').trim();
  const regex = /^(important|point cle|grand point|a retenir)\s*[:-]\s*/i;
  if (!regex.test(value)) return null;
  return value.replace(regex, '').trim();
}

function parseLessonContent(html) {
  const doc = new DOMParser().parseFromString(html || '', 'text/html');
  const bodyNodes = Array.from(doc.body.children || []);
  const sections = [];
  const blocks = { summary: [], tip: [], warning: [], example: [] };
  const paragraphs = [];

  bodyNodes.forEach((node) => {
    const tag = String(node.tagName || '').toLowerCase();
    if (!tag) return;

    if (tag === 'h1' || tag === 'h2' || tag === 'h3') {
      const title = node.textContent?.trim();
      if (title) sections.push({ type: 'heading', text: title });
      return;
    }

    if (tag === 'ul' || tag === 'ol') {
      const items = Array.from(node.querySelectorAll('li'))
        .map((li) => li.textContent?.trim())
        .filter(Boolean);
      if (items.length) sections.push({ type: 'list', ordered: tag === 'ol', items });
      return;
    }

    const text = node.textContent?.trim() || '';
    if (!text) return;

    const marker = extractMarkerBlock(text);
    if (marker?.text) {
      blocks[marker.type].push(marker.text);
      return;
    }

    const split = splitLongParagraph(text);
    split.forEach((chunk) => {
      sections.push({ type: 'paragraph', text: chunk });
      paragraphs.push(chunk);
    });
  });

  if (!sections.length && html) {
    const fallback = getPlainTextFromHtml(html);
    splitLongParagraph(fallback).forEach((chunk) => {
      sections.push({ type: 'paragraph', text: chunk });
      paragraphs.push(chunk);
    });
  }

  return { sections, blocks, paragraphs };
}

function getMessageText(msg) {
  if (typeof msg === 'string') return msg;
  if (!msg || typeof msg !== 'object') return '';
  const candidate = msg.text || msg.content || msg.message || '';
  if (typeof candidate === 'string') return candidate;
  if (candidate && typeof candidate === 'object') {
    return candidate.content || candidate.text || candidate.message || JSON.stringify(candidate);
  }
  return String(candidate || '');
}

export default function LessonDetailPage() {
  const { lessonId } = useParams();
  const navigate = useNavigate();
  const chatEndRef = useRef(null);

  const [lesson, setLesson] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isVisible, setIsVisible] = useState(false);

  const [aiQuestion, setAiQuestion] = useState('');
  const [aiLoading, setAiLoading] = useState(false);
  const [cooldownUntil, setCooldownUntil] = useState(0);
  const [cooldownNow, setCooldownNow] = useState(Date.now());
  const [aiSuccessText, setAiSuccessText] = useState('');
  const [adaptiveLoading, setAdaptiveLoading] = useState(false);
  const [aiError, setAiError] = useState('');
  const [messages, setMessages] = useState([]);
  const [textSize, setTextSize] = useState('normal');
  const [lineSpacing, setLineSpacing] = useState('normal');
  const [copyFont, setCopyFont] = useState('classique');
  const [copyPaper, setCopyPaper] = useState(false);

  useEffect(() => {
    try {
      const readerRaw = localStorage.getItem(READER_PREF_KEY);
      if (readerRaw) {
        const parsed = JSON.parse(readerRaw);
        if (parsed?.textSize) setTextSize(parsed.textSize);
        if (parsed?.lineSpacing) setLineSpacing(parsed.lineSpacing);
      }
      const fontRaw = localStorage.getItem(COPY_FONT_PREF_KEY);
      if (fontRaw) setCopyFont(fontRaw);
      const paperRaw = localStorage.getItem(COPY_PAPER_PREF_KEY);
      if (paperRaw) setCopyPaper(paperRaw === 'true');
    } catch (e) {
      // ignore localStorage errors
    }
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(
        READER_PREF_KEY,
        JSON.stringify({
          textSize,
          lineSpacing,
        })
      );
    } catch (e) {
      // ignore localStorage errors
    }
  }, [textSize, lineSpacing]);

  useEffect(() => {
    try {
      localStorage.setItem(COPY_FONT_PREF_KEY, copyFont);
      localStorage.setItem(COPY_PAPER_PREF_KEY, String(copyPaper));
    } catch (e) {
      // ignore localStorage errors
    }
  }, [copyFont, copyPaper]);

  useEffect(() => {
    let mounted = true;
    setLoading(true);
    setError('');
    setIsVisible(false);

    api
      .get(`/lessons/${lessonId}/`)
      .then((res) => {
        if (!mounted) return;
        setLesson(res.data);
      })
      .catch((err) => {
        if (!mounted) return;
        const status = err.response?.status;
        if (status === 401) return navigate('/login', { replace: true });
        setError(err.response?.data?.detail || 'Erreur lors du chargement de la lecon.');
      })
      .finally(() => {
        if (mounted) {
          setLoading(false);
          setTimeout(() => setIsVisible(true), 20);
        }
      });

    try {
      const raw = localStorage.getItem(historyKey(lessonId));
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) setMessages(parsed.slice(-20));
      }
    } catch (e) {
      // ignore localStorage parse errors
    }

    return () => {
      mounted = false;
    };
  }, [lessonId, navigate]);

  useEffect(() => {
    try {
      localStorage.setItem(historyKey(lessonId), JSON.stringify(messages.slice(-20)));
    } catch (e) {
      // ignore localStorage errors
    }
    if (chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: 'smooth', block: 'end' });
    }
  }, [messages, lessonId]);

  useEffect(() => {
    if (cooldownUntil <= Date.now()) return undefined;
    const timer = setInterval(() => setCooldownNow(Date.now()), 500);
    return () => clearInterval(timer);
  }, [cooldownUntil]);

  const latestAssistant = useMemo(() => {
    const found = [...messages].reverse().find((item) => item.role === 'assistant');
    return found?.text || '';
  }, [messages]);

  const { sections, blocks, paragraphs } = useMemo(() => parseLessonContent(lesson?.content || ''), [lesson?.content]);
  const hasRichVisuals = useMemo(
    () => /<(svg|img|figure|table)\b/i.test(lesson?.content || ''),
    [lesson?.content]
  );
  const enhancedHtml = useMemo(() => {
    const doc = sanitizeLessonHtml(lesson?.content || '');
    return transformLessonDoc(doc);
  }, [lesson?.content]);
  const richHtml = enhancedHtml.html;
  const tocItems = enhancedHtml.toc;

  const readingMinutes = useMemo(() => {
    const plain = getPlainTextFromHtml(lesson?.content || '');
    const words = plain ? plain.split(/\s+/).filter(Boolean).length : 0;
    return Math.max(1, Math.ceil(words / 180));
  }, [lesson?.content]);

  const lessonDescription = useMemo(() => {
    const raw = String(lesson?.description || "").trim();
    if (raw) return raw;
    return `Cette lecon de ${lesson?.subject_display_name || lesson?.subject_name || "matiere"} est adaptee au niveau ${lesson?.level_name || "en cours"}.`;
  }, [lesson?.description, lesson?.subject_display_name, lesson?.subject_name, lesson?.level_name]);

  const subjectDisplay = useMemo(() => {
    return (
      lesson?.subject_display_name
      || lesson?.subject_name
      || lesson?.subject?.name
      || `#${lesson?.subject || '-'}`
    );
  }, [lesson?.subject_display_name, lesson?.subject_name, lesson?.subject]);

  const isCopyOrWriting = useMemo(() => {
    const value = normalizeLabel(subjectDisplay);
    return value === 'copie' || value === 'ecriture';
  }, [subjectDisplay]);

  const readerClassName = useMemo(() => {
    const sizeClass =
      textSize === 'small' ? 'lesson-size-sm' : textSize === 'large' ? 'lesson-size-lg' : 'lesson-size-md';
    const spacingClass = lineSpacing === 'comfort' ? 'lesson-spacing-comfort' : 'lesson-spacing-normal';
    return `${sizeClass} ${spacingClass}`;
  }, [textSize, lineSpacing]);

  const contentFontFamily = useMemo(() => {
    if (!isCopyOrWriting) return undefined;
    if (copyFont === 'scolaire') return "'Comic Sans MS', 'Comic Sans', 'Trebuchet MS', cursive";
    if (copyFont === 'manuscrite') return "'Segoe Script', 'Brush Script MT', cursive";
    return 'Inter, ui-sans-serif, system-ui, sans-serif';
  }, [isCopyOrWriting, copyFont]);

  const visualAssets = useMemo(() => {
    if (Array.isArray(lesson?.visual_assets_json) && lesson.visual_assets_json.length) {
      return lesson.visual_assets_json.slice(0, 6);
    }
    return [
      {
        kind: 'illustration',
        title: 'Illustration de la lecon',
        caption: "Observe ce visuel avant de demarrer les exercices.",
        inline_svg: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 180'><rect width='320' height='180' fill='#ecfeff'/><rect x='30' y='34' width='260' height='112' rx='12' fill='#bfdbfe'/><text x='42' y='96' font-size='16' fill='#0f172a'>${lesson?.subject_display_name || lesson?.subject_name || 'Matiere'} - ${lesson?.level_name || 'Niveau'}</text></svg>`,
      },
    ];
  }, [lesson?.visual_assets_json, lesson?.subject_display_name, lesson?.subject_name, lesson?.level_name]);

  const summaryText = useMemo(() => {
    if (blocks.summary.length) return blocks.summary[0];
    if (!paragraphs.length) return 'Retenez les idees essentielles de cette lecon avant de passer aux exercices.';
    return paragraphs.slice(0, 2).join(' ');
  }, [blocks.summary, paragraphs]);

  const exampleText = useMemo(() => {
    if (blocks.example.length) return blocks.example[0];
    if (paragraphs[1]) return `Exemple concret: ${paragraphs[1]}`;
    return "Exemple concret: appliquez cette notion sur un petit exercice pour verifier que vous maitrisez bien l'etape.";
  }, [blocks.example, paragraphs]);

  const tipText = useMemo(() => {
    if (blocks.tip.length) return blocks.tip[0];
    return 'Astuce: relisez les definitions importantes, puis expliquez-les avec vos propres mots.';
  }, [blocks.tip]);

  const pointsCles = useMemo(() => {
    if (tocItems.length) return tocItems.slice(0, 8).map((item) => item.text);
    const fallback = [];
    if (summaryText) fallback.push(summaryText);
    if (tipText) fallback.push(tipText);
    if (paragraphs[0]) fallback.push(paragraphs[0]);
    return fallback.filter(Boolean).slice(0, 5);
  }, [tocItems, summaryText, tipText, paragraphs]);
  const tocAnchorByText = useMemo(() => {
    const map = {};
    tocItems.forEach((item) => {
      if (!map[item.text]) map[item.text] = item.id;
    });
    return map;
  }, [tocItems]);

  const cooldownRemaining = Math.max(0, Math.ceil((cooldownUntil - cooldownNow) / 1000));

  const pushMessage = (role, text) => {
    const clean = String(text || '').trim();
    if (!clean) return;
    setMessages((prev) => [...prev, { id: `${Date.now()}-${Math.random()}`, role, text: clean }].slice(-20));
  };

  const handleExplainWithAI = async () => {
    if (aiLoading) return;
    const now = Date.now();
    if (now < cooldownUntil) {
      setAiError(`Reessaie dans ${cooldownRemaining} seconde${cooldownRemaining > 1 ? 's' : ''}.`);
      return;
    }
    if (!lesson?.id) return;

    setAiLoading(true);
    setAiError('');
    setAiSuccessText('');

    const question = aiQuestion.trim() || 'Explique-moi cette lecon simplement.';
    pushMessage('user', question);

    try {
      const res = await api.post('/ai/explain/', {
        lesson_id: Number(lesson.id),
        question,
      });
      const text = res.data?.text || 'Aucune explication disponible.';
      pushMessage('assistant', text);
      setAiSuccessText(text);
    } catch (err) {
      const status = err.response?.status;
      if (status === 401) return navigate('/login', { replace: true });
      if (status === 429) {
        setCooldownUntil(Date.now() + 10_000);
        setCooldownNow(Date.now());
        setAiError(err.response?.data?.detail || 'Trop de requetes. Attends 10 secondes.');
        return;
      }
      const detail =
        err.response?.data?.detail || err.response?.data?.error || "Erreur lors de la generation de l'explication IA.";
      setAiError(detail);
    } finally {
      setAiLoading(false);
    }
  };

  const handleResetConversation = async () => {
    if (!lesson?.id) return;
    try {
      await api.delete(`/ai/conversation/${lesson.id}/`);
    } catch (err) {
      if (err.response?.status === 401) {
        navigate('/login', { replace: true });
        return;
      }
    }
    setMessages([]);
    try {
      localStorage.removeItem(historyKey(lesson.id));
    } catch (e) {
      // ignore localStorage errors
    }
  };

  const handleAdaptiveTraining = async () => {
    if (!lesson?.id || !lesson?.subject) return;
    setAdaptiveLoading(true);
    setAiError('');
    try {
      const res = await api.post('/ai/adaptive-exercises/', {
        subject_id: Number(lesson.subject),
        lesson_id: Number(lesson.id),
        count: 5,
      });
      navigate(`/exercises/${lesson.id}?mode=adaptive`, {
        state: {
          adaptiveExercises: res.data?.exercises || [],
          adaptiveMeta: {
            difficulty: res.data?.difficulty || 2,
            recommendation_reason: res.data?.recommendation_reason || '',
            subject_id: Number(lesson.subject),
            lesson_id: Number(lesson.id),
          },
        },
      });
    } catch (err) {
      if (err.response?.status === 401) {
        navigate('/login', { replace: true });
        return;
      }
      if (err.response?.status === 429) {
        setAiError(err.response?.data?.detail || 'Le service IA est temporairement surcharge. Merci de reessayer.');
        return;
      }
      setAiError(err.response?.data?.detail || 'Erreur IA, reessayez.');
    } finally {
      setAdaptiveLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="py-12 text-center">
        <Spinner />
      </div>
    );
  }

  if (error) return <Alert type="error">{error}</Alert>;
  if (!lesson) return <EmptyState title="Lecon introuvable" description="Cette lecon n'existe pas ou a ete supprimee." />;

  return (
    <div className="lesson-reader [font-family:Inter,ui-sans-serif,system-ui,sans-serif]">
      <ReadingProgressBar readingMinutes={readingMinutes} />
      <div className="sticky top-12 z-30 border-b border-slate-200 bg-white/90 px-4 py-2 backdrop-blur md:hidden dark:border-slate-800 dark:bg-slate-950/90">
        <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-2">
          <div className="truncate text-sm font-semibold text-slate-700 dark:text-slate-200">
            Niveau: {lesson.level_name || 'N/A'}
          </div>
          <Button
            size="sm"
            variant="ghost"
            onClick={() => navigate('/levels')}
            className="shrink-0"
          >
            Niveaux
          </Button>
        </div>
      </div>

      <div className="mx-auto w-full max-w-6xl px-4 pb-8 pt-6 sm:px-6">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-[minmax(0,1fr)_280px]">
          <aside className="hidden lg:order-last lg:block">
            <div className="space-y-4">
              <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
                <p className="text-xs font-semibold uppercase tracking-wide text-primary-700 dark:text-primary-300">
                  Niveau
                </p>
                <h2 className="mt-2 text-xl font-bold text-slate-900 dark:text-slate-100">
                  {lesson.level_name || 'Niveau en cours'}
                </h2>
                <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{subjectDisplay}</p>
                <div className="mt-4 space-y-2">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => navigate('/levels')}
                    className="w-full"
                  >
                    Voir les niveaux
                  </Button>
                  <BackButton size="sm" className="w-full" />
                </div>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-700 dark:text-slate-200">
                  {tocItems.length ? 'Table des matieres' : 'Points cles'}
                </p>
                <ul className="mt-3 space-y-2">
                  {(tocItems.length ? tocItems : pointsCles.map((text, index) => ({ id: `point-${index}`, text, level: 2 }))).map((item) => (
                    <li key={item.id}>
                      {tocItems.length ? (
                        <a
                          href={`#${item.id}`}
                          className={`block rounded-xl px-2 py-1 text-sm text-slate-700 transition hover:bg-slate-100 hover:text-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-300 dark:text-slate-200 dark:hover:bg-slate-800 ${item.level === 3 ? 'pl-6' : ''}`}
                        >
                          {item.text}
                        </a>
                      ) : (
                        <p className="rounded-xl bg-slate-50 px-3 py-2 text-sm text-slate-700 dark:bg-slate-800 dark:text-slate-200">{item.text}</p>
                      )}
                    </li>
                  ))}
                </ul>
              </div>

            </div>
          </aside>

          <article
          className={`space-y-6 transition-all duration-500 ${
            isVisible ? 'translate-y-0 opacity-100' : 'translate-y-2 opacity-0'
          }`}
          >
          <LessonSection
            className="border-slate-200"
            action={
              <BackButton label="Retour" className="w-full sm:w-auto" />
            }
          >
            <header className="space-y-4">
              <nav className="text-sm text-slate-500 dark:text-slate-400">
                Classe {'>'} Matiere {'>'} Lecon
              </nav>
              <h1 className="bg-gradient-to-r from-emerald-700 via-sky-700 to-cyan-700 bg-clip-text text-3xl font-bold leading-tight text-transparent sm:text-4xl dark:from-emerald-300 dark:via-sky-300 dark:to-cyan-300">
                {lesson.title}
              </h1>
              <div className="flex flex-wrap gap-2">
                <span className="rounded-full border border-sky-200 bg-sky-50 px-3 py-1 text-sm font-semibold text-sky-800 dark:border-sky-500/30 dark:bg-sky-500/10 dark:text-sky-200">
                  Matiere: {lesson.subject_display_name || lesson.subject_name || `#${lesson.subject || '-'}`}
                </span>
                <span className="rounded-full border border-violet-200 bg-violet-50 px-3 py-1 text-sm font-semibold text-violet-800 dark:border-violet-500/30 dark:bg-violet-500/10 dark:text-violet-200">
                  Niveau: {lesson.level_name || 'Niveau en cours'}
                </span>
                <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-sm font-semibold text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200">
                  {readingMinutes} min de lecture
                </span>
              </div>
            </header>
          </LessonSection>

          <LessonSection title="Contenu de la lecon" subtitle="Lisez a votre rythme et retenez les points essentiels.">
            <div className="mb-5 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-[16px] leading-relaxed text-emerald-900 dark:border-emerald-500/30 dark:bg-emerald-500/10 dark:text-emerald-100">
              <span className="mr-2 inline-flex rounded-full bg-emerald-200 px-2 py-0.5 text-xs font-bold uppercase tracking-wide text-emerald-900 dark:bg-emerald-400/20 dark:text-emerald-100">
                Description simple
              </span>
              {lessonDescription}
            </div>
            <div className="mb-5 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900/70">
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <p className="mb-2 text-sm font-semibold text-slate-700 dark:text-slate-200">Taille du texte</p>
                  <div className="flex flex-wrap gap-2">
                    <Button size="sm" variant={textSize === 'small' ? 'primary' : 'outline'} onClick={() => setTextSize('small')}>Petit</Button>
                    <Button size="sm" variant={textSize === 'normal' ? 'primary' : 'outline'} onClick={() => setTextSize('normal')}>Normal</Button>
                    <Button size="sm" variant={textSize === 'large' ? 'primary' : 'outline'} onClick={() => setTextSize('large')}>Grand</Button>
                  </div>
                </div>
                <div>
                  <p className="mb-2 text-sm font-semibold text-slate-700 dark:text-slate-200">Espacement des lignes</p>
                  <div className="flex flex-wrap gap-2">
                    <Button size="sm" variant={lineSpacing === 'normal' ? 'primary' : 'outline'} onClick={() => setLineSpacing('normal')}>Normal</Button>
                    <Button size="sm" variant={lineSpacing === 'comfort' ? 'primary' : 'outline'} onClick={() => setLineSpacing('comfort')}>Confort</Button>
                  </div>
                </div>
              </div>

              {isCopyOrWriting && (
                <div className="mt-4 grid gap-4 sm:grid-cols-2">
                  <div>
                    <label htmlFor="copy-font-picker" className="mb-2 block text-sm font-semibold text-slate-700 dark:text-slate-200">
                      Police Copie / Ecriture
                    </label>
                    <select
                      id="copy-font-picker"
                      value={copyFont}
                      onChange={(e) => setCopyFont(e.target.value)}
                      className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-200 dark:border-slate-700 dark:bg-slate-950 dark:focus:ring-emerald-500/20"
                    >
                      <option value="scolaire">Scolaire</option>
                      <option value="manuscrite">Manuscrite</option>
                      <option value="classique">Classique</option>
                    </select>
                  </div>
                  <div className="flex items-end">
                    <Button
                      type="button"
                      variant={copyPaper ? 'primary' : 'outline'}
                      className="w-full"
                      onClick={() => setCopyPaper((prev) => !prev)}
                    >
                      {copyPaper ? 'Retirer lignes de cahier' : 'Activer lignes de cahier'}
                    </Button>
                  </div>
                </div>
              )}
            </div>
            {hasRichVisuals ? (
              <div
                className={`lesson-prose max-w-none ${readerClassName} ${isCopyOrWriting && copyPaper ? 'copy-paper' : ''}`}
                style={contentFontFamily ? { fontFamily: contentFontFamily } : undefined}
                dangerouslySetInnerHTML={{ __html: richHtml }}
              />
            ) : (
              <div
                className={`lesson-prose mx-auto w-full max-w-[75ch] ${readerClassName} ${isCopyOrWriting && copyPaper ? 'copy-paper' : ''}`}
                style={contentFontFamily ? { fontFamily: contentFontFamily } : undefined}
              >
                {sections.map((item, index) => {
                  if (item.type === 'heading') {
                    return (
                      <h2
                        key={`h-${index}`}
                        id={tocAnchorByText[item.text] || toSlug(item.text, index)}
                        className="pt-3 text-2xl font-semibold leading-tight text-emerald-700 sm:text-[1.7rem] dark:text-emerald-300"
                      >
                        {item.text}
                      </h2>
                    );
                  }
                  if (item.type === 'list') {
                    const listClass =
                      'space-y-2 rounded-xl border border-slate-200 bg-slate-50 px-5 py-4 text-[17px] leading-[1.65] dark:border-slate-700 dark:bg-slate-900/60';
                    if (item.ordered) {
                      return (
                        <ol key={`l-${index}`} className={`list-decimal pl-6 ${listClass}`}>
                          {item.items.map((li, i) => (
                            <li key={`li-${index}-${i}`} className="pl-1">{li}</li>
                          ))}
                        </ol>
                      );
                    }
                    return (
                      <ul key={`l-${index}`} className={`list-disc pl-6 ${listClass}`}>
                        {item.items.map((li, i) => (
                          <li key={`li-${index}-${i}`} className="pl-1">{li}</li>
                        ))}
                      </ul>
                    );
                  }
                  const keyPoint = extractKeyPoint(item.text);
                  if (keyPoint) {
                    return (
                      <div key={`kp-${index}`} className="lesson-callout lesson-callout-retain">
                        <p className="lesson-callout-title">Point important</p>
                        <p>{keyPoint}</p>
                      </div>
                    );
                  }
                  return <p key={`p-${index}`}>{item.text}</p>;
                })}

                {blocks.warning.map((warning, idx) => (
                  <LessonBlock key={`warning-${idx}`} type="warning">
                    <p>{warning}</p>
                  </LessonBlock>
                ))}
              </div>
            )}
          </LessonSection>

          {visualAssets.length > 0 && (
            <LessonSection title="Images et cartes" subtitle="Observe les visuels avant de faire les exercices.">
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {visualAssets.map((asset, index) => (
                  <div key={`${asset.kind || "asset"}-${index}`} className="overflow-hidden rounded-xl border border-slate-200 bg-white p-3 dark:border-slate-700 dark:bg-slate-900/50">
                    <p className="mb-2 text-sm font-semibold text-slate-800 dark:text-slate-100">
                      {asset.title || `Visuel ${index + 1}`}
                    </p>
                    {asset.inline_svg ? (
                      <div
                        className="rounded-lg border border-slate-200 bg-slate-50 p-2 dark:border-slate-700 dark:bg-slate-800/60"
                        dangerouslySetInnerHTML={{ __html: String(asset.inline_svg) }}
                      />
                    ) : (
                      <img
                        src={asset.url}
                        alt={asset.alt || asset.title || `Visuel ${index + 1}`}
                        className="h-44 w-full rounded-lg border border-slate-200 object-cover dark:border-slate-700"
                        loading="lazy"
                      />
                    )}
                    {asset.caption && (
                      <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{asset.caption}</p>
                    )}
                  </div>
                ))}
              </div>
            </LessonSection>
          )}

          <LessonSection title="Resume">
            <LessonBlock type="summary">
              <p>{summaryText}</p>
            </LessonBlock>
          </LessonSection>

          <LessonSection title="Exemple">
            <LessonBlock type="example">
              <p>{exampleText}</p>
            </LessonBlock>
          </LessonSection>

          <LessonSection title="Astuce">
            <LessonBlock type="tip">
              <p>{tipText}</p>
            </LessonBlock>
          </LessonSection>

          <LessonSection
            title="Demander explication IA"
            subtitle="Posez votre question et obtenez une explication simple."
            action={
              <div className="flex w-full flex-col gap-2 sm:w-auto sm:flex-row">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => navigate(`/ai/chat/${lesson.id}`)}
                  aria-label="Ouvrir le chat IA continu"
                  className="w-full sm:w-auto"
                >
                  Ouvrir Chat IA
                </Button>
                <Button
                  size="sm"
                  variant="danger"
                  onClick={handleResetConversation}
                  aria-label="Reinitialiser la conversation avec le tuteur IA"
                  className="w-full sm:w-auto"
                >
                  Reinitialiser
                </Button>
              </div>
            }
          >
            <div className="space-y-4">
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-200" htmlFor="ai-question">
                Votre question
              </label>
              <textarea
                id="ai-question"
                rows={4}
                value={aiQuestion}
                onChange={(e) => setAiQuestion(e.target.value)}
                placeholder="Ex: peux-tu me reexpliquer ce passage avec un exemple simple ?"
                aria-label="Question pour le tuteur IA"
                className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-[17px] leading-[1.6] text-slate-900 transition-all duration-200 focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-200 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100 dark:focus:ring-emerald-500/30"
              />

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <Button
                  variant="secondary"
                  onClick={handleExplainWithAI}
                  isLoading={aiLoading}
                  disabled={aiLoading || cooldownRemaining > 0}
                  aria-label="Demander une explication IA"
                  className="w-full"
                >
                  {cooldownRemaining > 0
                    ? `Reessaie dans ${cooldownRemaining}s`
                    : 'Demander explication IA'}
                </Button>
                <Button variant="outline" onClick={handleResetConversation} className="w-full">
                  Vider la discussion
                </Button>
              </div>

              {aiError && <Alert type="error">{aiError}</Alert>}

              <div className="max-h-[320px] space-y-3 overflow-auto rounded-xl border border-slate-200 bg-slate-50 p-3 dark:border-slate-700 dark:bg-slate-900/50">
                {!messages.length && <p className="text-sm text-slate-600 dark:text-slate-300">Aucune question pour le moment.</p>}
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`max-w-[95%] rounded-xl p-3 text-sm leading-relaxed ${
                      msg.role === 'user'
                        ? 'ml-auto border border-emerald-200 bg-emerald-50 text-emerald-950 dark:border-emerald-500/30 dark:bg-emerald-500/10 dark:text-emerald-100'
                        : 'mr-auto border border-sky-200 bg-sky-50 text-sky-950 dark:border-sky-500/30 dark:bg-sky-500/10 dark:text-sky-100'
                    }`}
                  >
                    <p className="mb-1 text-xs font-semibold uppercase tracking-wide opacity-80">
                      {msg.role === 'user' ? 'Vous' : 'Tuteur IA'}
                    </p>
                    <p className="whitespace-pre-line">{getMessageText(msg)}</p>
                  </div>
                ))}
                <div ref={chatEndRef} />
              </div>

              {!!latestAssistant && (
                <LessonBlock type="summary" title="Derniere reponse IA">
                  <p className="whitespace-pre-line">{latestAssistant}</p>
                </LessonBlock>
              )}
              {!!aiSuccessText && (
                <LessonBlock type="example" title="Explication IA">
                  <p className="whitespace-pre-line">{aiSuccessText}</p>
                </LessonBlock>
              )}
            </div>
          </LessonSection>
          <LessonSection
            title="S'entrainer"
            subtitle="Passez a la pratique pour valider votre comprehension."
          >
            <p className="rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-900 dark:border-emerald-500/30 dark:bg-emerald-500/10 dark:text-emerald-100">
              Quand la lecture est terminee, lancez les exercices pour verifier la comprehension.
            </p>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
              <Button
                variant="primary"
                onClick={() => navigate(`/exercises/${lesson.id}`)}
                aria-label="S'entrainer sur cette lecon"
                className="w-full"
              >
                S'entrainer
              </Button>
              <Button
                variant="secondary"
                onClick={handleAdaptiveTraining}
                isLoading={adaptiveLoading}
                aria-label="Lancer un entrainement adaptatif"
                className="w-full"
              >
                Entrainement adaptatif
              </Button>
              <Button
                variant="outline"
                onClick={() => navigate(`/ai/chat/${lesson.id}`)}
                aria-label="Ouvrir le chat IA"
                className="w-full"
              >
                Chat IA
              </Button>
            </div>
          </LessonSection>
          </article>
        </div>
      </div>
    </div>
  );
}
