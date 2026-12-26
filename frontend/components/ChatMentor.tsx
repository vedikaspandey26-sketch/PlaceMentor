"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useReducedMotion } from "framer-motion";
import {
  AlertTriangle,
  Bot,
  ExternalLink,
  Loader2,
  Send,
  Sparkles,
  Trash2,
  User,
} from "lucide-react";
import { api } from "@/lib/api";
import { Toast, type ToastTone } from "@/components/Toast";

type ResourceItem = {
  title: string;
  url: string;
  source?: string;
};

type ChatEntry = {
  id: string;
  role: "user" | "assistant";
  content: string;
  suggested_actions?: string[];
  resources?: ResourceItem[];
  replanned?: boolean;
};

type ChatApiResponse = {
  reply: string;
  suggested_actions: string[];
  resources: ResourceItem[];
  replanned: boolean;
  method: string;
};

type Me = { id: number; name?: string; email?: string };

const QUICK_PROMPTS = [
  "Why is System Design my top gap?",
  "Give me a 20-minute DSA drill with a video",
  "Replan my 7-day schedule",
  "Start a behavioral mock interview",
];

function ActionChipLink({ label }: { label: string }) {
  const low = label.toLowerCase();
  const href = low.includes("plan")
    ? "/plan"
    : low.includes("interview")
    ? "/interview"
    : low.includes("dashboard") || low.includes("radar") || low.includes("report")
    ? "/dashboard"
    : null;
  if (!href) {
    return (
      <span className="badge border-border-subtle bg-bg-elevated text-text-secondary">{label}</span>
    );
  }
  return (
    <Link
      href={href}
      className="badge border-border-strong bg-bg-elevated text-accent-light transition-colors hover:border-accent-secondary hover:text-text-primary"
    >
      {label}
    </Link>
  );
}

export default function ChatMentor() {
  const reduceMotion = useReducedMotion();
  const [me, setMe] = useState<Me | null>(null);
  const [loadingSession, setLoadingSession] = useState(true);
  const [messages, setMessages] = useState<ChatEntry[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [streamingId, setStreamingId] = useState<string | null>(null);
  const [streamedText, setStreamedText] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<{ tone: ToastTone; message: string } | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  const notify = useCallback((tone: ToastTone, message: string) => {
    setToast({ tone, message });
  }, []);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const identity = await api.get<Me>("/api/auth/me");
        if (!active) return;
        setMe(identity);
        const key = `pm_chat_history_${identity.id}`;
        const raw = typeof window !== "undefined" ? localStorage.getItem(key) : null;
        if (raw) {
          const parsed = JSON.parse(raw);
          if (Array.isArray(parsed)) setMessages(parsed);
        }
      } catch (e) {
        if (active) setError(e instanceof Error ? e.message : "Could not load your session.");
      } finally {
        if (active) setLoadingSession(false);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!me || typeof window === "undefined") return;
    localStorage.setItem(`pm_chat_history_${me.id}`, JSON.stringify(messages.slice(-40)));
  }, [me, messages]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
  }, [messages, sending, streamedText, reduceMotion]);

  const animateReply = useCallback(
    (entry: ChatEntry) => {
      if (reduceMotion) {
        setMessages((prev) => [...prev, entry]);
        return;
      }
      const words = entry.content.split(" ");
      setStreamingId(entry.id);
      setStreamedText("");
      setMessages((prev) => [...prev, { ...entry, content: "" }]);

      let idx = 0;
      const timer = setInterval(() => {
        idx += 3;
        const partial = words.slice(0, idx).join(" ");
        setStreamedText(partial);
        if (idx >= words.length) {
          clearInterval(timer);
          setStreamingId(null);
          setMessages((prev) => prev.map((m) => (m.id === entry.id ? entry : m)));
        }
      }, 28);
    },
    [reduceMotion]
  );

  const sendMessage = async (text: string) => {
    const clean = text.trim();
    if (!clean || !me || sending) return;

    const userMsg: ChatEntry = {
      id: `u-${Date.now()}`,
      role: "user",
      content: clean,
    };
    const historyPayload = messages.slice(-8).map((m) => ({ role: m.role, content: m.content }));
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setSending(true);
    setError(null);

    try {
      const res = await api.post<ChatApiResponse>("/api/chat", {
        user_id: me.id,
        message: clean,
        history: historyPayload,
      });
      const assistantMsg: ChatEntry = {
        id: `a-${Date.now()}`,
        role: "assistant",
        content: res.reply,
        suggested_actions: res.suggested_actions,
        resources: res.resources,
        replanned: res.replanned,
      };
      if (res.replanned) {
        notify("info", "Your 7-day plan was updated.");
      }
      animateReply(assistantMsg);
    } catch (e) {
      const msg = e instanceof Error ? e.message : "Failed to reach AI Mentor";
      setError(msg);
      notify("error", msg);
    } finally {
      setSending(false);
    }
  };

  const clearHistory = () => {
    setMessages([]);
    if (me && typeof window !== "undefined") {
      localStorage.removeItem(`pm_chat_history_${me.id}`);
    }
  };

  if (loadingSession) {
    return (
      <div className="surface-card space-y-4 p-6" aria-label="Loading chat">
        <div className="skeleton h-6 w-44" />
        <div className="skeleton h-40 w-full" />
      </div>
    );
  }

  return (
    <div className="surface-card flex flex-col overflow-hidden">
      {/* Top bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle px-5 py-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-[10px] border border-border-strong bg-bg-secondary text-accent-secondary">
            <Bot size={18} />
          </div>
          <div>
            <p className="text-sm font-semibold text-text-primary">PlaceMentor AI</p>
            <p className="text-xs text-text-muted">Context-aware mentor · LangGraph router</p>
          </div>
        </div>
        {messages.length > 0 ? (
          <button type="button" onClick={clearHistory} className="btn-secondary !px-3 !py-1.5 text-xs">
            <Trash2 size={13} />
            Clear chat
          </button>
        ) : null}
      </div>

      {error ? (
        <div
          className="mx-5 mt-4 flex items-center gap-2.5 rounded-[10px] border px-3.5 py-2.5 text-xs text-accent-danger"
          style={{ borderColor: "rgba(216, 121, 121, 0.4)", backgroundColor: "var(--bg-secondary)" }}
        >
          <AlertTriangle size={14} />
          <span>{error}</span>
        </div>
      ) : null}

      {/* Message list */}
      <div className="flex-1 space-y-4 overflow-y-auto p-5" style={{ minHeight: "380px", maxHeight: "540px" }}>
        {messages.length === 0 ? (
          <div className="py-8 text-center">
            <Sparkles size={22} className="mx-auto text-accent-secondary" />
            <h2 className="mt-3 text-base font-semibold text-text-primary">Ask anything about your placement prep</h2>
            <p className="mx-auto mt-1.5 max-w-md text-xs leading-5 text-text-secondary">
              I have context on your resume, target companies, skill gaps, 7-day plan, and mock interviews.
            </p>
            <div className="mt-5 flex flex-wrap justify-center gap-2">
              {QUICK_PROMPTS.map((q) => (
                <button
                  key={q}
                  type="button"
                  onClick={() => void sendMessage(q)}
                  className="rounded-pill border border-border-subtle bg-bg-secondary/60 px-3 py-1.5 text-xs text-text-secondary transition-colors hover:border-border-strong hover:text-text-primary"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg) => {
            const isUser = msg.role === "user";
            const displayContent = streamingId === msg.id ? streamedText : msg.content;
            return (
              <div key={msg.id} className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}>
                {!isUser ? (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-[10px] border border-border-strong bg-bg-secondary text-accent-secondary">
                    <Bot size={15} />
                  </div>
                ) : null}

                <div
                  className={`max-w-[82%] rounded-[14px] border p-3.5 text-sm leading-6 ${
                    isUser
                      ? "border-accent-primary/40 bg-[rgba(71,125,187,0.16)] text-text-primary"
                      : "border-border-subtle bg-bg-secondary/50 text-text-primary"
                  }`}
                >
                  <p className="whitespace-pre-wrap">{displayContent}</p>

                  {msg.resources && msg.resources.length > 0 ? (
                    <div className="mt-3 flex flex-wrap gap-2 border-t border-border-subtle pt-2.5">
                      {msg.resources.map((r) => (
                        <a
                          key={r.url}
                          href={r.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 rounded-pill border border-border-subtle bg-bg-elevated px-2.5 py-1 text-xs text-accent-light hover:border-border-strong"
                        >
                          {r.title}
                          <ExternalLink size={11} />
                        </a>
                      ))}
                    </div>
                  ) : null}

                  {msg.suggested_actions && msg.suggested_actions.length > 0 ? (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {msg.suggested_actions.map((act) => (
                        <ActionChipLink key={act} label={act} />
                      ))}
                    </div>
                  ) : null}
                </div>

                {isUser ? (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-[10px] border border-border-strong bg-bg-elevated text-text-secondary">
                    <User size={15} />
                  </div>
                ) : null}
              </div>
            );
          })
        )}

        {sending ? (
          <div className="flex items-center gap-3" aria-label="Mentor is typing">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-[10px] border border-border-strong bg-bg-secondary text-accent-secondary">
              <Bot size={15} />
            </div>
            <div className="flex items-center gap-1.5 rounded-[14px] border border-border-subtle bg-bg-secondary/50 px-4 py-3 text-xs text-text-muted">
              <Loader2 size={13} className="animate-spin text-accent-secondary" />
              <span>Mentor is thinking…</span>
            </div>
          </div>
        ) : null}
        <div ref={endRef} />
      </div>

      {/* Input */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void sendMessage(input);
        }}
        className="flex items-center gap-2.5 border-t border-border-subtle p-4"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about a concept, request a replan, or start a mock interview…"
          className="input-field flex-1"
          disabled={!me || sending}
        />
        <button
          type="submit"
          disabled={!me || sending || !input.trim()}
          className="btn-primary !px-4 disabled:opacity-60"
          aria-label="Send message"
        >
          <Send size={15} />
          Send
        </button>
      </form>

      {toast ? (
        <div className="fixed bottom-5 right-5 z-50 w-[min(380px,calc(100vw-2rem))]">
          <Toast tone={toast.tone} message={toast.message} onClose={() => setToast(null)} />
        </div>
      ) : null}
    </div>
  );
}
