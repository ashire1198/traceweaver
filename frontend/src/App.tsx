import { useCallback, useEffect, useMemo, useState } from "react";
import { Activity, AlertCircle, ArrowDownUp, ChevronDown, ChevronRight, Clock3, Command, GitBranch, Layers3, LoaderCircle, RefreshCw, Search, Settings2, ShieldCheck, Waves } from "lucide-react";

const API = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");
type Trace = { trace_id: string; start_time: string; end_time: string; duration_ms: number; span_count: number; error_count: number; service_names: string[] };
type Span = { span_id: string; parent_span_id: string | null; service_name: string; name: string; kind: number; start_time: string; end_time: string; duration_ms: number; status_code: number; attributes: Record<string, unknown> };
type Project = { id: string; name: string };
const shortId = (id: string) => id.slice(0, 8);
const time = (value: string) => new Date(value).toLocaleTimeString([], { hourCycle: "h23", hour: "2-digit", minute: "2-digit", second: "2-digit", fractionalSecondDigits: 3 });
const duration = (ms: number) => ms < 1 ? `${(ms * 1000).toFixed(0)} µs` : ms < 1000 ? `${ms.toFixed(1)} ms` : `${(ms / 1000).toFixed(2)} s`;

export default function App() {
  const [projectId, setProjectId] = useState(localStorage.getItem("traceweaver-project") || "");
  const [projectName, setProjectName] = useState("local-demo");
  const [, setProject] = useState<Project | null>(null);
  const [traces, setTraces] = useState<Trace[]>([]);
  const [selected, setSelected] = useState("");
  const [spans, setSpans] = useState<Span[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");
  const [expanded, setExpanded] = useState(true);

  const request = useCallback(async (path: string, init: RequestInit = {}) => {
    const response = await fetch(`${API}${path}`, init);
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || `Request failed (${response.status})`);
    }
    return response.json();
  }, []);

  const loadTraces = useCallback(async (id = projectId) => {
    if (!id.trim()) return;
    setLoading(true); setError("");
    try {
      const result = await request("/v1/traces?limit=100", { headers: { "X-Project-ID": id.trim() } });
      setTraces(result.items);
      setProjectId(id.trim());
      localStorage.setItem("traceweaver-project", id.trim());
      if (result.items.length && !result.items.some((item: Trace) => item.trace_id === selected)) setSelected(result.items[0].trace_id);
      if (!result.items.length) { setSelected(""); setSpans([]); }
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to load traces"); }
    finally { setLoading(false); }
  }, [projectId, request, selected]);

  const createProject = async () => {
    setError("");
    try {
      const created = await request("/v1/projects", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name: projectName }) });
      setProject(created); setProjectId(created.id); localStorage.setItem("traceweaver-project", created.id); await loadTraces(created.id);
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to create project"); }
  };

  useEffect(() => { if (projectId) void loadTraces(projectId); }, []);
  useEffect(() => {
    if (!selected || !projectId) return;
    let active = true;
    setDetailLoading(true);
    request(`/v1/traces/${selected}/spans`, { headers: { "X-Project-ID": projectId } })
      .then(result => { if (active) setSpans(result.spans); })
      .catch(err => { if (active) setError(err instanceof Error ? err.message : "Unable to load spans"); })
      .finally(() => { if (active) setDetailLoading(false); });
    return () => { active = false; };
  }, [selected, projectId, request]);

  const filtered = useMemo(() => traces.filter(t => t.trace_id.toLowerCase().includes(query.toLowerCase()) || t.service_names.join(" ").toLowerCase().includes(query.toLowerCase())), [traces, query]);
  const current = traces.find(t => t.trace_id === selected);
  const origin = spans.length ? Math.min(...spans.map(s => new Date(s.start_time).getTime())) : 0;
  const totalMs = spans.length ? Math.max(...spans.map(s => new Date(s.end_time).getTime())) - origin : 1;
  const services = [...new Set(spans.map(s => s.service_name))];

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Waves size={21}/></div><div><b>TraceWeaver</b><small>EVENT INTELLIGENCE</small></div></div>
      <div className="workspace-label">WORKSPACE</div>
      <button className="workspace"><span className="workspace-dot"/>Local development<ChevronDown size={14}/></button>
      <nav><div className="nav-item"><Layers3 size={17}/>Overview</div><div className="nav-item active"><Activity size={17}/>Trace Explorer</div><div className="nav-item"><GitBranch size={17}/>Service Map</div><div className="nav-item"><AlertCircle size={17}/>Incidents</div></nav>
      <div className="sidebar-bottom"><div className="nav-item"><Settings2 size={17}/>Settings</div><div className="connection"><span className="online-dot"/>API connection <b>LOCAL</b></div></div>
    </aside>
    <main className="main">
      <header className="topbar"><div className="breadcrumbs">Workspace <ChevronRight size={13}/> <b>Trace Explorer</b></div><div className="top-actions"><span className="env-pill"><span/>DEVELOPMENT</span><button className="icon-btn" title="Refresh traces" onClick={() => void loadTraces()}><RefreshCw size={16}/></button><div className="avatar">TW</div></div></header>
      <section className="page-heading"><div><div className="eyebrow">OBSERVABILITY / TELEMETRY</div><h1>Trace Explorer</h1><p>Inspect distributed requests, follow span relationships, and pinpoint latency.</p></div><div className="heading-meta"><span><ShieldCheck size={14}/> Evidence-linked telemetry</span><span><Command size={13}/> Live project data</span></div></section>
      {error && <div className="error-banner"><AlertCircle size={16}/>{error}<button onClick={() => setError("")}>Dismiss</button></div>}
      <section className="project-panel">
        <div className="project-copy"><div className="panel-icon"><Layers3 size={18}/></div><div><b>Project scope</b><small>Create a project or paste its UUID to inspect ingested traces.</small></div></div>
        <div className="project-controls"><input aria-label="Project UUID" placeholder="Project ID (UUID)" value={projectId} onChange={e => setProjectId(e.target.value)}/><button className="btn-secondary" onClick={() => void loadTraces()}>Connect</button><span className="or">or</span><input aria-label="New project name" className="project-name" value={projectName} onChange={e => setProjectName(e.target.value)} /><button className="btn-primary" onClick={() => void createProject()}>New project</button></div>
      </section>
      <section className="stats-grid">
        <div className="stat-card"><span>TRACES FOUND</span><b>{traces.length}</b><small>In selected project</small></div>
        <div className="stat-card"><span>SPANS IN VIEW</span><b>{current?.span_count ?? 0}</b><small>Across all services</small></div>
        <div className="stat-card"><span>TRACE DURATION</span><b>{current ? duration(current.duration_ms) : "—"}</b><small>Selected request</small></div>
        <div className="stat-card"><span>ERROR SPANS</span><b className={current?.error_count ? "danger" : ""}>{current?.error_count ?? 0}</b><small>{current?.error_count ? "Requires investigation" : "No recorded errors"}</small></div>
      </section>
      <section className="explorer-grid">
        <div className="panel trace-list-panel"><div className="panel-header"><div><h2>Recent traces</h2><small>{filtered.length} results · newest first</small></div><button className="icon-btn" onClick={() => void loadTraces()}><RefreshCw size={15}/></button></div><div className="search-wrap"><Search size={15}/><input placeholder="Filter by trace ID or service…" value={query} onChange={e => setQuery(e.target.value)}/></div>
          <div className="trace-list">{loading ? <div className="empty"><LoaderCircle className="spin"/>Loading traces…</div> : filtered.length ? filtered.map(trace => <button key={trace.trace_id} className={selected === trace.trace_id ? "trace-row selected" : "trace-row"} onClick={() => setSelected(trace.trace_id)}><div className="trace-row-top"><code>{shortId(trace.trace_id)}…</code><span className={trace.error_count ? "status-dot error" : "status-dot"}/></div><div className="trace-row-mid">{trace.service_names.slice(0, 2).join(" → ") || "Unknown service"}</div><div className="trace-row-bottom"><span>{time(trace.start_time)}</span><span>{duration(trace.duration_ms)}</span><span>{trace.span_count} spans</span></div></button>) : <div className="empty"><Activity size={22}/><b>No traces yet</b><span>Send an OTLP trace to this project to get started.</span></div>}</div>
        </div>
        <div className="panel waterfall-panel"><div className="panel-header waterfall-header"><div><h2>Trace waterfall</h2><small>{current ? current.trace_id : "Select a trace to inspect span timing"}</small></div>{current && <div className="trace-actions"><span className="duration-chip"><Clock3 size={13}/>{duration(current.duration_ms)}</span><button className="icon-btn" onClick={() => setExpanded(!expanded)} title="Toggle span details"><ArrowDownUp size={15}/></button></div>}</div>
          {current ? <><div className="waterfall-summary"><div><span>TRACE ID</span><code>{current.trace_id}</code></div><div><span>START TIME</span><b>{time(current.start_time)}</b></div><div><span>SERVICES</span><b>{services.length || current.service_names.length}</b></div></div><div className="timeline"><div className="timeline-label">SPAN / SERVICE</div><div className="timeline-scale"><span>0 ms</span><span>{duration(totalMs / 2)}</span><span>{duration(totalMs)}</span></div></div>
            {detailLoading ? <div className="empty"><LoaderCircle className="spin"/>Loading spans…</div> : expanded && <div className="span-list">{spans.map((span, index) => { const left = Math.max(0, (new Date(span.start_time).getTime() - origin) / totalMs * 100); const width = Math.max(0.7, span.duration_ms / totalMs * 100); const depth = span.parent_span_id ? 1 : 0; return <div className="span-row" key={span.span_id}><div className="span-label" style={{ paddingLeft: depth ? 28 : 12 }}><span className={span.status_code === 2 ? "service-mark failed" : "service-mark"}>{span.status_code === 2 ? "!" : "·"}</span><div><b>{span.name}</b><small>{span.service_name} · {shortId(span.span_id)}</small></div></div><div className="span-track"><div className={span.status_code === 2 ? "span-bar failed" : `span-bar tone-${index % 5}`} style={{ left: `${left}%`, width: `${width}%` }} title={`${span.name}: ${duration(span.duration_ms)}`}/></div><div className="span-duration">{duration(span.duration_ms)}</div></div> })}</div>}
            <div className="waterfall-footer"><span><i className="legend-dot"/>Span duration</span><span><i className="legend-dot failed"/>Error span</span><span>{spans.length} spans displayed</span></div>
          </> : <div className="empty large"><Waves size={30}/><b>Your trace timeline will appear here</b><span>Create a project and send telemetry, or select a trace from the list.</span></div>}
        </div>
      </section>
      <footer className="footer"><span>TRACEWEAVER <b>0.1.0</b></span><span>Built for evidence-first debugging</span></footer>
    </main>
  </div>;
}
