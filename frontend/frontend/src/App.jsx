import { useCallback, useEffect, useRef, useState } from "react";

const API = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

const AGENTS = [
  { id: "sales", name: "Sales", does: "Understands what you need: amount and tenure" },
  { id: "verification", name: "Verification", does: "Checks your mobile and PAN; KYC from the CRM" },
  { id: "underwriting", name: "Underwriting", does: "Credit score, limit and EMI-to-salary checks" },
  { id: "sanction", name: "Sanction", does: "Writes your sanction letter" },
];

const TRY = [
  ["9876543210", "Approved at once (score 812)"],
  ["9123456780", "Asks for salary (above limit)"],
  ["9700011122", "Counter-offer (over 2x limit)"],
  ["9988776655", "Rejected (score 655)"],
];

const inr = (n) => (n == null ? "–" : "₹" + Number(n).toLocaleString("en-IN"));
const newSession = () => "web-" + Math.random().toString(36).slice(2, 12);

export default function App() {
  const [sessionId, setSessionId] = useState(newSession);
  const [messages, setMessages] = useState([]);
  const [quick, setQuick] = useState([]);
  const [agent, setAgent] = useState("sales");
  const [decision, setDecision] = useState(null);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const started = useRef("");
  const listRef = useRef(null);
  const inputRef = useRef(null);

  const send = useCallback(
    async (text, sid = sessionId) => {
      setBusy(true);
      setError("");
      if (text) setMessages((m) => [...m, { from: "you", text }]);
      try {
        const res = await fetch(`${API}/chat`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text, session_id: sid }),
        });
        if (!res.ok) throw new Error(`Server answered ${res.status}`);
        const data = await res.json();
        setMessages((m) => [...m, { from: "bot", text: data.reply, agent: data.agent }]);
        setQuick(data.quick_replies || []);
        setAgent(data.agent);
        setDecision(data.decision || null);
      } catch {
        setError(`Can't reach the loan service at ${API}. Is the backend running?`);
      } finally {
        setBusy(false);
        inputRef.current?.focus();
      }
    },
    [sessionId],
  );

  // Greeting once per session (StrictMode runs effects twice in development)
  useEffect(() => {
    if (started.current === sessionId) return;
    started.current = sessionId;
    send("", sessionId);
  }, [sessionId, send]);

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, busy]);

  const submit = (e) => {
    e.preventDefault();
    const text = input.trim();
    if (!text || busy) return;
    setInput("");
    send(text);
  };

  const restart = () => {
    setMessages([]);
    setQuick([]);
    setDecision(null);
    setAgent("sales");
    setSessionId(newSession());
  };

  const activeIndex = AGENTS.findIndex((a) => a.id === agent);
  const finished = decision?.application_id;

  return (
    <div className="page">
      <header className="top">
        <div className="brand">
          <span className="logo" aria-hidden="true">₹</span>
          <div>
            <h1>AI Loan Assistant</h1>
            <p>Personal loans, decided in one conversation</p>
          </div>
        </div>
        <button className="ghost" onClick={restart}>Start over</button>
      </header>

      <main className="layout">
        <aside className="side">
          <section className="card">
            <h2>Agents working on your application</h2>
            <ol className="pipeline">
              {AGENTS.map((a, i) => {
                const state = finished || i < activeIndex ? "done" : i === activeIndex ? "active" : "todo";
                return (
                  <li key={a.id} className={state} aria-current={state === "active" ? "step" : undefined}>
                    <span className="dot" aria-hidden="true">{state === "done" ? "✓" : i + 1}</span>
                    <div>
                      <strong>{a.name}</strong>
                      <span>{a.does}</span>
                    </div>
                  </li>
                );
              })}
            </ol>
          </section>

          {decision && <DecisionCard d={decision} />}

          <section className="card muted">
            <h2>Demo customers to try</h2>
            <ul className="try">
              {TRY.map(([phone, what]) => (
                <li key={phone}><code>{phone}</code><span>{what}</span></li>
              ))}
            </ul>
            <p className="note">Any other valid number is treated as a new customer and asked for a PAN.</p>
          </section>
        </aside>

        <section className="chat card" aria-label="Conversation">
          <div className="messages" ref={listRef} aria-live="polite">
            {messages.map((m, i) => (
              <div key={i} className={`msg ${m.from}`}>
                {m.from === "bot" && <span className="tag">{AGENTS.find((a) => a.id === m.agent)?.name} agent</span>}
                <p>{m.text}</p>
              </div>
            ))}
            {busy && <div className="msg bot typing" aria-label="Assistant is typing"><span /><span /><span /></div>}
            {error && <div className="error" role="alert">{error}</div>}
          </div>

          {quick.length > 0 && (
            <div className="quick">
              {quick.map((q) => (
                <button key={q} disabled={busy} onClick={() => (q === "Start over" ? restart() : send(q))}>{q}</button>
              ))}
            </div>
          )}

          <form className="composer" onSubmit={submit}>
            <label htmlFor="msg" className="sr-only">Your message</label>
            <input
              id="msg"
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your answer…"
              autoComplete="off"
              autoFocus
            />
            <button type="submit" disabled={busy || !input.trim()}>Send</button>
          </form>
        </section>
      </main>
    </div>
  );
}

function DecisionCard({ d }) {
  const approved = d.status === "APPROVED";
  const label = { APPROVED: "Approved", REJECTED: "Not approved", NEEDS_SALARY: "Salary needed" }[d.status] || d.status;
  return (
    <section className={`card decision ${approved ? "ok" : d.status === "REJECTED" ? "no" : "wait"}`}>
      <h2>Decision</h2>
      <p className="status">{label}</p>
      <dl>
        <div><dt>Amount</dt><dd>{inr(d.amount)}</dd></div>
        <div><dt>Tenure</dt><dd>{d.tenure_months} months</dd></div>
        <div><dt>Credit score</dt><dd>{d.credit_score ?? "–"}</dd></div>
        <div><dt>Pre-approved limit</dt><dd>{inr(d.pre_approved_limit)}</dd></div>
        {d.interest_rate != null && <div><dt>Interest</dt><dd>{d.interest_rate}% a year</dd></div>}
        {d.emi != null && <div><dt>EMI</dt><dd>{inr(d.emi)}</dd></div>}
      </dl>
      <h3>Why</h3>
      <ul className="reasons">{d.reasons.map((r) => <li key={r}>{r}</li>)}</ul>
      {d.letter_url && (
        <a className="download" href={`${API}${d.letter_url}`} target="_blank" rel="noreferrer">
          Download sanction letter (PDF)
        </a>
      )}
      {d.application_id && <p className="note">Reference {d.application_id}</p>}
    </section>
  );
}
