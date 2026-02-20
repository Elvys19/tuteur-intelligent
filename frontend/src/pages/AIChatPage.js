import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import api from '../services/api';
import Button from '../components/ui/Button';
import Alert from '../components/ui/Alert';
import Spinner from '../components/ui/Spinner';
import BackButton from '../components/ui/BackButton';

function storageKey(scope) {
  return `ai_chat_v2_history_${scope}`;
}

function messageText(msg) {
  if (typeof msg === 'string') return msg;
  if (!msg || typeof msg !== 'object') return '';
  return String(msg.content || msg.text || msg.message || '').trim();
}

function normalizeReply(res) {
  if (typeof res === 'string') return { reply: res };
  const data = res?.data ?? res;
  if (typeof data === 'string') return { reply: data };
  if (data?.reply) return { reply: String(data.reply) };
  if (data?.text) return { reply: String(data.text) };
  if (data?.message) return { reply: String(data.message) };
  return { reply: JSON.stringify(data || {}) };
}

export default function AIChatPage() {
  const { lessonId } = useParams();
  const navigate = useNavigate();
  const endRef = useRef(null);
  const scope = lessonId ? `lesson_${lessonId}` : 'global';

  const [lesson, setLesson] = useState(null);
  const [loadingLesson, setLoadingLesson] = useState(!!lessonId);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [cooldownUntil, setCooldownUntil] = useState(0);
  const [retryMessage, setRetryMessage] = useState('');

  useEffect(() => {
    try {
      const raw = localStorage.getItem(storageKey(scope));
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed) && parsed.length) {
          setMessages(parsed.slice(-20));
          return;
        }
      }
    } catch (e) {
      // ignore storage parse errors
    }
    setMessages([
      {
        role: 'assistant',
        content: 'Salut. Je suis ton tuteur IA. Pose ta question et je t aide pas a pas.',
        ts: Date.now(),
      },
    ]);
  }, [scope]);

  useEffect(() => {
    try {
      localStorage.setItem(storageKey(scope), JSON.stringify(messages.slice(-20)));
    } catch (e) {
      // ignore storage errors
    }
    endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages, scope]);

  useEffect(() => {
    if (!lessonId) return;
    let active = true;
    setLoadingLesson(true);
    api
      .get(`/lessons/${lessonId}/`)
      .then((res) => {
        if (!active) return;
        setLesson(res.data || null);
      })
      .catch((err) => {
        if (!active) return;
        if (err.response?.status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        setLesson(null);
      })
      .finally(() => {
        if (active) setLoadingLesson(false);
      });

    return () => {
      active = false;
    };
  }, [lessonId, navigate]);

  const cooldownRemaining = useMemo(
    () => Math.max(0, Math.ceil((cooldownUntil - Date.now()) / 1000)),
    [cooldownUntil]
  );

  useEffect(() => {
    if (cooldownUntil <= Date.now()) return undefined;
    const timer = setInterval(() => {
      // force rerender countdown
      setInput((prev) => prev);
    }, 500);
    return () => clearInterval(timer);
  }, [cooldownUntil]);

  const canSend = !sending && input.trim().length > 0 && cooldownRemaining <= 0;

  const sendMessage = async (forced = '') => {
    if (sending) return;
    const content = String(forced || input).trim().slice(0, 1200);
    if (!content) return;
    if (Date.now() < cooldownUntil) {
      return;
    }

    const userMessage = { role: 'user', content, ts: Date.now() };
    const nextMessages = [...messages, userMessage];
    setMessages(nextMessages);
    setRetryMessage(content);
    setInput('');
    setError('');
    setSending(true);
    setCooldownUntil(Date.now() + 7000);

    const context = {};
    if (lessonId) context.lesson_id = Number(lessonId);

    try {
      // eslint-disable-next-line no-console
      console.log('sending:', content);
      const payload = {
        message: content,
        messages: nextMessages
          .slice(-12)
          .map((m) => ({ role: m.role === 'assistant' ? 'assistant' : 'user', content: messageText(m) }))
          .filter((m) => m.content),
        context,
      };
      // eslint-disable-next-line no-console
      console.log('payload', payload);
      // eslint-disable-next-line no-console
      console.log('token?', !!localStorage.getItem('access_token'));
      const res = await api.post('/ai/chat/', payload);
      // eslint-disable-next-line no-console
      console.log('response', res);
      const normalized = normalizeReply(res);
      const reply = messageText(normalized.reply);
      setMessages((prev) => [...prev, { role: 'assistant', content: reply || 'Je n ai pas de reponse pour le moment.', ts: Date.now() }]);
    } catch (err) {
      if (err.response?.status === 401) {
        navigate('/login', { replace: true });
        return;
      }
      if (err.response?.status === 429) {
        setError('Le service IA est temporairement surcharge, reessaie dans quelques secondes');
      } else if ((err.response?.status || 0) >= 500) {
        setError('Erreur serveur, reessaie');
      } else {
        setError(err.response?.data?.detail || err.response?.data?.error || 'Erreur IA. Reessaie.');
      }
      setMessages((prev) => prev.filter((m, idx) => !(idx === prev.length - 1 && m.role === 'user' && messageText(m) === content)));
    } finally {
      setSending(false);
    }
  };

  const retry = () => {
    if (!retryMessage) return;
    sendMessage(retryMessage);
  };

  const reset = async () => {
    setError('');
    setMessages([
      {
        role: 'assistant',
        content: 'Salut. Je suis ton tuteur IA. Pose ta question et je t aide pas a pas.',
        ts: Date.now(),
      },
    ]);
    try {
      localStorage.removeItem(storageKey(scope));
    } catch (e) {
      // ignore storage errors
    }
    if (lessonId) {
      try {
        await api.delete(`/ai/conversation/${lessonId}/`);
      } catch (err) {
        if (err.response?.status === 401) {
          navigate('/login', { replace: true });
        }
      }
    }
  };

  if (loadingLesson) {
    return (
      <div className="py-12 text-center">
        <Spinner />
      </div>
    );
  }

  return (
    <div className="mx-auto flex w-full max-w-4xl flex-col gap-3 py-3">
      <div className="rounded-2xl border border-slate-200 bg-white p-3 shadow-sm dark:border-slate-700 dark:bg-slate-900">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h1 className="text-lg font-bold text-slate-900 dark:text-slate-100">Chat IA</h1>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              {lesson ? `Lecon: ${lesson.title}` : 'Pose ta question et recois une reponse simple.'}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <BackButton to={lessonId ? `/lesson/${lessonId}` : '/app'} />
            <Button
              variant="danger"
              size="sm"
              onClick={reset}
              className="min-h-[44px] rounded-xl shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:shadow"
            >
              Reinitialiser
            </Button>
          </div>
        </div>
      </div>

      {error && (
        <Alert type="error">
          <div>{error}</div>
          {error.toLowerCase().includes('surcharge') && (
            <div className="mt-2">
              <Button size="sm" variant="secondary" onClick={retry}>
                Reessayer
              </Button>
            </div>
          )}
        </Alert>
      )}

      <div className="flex min-h-[62vh] flex-1 flex-col rounded-2xl border border-slate-200 bg-white p-3 shadow-sm dark:border-slate-700 dark:bg-slate-900">
        <div className="flex-1 space-y-3 overflow-y-auto rounded-xl bg-slate-50 p-3 dark:bg-slate-950/40">
          {messages.map((msg, i) => (
            <div
              key={`${msg.ts || Date.now()}-${i}`}
              className={`max-w-[88%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                msg.role === 'user'
                  ? 'ml-auto bg-emerald-100 text-emerald-950 dark:bg-emerald-500/20 dark:text-emerald-100'
                  : 'mr-auto border border-slate-200 bg-white text-slate-800 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-100'
              }`}
            >
              {typeof msg === 'string' ? msg : msg.content || msg.text || JSON.stringify(msg)}
            </div>
          ))}
          {sending && (
            <div className="mr-auto max-w-[88%] rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-200">
              IA ecrit...
            </div>
          )}
          <div ref={endRef} />
        </div>

        <div className="sticky bottom-0 mt-3 space-y-2 rounded-xl border border-slate-200 bg-white p-2 dark:border-slate-700 dark:bg-slate-900">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value.slice(0, 1200))}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                if (canSend) sendMessage();
              }
            }}
            rows={2}
            className="min-h-[52px] w-full resize-none rounded-xl border border-slate-300 px-3 py-2 text-base focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-200 dark:border-slate-600 dark:bg-slate-950"
            placeholder="Ecris ta question ici..."
            aria-label="Message a envoyer au tuteur IA"
          />
          <div className="flex items-center justify-between gap-2">
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {cooldownRemaining > 0 ? `Patiente ${cooldownRemaining}s...` : 'Tu peux envoyer un message.'}
            </p>
            <Button
              onClick={() => sendMessage()}
              disabled={!canSend}
              isLoading={sending}
              className="min-h-[48px] rounded-xl px-6"
              aria-label="Envoyer le message"
            >
              Envoyer
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
