import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { diffWordsWithSpace } from "diff";
import {
  Feather,
  Copy,
  Download,
  Sparkles,
  PanelLeft,
  Check,
  LoaderCircle,
} from "lucide-react";
import "./style.css";
import { Landing, ModelPage, type ModelInfo } from "./Landing";
import "@fontsource/dm-sans/400.css";
import "@fontsource/dm-sans/500.css";
import "@fontsource/dm-sans/600.css";

type Health = {
  available: boolean;
  busy: boolean;
  model: string;
  max_words: number;
  reason?: string;
};
type Result = {
  text: string;
  seconds: number;
  warnings: string[];
  peak_process_mib: number;
};
type InstallEvent = Event & { prompt: () => Promise<void> };
const sample =
  "I wanted to reach out to let you know that we have made some changes to the project timeline. The first draft will be ready on 12 December, and we would really appreciate it if you could share your feedback by 15 December. This will help us keep things moving forward.";

function App() {
  const [view, setView] = useState<"home" | "studio" | "models">("home");
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [model, setModel] = useState("qwen3-baseline");
  const [editing, setEditing] = useState(false);
  const [selection, setSelection] = useState<{
    start: number;
    end: number;
    snapshot: string;
  } | null>(null);
  const [alternative, setAlternative] = useState<Result | null>(null);
  const [text, setText] = useState("");
  const [tone, setTone] = useState("natural");
  const [strength, setStrength] = useState("medium");
  const [health, setHealth] = useState<Health | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [original, setOriginal] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [compare, setCompare] = useState(false);
  const [install, setInstall] = useState<InstallEvent | null>(null);
  const words = text.trim() ? text.trim().split(/\s+/).length : 0;
  const limit = health?.max_words || 150;
  useEffect(() => {
    let active = true;
    const refresh = () =>
      fetch("/api/health")
        .then((r) => {
          if (!r.ok) throw Error();
          return r.json();
        })
        .then((h) => {
          if (active) setHealth(h);
        })
        .catch(() => {
          if (active) setHealth(null);
        });
    const refreshModels = () =>
      fetch("/api/models")
        .then((r) => (r.ok ? r.json() : Promise.reject()))
        .then((data) => {
          if (active) setModels(data.models);
        })
        .catch(() => {
          if (active) setModels([]);
        });
    refresh();
    refreshModels();
    const timer = window.setInterval(() => {
      refresh();
      refreshModels();
    }, 10000);
    const listener = (event: Event) => {
      event.preventDefault();
      setInstall(event as InstallEvent);
    };
    window.addEventListener("beforeinstallprompt", listener);
    return () => {
      active = false;
      clearInterval(timer);
      window.removeEventListener("beforeinstallprompt", listener);
    };
  }, []);
  async function rewrite() {
    setBusy(true);
    setError("");
    setNotice("");
    setResult(null);
    const submitted = text;
    try {
      const response = await fetch("/api/rewrite", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: submitted, tone, strength, model }),
        signal: AbortSignal.timeout(250000),
      });
      const data = await response.json();
      if (!response.ok)
        throw Error(
          typeof data.detail === "string"
            ? data.detail
            : "The draft could not be processed. Check its length and try again.",
        );
      setResult(data);
      setOriginal(submitted);
    } catch (err) {
      setError(
        err instanceof Error && err.name === "TimeoutError"
          ? "The request timed out. The local job may still be finishing."
          : err instanceof Error
            ? err.message
            : "Connection failed. Check the backend.",
      );
    } finally {
      setBusy(false);
    }
  }
  async function copy() {
    try {
      await navigator.clipboard.writeText(result!.text);
      setNotice("Copied to clipboard.");
    } catch {
      setNotice(
        "Clipboard is unavailable. Select and copy the rewrite manually.",
      );
    }
  }
  function download() {
    const url = URL.createObjectURL(
      new Blob([result!.text], { type: "text/plain;charset=utf-8" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = "clearline-rewrite.txt";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    setNotice("Rewrite downloaded.");
  }
  async function refineSelection() {
    if (!selection || !result) return;
    setBusy(true);
    setError("");
    setAlternative(null);
    try {
      const response = await fetch("/api/rewrite", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: selection.snapshot.slice(selection.start, selection.end),
          tone,
          strength,
          model,
        }),
        signal: AbortSignal.timeout(250000),
      });
      const data = await response.json();
      if (!response.ok)
        throw Error(
          typeof data.detail === "string"
            ? data.detail
            : "The selection could not be rewritten.",
        );
      setAlternative(data);
    } catch (error) {
      setError(error instanceof Error ? error.message : "Connection failed.");
    } finally {
      setBusy(false);
    }
  }
  function applyAlternative() {
    if (!result || !selection || !alternative) return;
    if (result.text !== selection.snapshot) {
      setError("The draft changed. Select the passage again.");
      setAlternative(null);
      return;
    }
    setResult({
      ...result,
      text:
        result.text.slice(0, selection.start) +
        alternative.text +
        result.text.slice(selection.end),
      warnings: [...new Set([...result.warnings, ...alternative.warnings])],
    });
    setSelection(null);
    setAlternative(null);
  }
  if (view === "home") return <Landing open={setView} />;
  if (view === "models")
    return <ModelPage models={models} open={() => setView("studio")} />;
  return (
    <div className="app">
      <aside>
        <a className="brand" href="/">
          <span className="logo">
            <Feather size={24} />
          </span>
          clearline<span className="brand-dot">.</span>
        </a>
        <div className="workspace-label">YOUR WORKSPACE</div>
        <button className="nav-active" onClick={() => setView("studio")}>
          <PanelLeft size={19} /> Writing studio
        </button>
        <button className="nav-secondary" onClick={() => setView("models")}>
          Models & training
        </button>
        <button className="nav-secondary" onClick={() => setView("home")}>
          Home
        </button>
        <div className="sidebar-note">
          <span className="small-title">A little more you.</span>
          <p>Give your ideas the clarity they deserve.</p>
          <div className="paper-lines">
            <i />
            <i />
            <i />
            <i />
          </div>
        </div>
        <div className="local-note">
          <span className="status-dot" /> Local workspace
          <p>
            Your drafts stay in this session. Processing runs on your computer.
          </p>
        </div>
      </aside>
      <main>
        <header>
          <span>Writing studio</span>
          <div className="header-right">
            <button onClick={() => setView("models")}>Models</button>
            {install && (
              <button
                onClick={async () => {
                  await install.prompt();
                  setInstall(null);
                }}
              >
                Install app
              </button>
            )}
            <span className="model-pill">
              {health?.available
                ? "Local model connected"
                : "Local inference unavailable"}
            </span>
          </div>
        </header>
        <div className="content">
          <div className="intro">
            <div>
              <span className="eyebrow">THOUGHTFULLY REWRITTEN</span>
              <h1>Your words, a little clearer.</h1>
              <p>Shape your draft into natural, confident writing.</p>
            </div>
            <span className="intro-icon">
              <Feather size={35} strokeWidth={1.2} />
            </span>
          </div>
          <section className="controls" aria-label="Rewrite settings">
            <div className="tone-control">
              <label htmlFor="model">Model</label>
              <select
                id="model"
                value={model}
                disabled={busy}
                onChange={(e) => setModel(e.target.value)}
              >
                {models.length ? (
                  models.map((m) => (
                    <option key={m.id} value={m.id} disabled={!m.available}>
                      {m.name}
                      {m.available ? "" : " · unavailable"}
                    </option>
                  ))
                ) : (
                  <option value="qwen3-baseline">Waiting for backend</option>
                )}
              </select>
            </div>
            <div className="tone-control">
              <label htmlFor="tone">Tone</label>
              <select
                id="tone"
                value={tone}
                disabled={busy}
                onChange={(e) => setTone(e.target.value)}
              >
                {["natural", "professional", "friendly", "concise"].map((t) => (
                  <option key={t} value={t}>
                    {t[0].toUpperCase() + t.slice(1)}
                  </option>
                ))}
              </select>
            </div>
            <fieldset disabled={busy}>
              <legend>Rewrite strength</legend>
              <div className="segmented">
                {["light", "medium", "strong"].map((s) => (
                  <button
                    key={s}
                    aria-pressed={strength === s}
                    onClick={() => setStrength(s)}
                  >
                    {s[0].toUpperCase() + s.slice(1)}
                  </button>
                ))}
              </div>
            </fieldset>
            <span className="controls-note">
              Keep the meaning.
              <br />
              Find the flow.
            </span>
          </section>
          <section className="editors">
            <div className="editor-panel">
              <div className="panel-heading">
                <h2>Your draft</h2>
                <button
                  className="text-button"
                  disabled={busy || !text}
                  onClick={() => setText("")}
                >
                  Clear
                </button>
              </div>
              <label className="sr-only" htmlFor="draft">
                Original draft
              </label>
              <textarea
                id="draft"
                maxLength={4000}
                disabled={busy}
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Every good piece starts with a first draft. Paste yours here…"
              />
              <div className="editor-bottom">
                <span className={words > limit ? "over-limit" : ""}>
                  {words} / {limit} words
                </span>
                <button
                  className="text-button"
                  disabled={busy}
                  onClick={() => setText(sample)}
                >
                  Try an example
                </button>
              </div>
            </div>
            <div className="editor-panel output">
              <div className="panel-heading">
                <h2>Your rewrite</h2>
                <button
                  className="text-button"
                  disabled={!result}
                  onClick={() => {
                    setEditing(!editing);
                    setCompare(false);
                  }}
                >
                  {editing ? "Done editing" : "Edit result"}
                </button>
                <label className="toggle">
                  <input
                    type="checkbox"
                    checked={compare}
                    onChange={(e) => setCompare(e.target.checked)}
                  />{" "}
                  Show changes
                </label>
              </div>
              {result && editing ? (
                <textarea
                  aria-label="Edit rewrite"
                  disabled={busy}
                  value={result.text}
                  onSelect={(e) => {
                    const target = e.currentTarget;
                    if (target.selectionEnd > target.selectionStart) {
                      setSelection({
                        start: target.selectionStart,
                        end: target.selectionEnd,
                        snapshot: target.value,
                      });
                      setAlternative(null);
                    }
                  }}
                  onChange={(e) => {
                    setResult({ ...result, text: e.target.value });
                    setSelection(null);
                    setAlternative(null);
                  }}
                />
              ) : result ? (
                <div
                  className="rewrite-text"
                  tabIndex={0}
                  aria-label="Rewritten text"
                >
                  {compare
                    ? diffWordsWithSpace(original, result.text).map(
                        (part, index) =>
                          part.added ? (
                            <ins key={index}>{part.value}</ins>
                          ) : part.removed ? (
                            <del key={index}>{part.value}</del>
                          ) : (
                            <span key={index}>{part.value}</span>
                          ),
                      )
                    : result.text}
                </div>
              ) : (
                <div className="empty-output">
                  {busy ? (
                    <LoaderCircle className="spin" size={34} />
                  ) : (
                    <span className="empty-icon">
                      <Feather size={28} />
                    </span>
                  )}
                  <h3>
                    {busy
                      ? "Finding the right words…"
                      : "A fresh perspective awaits"}
                  </h3>
                  <p>
                    {busy
                      ? "CPU generation can take a few minutes."
                      : "Your revised draft will appear here, ready for a final read."}
                  </p>
                </div>
              )}
              <div className="editor-bottom">
                <span>
                  {result
                    ? `${result.seconds}s · ${result.text.trim().split(/\s+/).length} words`
                    : "Ready when you are"}
                </span>
                <div className="actions">
                  <button
                    disabled={!result}
                    onClick={copy}
                    aria-label="Copy rewrite"
                  >
                    <Copy size={17} />
                  </button>
                  <button
                    disabled={!result}
                    onClick={download}
                    aria-label="Download rewrite"
                  >
                    <Download size={17} />
                  </button>
                </div>
              </div>
            </div>
          </section>
          {editing && result && (
            <section className="selection-tools">
              <p>
                Select a sentence or passage in your rewrite to request another
                version.
              </p>
              <button
                disabled={!selection || busy || !health?.available}
                onClick={refineSelection}
              >
                Rewrite selected passage
              </button>
              {alternative && (
                <div className="alternative">
                  <p>{alternative.text}</p>
                  {alternative.warnings.map((w) => (
                    <p key={w} className="alert">
                      {w}
                    </p>
                  ))}
                  <button onClick={applyAlternative}>Use this version</button>
                  <button onClick={() => setAlternative(null)}>
                    Keep current version
                  </button>
                </div>
              )}
            </section>
          )}
          <div className="generate-row">
            <span>
              <Check size={16} /> Meaning comes first. Review every rewrite.
            </span>
            <button
              className="generate"
              disabled={
                busy ||
                !health?.available ||
                !models.some((m) => m.id === model && m.available) ||
                health?.busy ||
                !words ||
                words > limit
              }
              onClick={rewrite}
            >
              {busy ? (
                <LoaderCircle className="spin" size={18} />
              ) : (
                <Sparkles size={18} />
              )}{" "}
              {busy ? "Rewriting…" : "Rewrite draft"}
            </button>
          </div>
          {error && (
            <div className="alert" role="alert">
              {error}
            </div>
          )}
          {notice && (
            <div className="notice" role="status">
              {notice}
            </div>
          )}
          {result?.warnings.map((w) => (
            <div className="alert" key={w}>
              {w}
            </div>
          ))}
          {result && (
            <p className="review-note">
              Automatic checks cover selected protected details. Review meaning,
              names, qualifications, and intent yourself.
            </p>
          )}
          {!health?.available && (
            <div className="setup-note">
              <strong>
                {health?.reason ||
                  (health
                    ? "Download your local model to begin."
                    : "Start the local backend to begin.")}
              </strong>
              <span>
                Follow the Windows setup guide included with this project, then
                return here.
              </span>
            </div>
          )}
          <footer>
            <span>PRIVATE BY DESIGN · LOCAL BY DEFAULT</span>
            <span>
              {health?.model || "Local CPU inference"} · The installed shell
              needs the local backend for rewriting.
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
