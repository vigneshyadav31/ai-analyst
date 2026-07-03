import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api } from "./api.js";
import DocumentPanel from "./DocumentPanel.jsx";
import { Icon, Logo, toolIcon } from "./icons.jsx";
import { Markdown } from "./markdown.jsx";

const MODES = [
  {
    key: "ask",
    label: "Ask",
    icon: "ask",
    tab: "Grounded answers with citations",
    placeholder: "Ask about your documents…",
    heading: "Ask your documents.",
    blurb:
      "Grounded answers with inline citations from your indexed PDFs. If nothing relevant is found, the analyst refuses rather than guessing.",
    examples: [
      "How many paid leave days do I get?",
      "What is the AcmeCloud Pro plan price?",
      "What is the password policy?",
    ],
  },
  {
    key: "agent",
    label: "Agent",
    icon: "agent",
    tab: "Plans and acts through tools",
    placeholder: "Ask the agent to find or do something…",
    heading: "Put the agent to work.",
    blurb:
      "It plans, calls real tools, remembers the conversation, and asks before doing anything risky.",
    examples: [
      "What's the weather in Mumbai?",
      "What is Asha Rao's leave balance?",
      "File a ticket: laptop won't boot",
    ],
  },
  {
    key: "chat",
    label: "Chat",
    icon: "chat",
    tab: "Plain model, no documents",
    placeholder: "Chat with the model…",
    heading: "Chat with the model.",
    blurb: "A plain conversation — no documents, no tools. Good for quick drafting or reasoning.",
    examples: [
      "Summarize the idea of retrieval-augmented generation.",
      "Draft a short out-of-office message.",
      "Explain embeddings like I'm new to this.",
    ],
  },
];

const LS = { session: "aia.session", mode: "aia.mode", msgs: "aia.messages" };
const newSession = () => "web-" + Math.random().toString(36).slice(2, 10);
const read = (k, fb) => {
  try {
    const v = localStorage.getItem(k);
    return v == null ? fb : v;
  } catch {
    return fb;
  }
};

export default function App() {
  const [messages, setMessages] = useState(() => {
    try {
      return JSON.parse(read(LS.msgs, "[]"));
    } catch {
      return [];
    }
  });
  const [input, setInput] = useState("");
  const [mode, setMode] = useState(() => read(LS.mode, "ask"));
  const [loading, setLoading] = useState(false);
  const [health, setHealth] = useState(null);
  const [stats, setStats] = useState(null);
  const [tools, setTools] = useState([]);
  const [sessionId, setSessionId] = useState(() => {
    const s = read(LS.session, null);
    if (s) return s;
    const n = newSession();
    try {
      localStorage.setItem(LS.session, n);
    } catch {}
    return n;
  });
  const [navOpen, setNavOpen] = useState(false);
  const [toasts, setToasts] = useState([]);
  const [refreshKey, setRefreshKey] = useState(0);

  const threadRef = useRef(null);
  const taRef = useRef(null);
  const toastId = useRef(0);

  const active = useMemo(() => MODES.find((m) => m.key === mode) || MODES[0], [mode]);
  const modeIndex = MODES.findIndex((m) => m.key === mode);

  const toast = useCallback((msg, type = "info") => {
    const id = ++toastId.current;
    setToasts((t) => [...t, { id, msg, type }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 3600);
  }, []);

  // persist
  useEffect(() => {
    try {
      localStorage.setItem(LS.msgs, JSON.stringify(messages.slice(-60)));
    } catch {}
  }, [messages]);
  useEffect(() => {
    try {
      localStorage.setItem(LS.mode, mode);
    } catch {}
  }, [mode]);

  // health + stats
  useEffect(() => {
    let alive = true;
    const load = () => {
      api.health().then((h) => alive && setHealth(h)).catch(() => alive && setHealth({ status: "offline" }));
      api.stats().then((s) => alive && setStats(s)).catch(() => {});
    };
    load();
    const t = setInterval(load, 30000);
    return () => {
      alive = false;
      clearInterval(t);
    };
  }, [refreshKey, messages.length]);

  // tools (for the agent empty state)
  useEffect(() => {
    api
      .tools()
      .then((r) => setTools((r?.tools || []).map((t) => (typeof t === "string" ? { name: t } : t))))
      .catch(() => {});
  }, []);

  // autoscroll + textarea autosize
  useEffect(() => {
    threadRef.current?.scrollTo({ top: threadRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, loading]);
  useEffect(() => {
    const el = taRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 180) + "px";
  }, [input]);

  async function send() {
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    const history = messages.map((m) => ({ role: m.role, text: m.text }));
    setMessages((m) => [...m, { role: "user", text }]);
    setLoading(true);
    try {
      if (mode === "ask") {
        const r = await api.ask(text, history);
        if (r.error) throw new Error(r.reason || r.error);
        setMessages((m) => [...m, { role: "model", text: r.answer, citations: r.citations, cached: r.cached }]);
      } else if (mode === "agent") {
        const approvals = { send_email: true, create_ticket: true };
        const r = await api.agent(text, sessionId, approvals);
        if (r.error) throw new Error(r.reason || r.error);
        setMessages((m) => [
          ...m,
          { role: "model", text: r.answer, steps: r.steps, stoppedAtLimit: r.stoppedAtLimit },
        ]);
      } else {
        const r = await api.chat(text, history);
        if (r.error) throw new Error(r.reason || r.error);
        setMessages((m) => [...m, { role: "model", text: r.reply }]);
      }
    } catch (e) {
      setMessages((m) => [...m, { role: "model", text: e.message || "Something went wrong.", error: true }]);
      toast("Request failed", "error");
    } finally {
      setLoading(false);
      setRefreshKey((k) => k + 1);
    }
  }

  function clearConversation() {
    if (messages.length && !confirm("Clear this conversation? The agent's memory resets too.")) return;
    setMessages([]);
    const n = newSession();
    setSessionId(n);
    try {
      localStorage.setItem(LS.session, n);
      localStorage.removeItem(LS.msgs);
    } catch {}
    toast("Conversation cleared", "info");
  }

  function useExample(text) {
    setInput(text);
    setNavOpen(false);
    taRef.current?.focus();
  }

  const online = health?.status === "ok";

  return (
    <div className="app">
      {navOpen && <div className="backdrop" onClick={() => setNavOpen(false)} />}

      <aside className={`sidebar${navOpen ? " open" : ""}`}>
        <div className="side-head">
          <div className="brand">
            <span className="brand-mark">
              <Logo size={22} />
            </span>
            <div>
              <div className="brand-name">AI Analyst</div>
              <div className="brand-sub">Grounded · cited · measured</div>
            </div>
          </div>
          <div className="status">
            <span className={`dot ${online ? "ok" : "off"}`} />
            {online
              ? `${health.indexedChunks ?? 0} chunks · ${health.model || "model"}`
              : "backend offline"}
          </div>
        </div>

        <div className="side-body">
          <DocumentPanel onChange={() => setRefreshKey((k) => k + 1)} toast={toast} />

          {stats?.requests > 0 && (
            <section className="side-section">
              <div className="side-title">
                <span>Usage</span>
              </div>
              <div className="usage">
                <Stat icon="activity" label="Requests" value={stats.requests} />
                <Stat icon="timer" label="Avg latency" value={`${stats.avgLatencyMs}ms`} />
                <Stat icon="hash" label="Tokens" value={fmt(stats.totalTokens)} />
                <Stat icon="dollar" label="Est. cost" value={`$${stats.totalCostUSD}`} />
                {stats.cacheHits > 0 && <Stat icon="refresh" label="Cache hits" value={stats.cacheHits} />}
              </div>
            </section>
          )}
        </div>
      </aside>

      <main className="main">
        <div className="topbar">
          <button className="icon-btn menu-btn" onClick={() => setNavOpen(true)} aria-label="Open menu">
            <Icon name="menu" />
          </button>

          <div className="seg" role="tablist" aria-label="Mode">
            <span className="seg-thumb" style={{ transform: `translateX(${modeIndex * 100}%)` }} />
            {MODES.map((m) => (
              <button
                key={m.key}
                role="tab"
                aria-selected={mode === m.key}
                className={`seg-btn${mode === m.key ? " is-active" : ""}`}
                onClick={() => setMode(m.key)}
              >
                <Icon name={m.icon} size={16} />
                <span>{m.label}</span>
              </button>
            ))}
          </div>

          <div className="topbar-spacer" />
          <span className="mode-hint">{active.tab}</span>
          <button
            className="icon-btn"
            onClick={clearConversation}
            disabled={messages.length === 0 && !loading}
            aria-label="Clear conversation"
            title="Clear conversation"
          >
            <Icon name="refresh" size={17} />
          </button>
        </div>

        {health && !online && (
          <div className="banner" role="status">
            <Icon name="alert" size={16} />
            Backend offline — run <code>npm run dev</code> in <code>AI-Analyst/backend</code>.
          </div>
        )}

        <div className="thread" ref={threadRef} aria-live="polite">
          {messages.length === 0 && !loading ? (
            <EmptyState mode={active} tools={mode === "agent" ? tools : []} onPick={useExample} />
          ) : (
            <div className="thread-inner">
              {messages.map((m, i) =>
                m.role === "user" ? (
                  <div className="msg user" key={i}>
                    <div className="bubble">{m.text}</div>
                  </div>
                ) : (
                  <ModelMessage key={i} m={m} />
                )
              )}
              {loading && (
                <div className="msg model">
                  <div className="msg-head">
                    <span className="who">
                      <span className="who-mark">
                        <Icon name="sparkles" size={13} />
                      </span>
                      Analyst
                    </span>
                  </div>
                  <div className="typing">
                    <span className="dots">
                      <i />
                      <i />
                      <i />
                    </span>
                    {mode === "agent" ? "Planning…" : mode === "ask" ? "Searching your documents…" : "Thinking…"}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="composer-wrap">
          <div className="composer">
            <textarea
              ref={taRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  send();
                }
              }}
              placeholder={active.placeholder}
              rows={1}
              aria-label="Message"
            />
            <button className="send" onClick={send} disabled={loading || !input.trim()} aria-label="Send">
              <Icon name="send" size={18} />
            </button>
          </div>
          <div className="composer-hint">
            <Icon name="enter" size={13} />
            <span>
              <kbd>Enter</kbd> to send · <kbd>Shift</kbd>+<kbd>Enter</kbd> for a new line
            </span>
          </div>
        </div>
      </main>

      <div className="toasts" aria-live="polite">
        {toasts.map((t) => (
          <div key={t.id} className={`toast ${t.type}`}>
            <span className="t-ico">
              <Icon name={t.type === "ok" ? "check" : t.type === "error" ? "alert" : "sparkles"} size={16} />
            </span>
            {t.msg}
          </div>
        ))}
      </div>
    </div>
  );
}

function ModelMessage({ m }) {
  return (
    <div className={`msg model`}>
      <div className="msg-head">
        <span className="who">
          <span className="who-mark">
            <Icon name="sparkles" size={13} />
          </span>
          Analyst
        </span>
        {m.cached && (
          <span className="pill">
            <Icon name="refresh" size={11} /> cached
          </span>
        )}
        {m.stoppedAtLimit && (
          <span className="pill">
            <Icon name="alert" size={11} /> step limit
          </span>
        )}
      </div>

      {m.steps?.length > 0 && (
        <div className="trace">
          <div className="trace-head">
            <Icon name="wrench" size={13} /> Tool trace
          </div>
          {m.steps.map((s, j) => {
            const name = s.tool || s.name || "tool";
            const detail = typeof s.observation === "string" ? s.observation : typeof s.result === "string" ? s.result : "";
            return (
              <div className="trace-step" key={j}>
                <span className="trace-num">{j + 1}</span>
                <Icon name={toolIcon(name)} size={15} className="trace-ico" />
                <span className="trace-tool">{name}</span>
                {detail && <span className="trace-detail">{detail}</span>}
              </div>
            );
          })}
        </div>
      )}

      {m.error ? (
        <div className="answer error">
          <Icon name="alert" size={15} /> {m.text}
        </div>
      ) : (
        <div className="answer">
          <Markdown text={m.text} />
        </div>
      )}

      <div className="msg-foot">
        {!m.error && <CopyButton text={m.text} />}
        {m.citations?.length > 0 && (
          <div className="cites">
            {m.citations.map((c, j) => (
              <span className="cite" key={j} title={`${c.source} · page ${c.page}`}>
                <Icon name="file" size={13} />
                <span className="src">{c.source}</span>
                <span>· p.{c.page}</span>
                {c.score != null && <span className="score">{(c.score * 100).toFixed(0)}%</span>}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function CopyButton({ text }) {
  const [ok, setOk] = useState(false);
  return (
    <button
      className={`ghost-btn${ok ? " copied" : ""}`}
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(text);
          setOk(true);
          setTimeout(() => setOk(false), 1500);
        } catch {}
      }}
    >
      <Icon name={ok ? "check" : "copy"} size={14} />
      {ok ? "Copied" : "Copy"}
    </button>
  );
}

function EmptyState({ mode, tools, onPick }) {
  return (
    <div className="empty">
      <span className="empty-mark">
        <Icon name={mode.icon} size={24} />
      </span>
      <h2>{mode.heading}</h2>
      <p>{mode.blurb}</p>
      <div className="examples">
        {mode.examples.map((ex) => (
          <button className="example" key={ex} onClick={() => onPick(ex)}>
            <Icon name={mode.icon} size={16} />
            {ex}
          </button>
        ))}
      </div>
      {tools.length > 0 && (
        <div className="tools-strip">
          <div className="t-label">Available tools</div>
          <div className="tools-grid">
            {tools.map((t) => (
              <span className="tool-chip" key={t.name} title={t.description || t.name}>
                <Icon name={toolIcon(t.name)} size={14} />
                {t.name}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function Stat({ icon, label, value }) {
  return (
    <div className="stat">
      <Icon name={icon} size={15} className="stat-ico" />
      <span className="stat-label">{label}</span>
      <span className="stat-val">{value}</span>
    </div>
  );
}

function fmt(n) {
  if (n == null) return "0";
  return n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1) + "k" : String(n);
}
