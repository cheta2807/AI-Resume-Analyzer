import { useEffect, useRef, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const STEPS = ["Reading your file", "Checking structure", "Scoring bullet points", "Matching job roles", "Writing feedback"];
const NAV = [["dash", "Dashboard"], ["jobs", "Job matches"], ["prep", "Interview prep"], ["hist", "History"]];
const verdict = (s) => (s >= 75 ? "Strong resume" : s >= 50 ? "Solid, with gaps" : "Needs work");
const loadHist = () => { try { return JSON.parse(localStorage.getItem("ra_hist") || "[]"); } catch { return []; } };

function Ring({ score, size = 150, label = "out of 100" }) {
  const [v, setV] = useState(0);
  useEffect(() => { const t = setTimeout(() => setV(score), 80); return () => clearTimeout(t); }, [score]);
  const C = 2 * Math.PI * 54;
  return (
    <svg width={size} height={size} viewBox="0 0 140 140" role="img" aria-label={`${score} ${label}`}>
      <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#7c5cff" /><stop offset="1" stopColor="#22d3ee" /></linearGradient></defs>
      <circle cx="70" cy="70" r="54" fill="none" stroke="#222a4a" strokeWidth="11" />
      <circle cx="70" cy="70" r="54" fill="none" stroke="url(#g)" strokeWidth="11" strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C * (1 - v / 100)} transform="rotate(-90 70 70)" style={{ transition: "stroke-dashoffset 1.1s cubic-bezier(.2,.7,.2,1)" }} />
      <text x="70" y="74" textAnchor="middle" fill="#fff" fontSize="38" fontWeight="700" fontFamily="Bricolage Grotesque">{score}</text>
      <text x="70" y="94" textAnchor="middle" fill="#8f98c0" fontSize="11">{label}</text>
    </svg>
  );
}

const Chips = ({ items, kind }) => items?.length ? <div className="chips">{items.map((s) => <span key={s} className={`chip ${kind}`}>{s}</span>)}</div> : <p className="muted">None detected</p>;

function Bar({ label, score, max }) {
  return (<div className="bar"><div className="bar-h"><span>{label}</span><b>{score}<small>/{max}</small></b></div><div className="track"><div className="fill" style={{ width: `${(score / max) * 100}%` }} /></div></div>);
}

function Drop({ file, setFile }) {
  const [over, setOver] = useState(false);
  const ref = useRef();
  return (
    <div className={`drop ${over ? "over" : ""}`} onDragOver={(e) => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)} onDrop={(e) => { e.preventDefault(); setOver(false); setFile(e.dataTransfer.files[0]); }}>
      <input ref={ref} type="file" accept=".pdf,.docx" hidden onChange={(e) => setFile(e.target.files[0])} />
      {file ? (<><b className="fn">{file.name}</b><small className="muted">{(file.size / 1024).toFixed(0)} KB</small><button type="button" className="ghost" onClick={() => setFile(null)}>Remove</button></>)
        : (<><p className="drop-t">Upload your resume</p><p className="muted">Drag and drop, or browse. PDF or DOCX, up to 5 MB</p><button type="button" className="primary sm" onClick={() => ref.current.click()}>Choose file</button></>)}
    </div>
  );
}

function download(r) {
  const t = [`Resume score: ${r.score}/100`, `ATS compatibility: ${r.ats}%`, "", "Top job matches:", ...r.roles.map((x) => `- ${x.title}: ${x.match}% (missing: ${x.missing.join(", ") || "none"})`), "", "Suggestions:", ...r.suggestions.map((s) => "- " + s)].join("\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([t], { type: "text/plain" })); a.download = "resume-report.txt"; a.click();
}

function Jobs({ res, go }) {
  if (!res) return <Empty go={go} />;
  return (
    <div className="grid2">
      {res.roles.map((r) => {
        const q = encodeURIComponent(r.title);
        return (
          <article className="card" key={r.title}>
            <div className="role-h"><h3>{r.title}</h3><Ring score={r.match} size={74} label="match" /></div>
            <p className="lbl">You have</p><Chips items={r.matched} kind="yes" />
            <p className="lbl">To add</p><Chips items={r.missing} kind="no" />
            <div className="links">
              <a href={`https://www.linkedin.com/jobs/search/?keywords=${q}`} target="_blank" rel="noreferrer">LinkedIn</a>
              <a href={`https://www.naukri.com/${r.title.toLowerCase().replace(/[^a-z]+/g, "-")}-jobs`} target="_blank" rel="noreferrer">Naukri</a>
              <a href={`https://www.indeed.com/jobs?q=${q}`} target="_blank" rel="noreferrer">Indeed</a>
            </div>
          </article>
        );
      })}
    </div>
  );
}

const Empty = ({ go }) => (<div className="card empty"><h3>No analysis yet</h3><p className="muted">Upload a resume on the dashboard to see this page.</p><button className="primary sm" onClick={() => go("dash")}>Go to dashboard</button></div>);

export default function App() {
  const [view, setView] = useState("dash");
  const [file, setFile] = useState(null);
  const [jd, setJd] = useState("");
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState(0);
  const [error, setError] = useState("");
  const [res, setRes] = useState(null);
  const [hist, setHist] = useState(loadHist);

  useEffect(() => { if (!loading) return; const t = setInterval(() => setStep((s) => Math.min(s + 1, STEPS.length - 1)), 1800); return () => clearInterval(t); }, [loading]);

  async function submit(e) {
    e.preventDefault();
    if (!file) return setError("Add a PDF or DOCX resume to start.");
    setLoading(true); setStep(0); setError(""); setRes(null);
    const body = new FormData(); body.append("file", file); body.append("job_description", jd);
    try {
      const r = await fetch(`${API}/analyze`, { method: "POST", body });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Analysis failed.");
      setRes(d);
      const h = [{ date: new Date().toLocaleDateString(), name: file.name, score: d.score, top: d.roles[0].title }, ...hist].slice(0, 20);
      setHist(h); try { localStorage.setItem("ra_hist", JSON.stringify(h)); } catch {}
    } catch (err) {
      setError(err.message === "Failed to fetch" ? "Can't reach the server. If it was idle, wait a minute and try again." : err.message);
    } finally { setLoading(false); }
  }

  const avg = hist.length ? Math.round(hist.reduce((a, b) => a + b.score, 0) / hist.length) : "–";
  const ai = res?.ai_feedback;

  return (
    <div className="shell">
      <nav className="side">
        <div className="brand"><span className="logo" />Resume Analyzer</div>
        {NAV.map(([k, n]) => <button key={k} className={view === k ? "on" : ""} onClick={() => setView(k)}>{n}</button>)}
        <p className="privacy muted">Files are read in memory and never stored.</p>
      </nav>

      <main className="main">
        {view === "dash" && (<>
          <h1>Welcome back</h1>
          <p className="muted sub">Analyze your resume, see which roles fit it, and fix what recruiters notice first.</p>
          <div className="stats">
            <div className="card stat"><span>Analyses</span><b>{hist.length}</b></div>
            <div className="card stat"><span>Average score</span><b>{avg}</b></div>
            <div className="card stat"><span>Best-fit role</span><b className="sm">{res ? res.roles[0].title : hist[0]?.top || "–"}</b></div>
          </div>

          <form className="card up" onSubmit={submit}>
            <Drop file={file} setFile={setFile} />
            <div>
              <label htmlFor="jd" className="lbl">Job description <small className="muted">optional, unlocks the match score</small></label>
              <textarea id="jd" rows={5} placeholder="Paste the job posting here" value={jd} onChange={(e) => setJd(e.target.value)} />
              {error && <p className="error" role="alert">{error}</p>}
              <button className="primary" disabled={loading}>{loading ? STEPS[step] + "…" : "Analyze resume"}</button>
            </div>
          </form>

          {res && (<>
            <section className="card top">
              <Ring score={res.score} size={170} />
              <div><h2>{verdict(res.score)}</h2><p className="muted">ATS compatibility: <b className="g">{res.ats}%</b></p>{ai?.summary && <p className="muted">{ai.summary}</p>}
                <div className="row"><button className="primary sm" onClick={() => download(res)}>Download report</button><button className="ghost" onClick={() => setView("jobs")}>See job matches</button></div></div>
              <div className="bars"><Bar label="Structure" {...res.breakdown.structure} /><Bar label="Impact" {...res.breakdown.impact} /><Bar label="Keywords" {...res.breakdown.keywords} /></div>
            </section>

            <div className="grid2">
              <section className="card"><h3>Best-fit roles</h3>
                {res.roles.slice(0, 3).map((r) => (<div className="mini" key={r.title}><span>{r.title}</span><div className="track"><div className="fill" style={{ width: r.match + "%" }} /></div><b>{r.match}%</b></div>))}
                <button className="link" onClick={() => setView("jobs")}>All matches and job links</button></section>
              <section className="card"><h3>Skills found ({res.skills_found.length})</h3><Chips items={res.skills_found} kind="yes" />
                {res.job_match && (<><p className="lbl">Missing for this job ({res.job_match.match_percent}% match)</p><Chips items={res.job_match.missing_skills} kind="no" /></>)}</section>
              <section className="card good"><h3>Strengths</h3><ul>{(ai?.strengths || res.strengths).map((s, i) => <li key={i}>{s}</li>)}</ul></section>
              <section className="card bad"><h3>Weaknesses</h3><ul>{res.weaknesses.map((s, i) => <li key={i}>{s}</li>)}</ul></section>
            </div>

            <section className="card"><h3>Suggestions</h3><ul>{[...(ai?.improvements || []), ...res.suggestions].map((s, i) => <li key={i}>{s}</li>)}</ul></section>

            {res.weak_bullets.length > 0 && (<section className="card"><h3>Bullets to strengthen</h3>
              {res.weak_bullets.map((w, i) => (<article className="proof" key={i}><p><mark>{w.bullet}</mark></p><div className="tags">{w.problems.map((p) => <span key={p}>{p}</span>)}</div></article>))}</section>)}

            {ai?.rewrites?.length > 0 && (<section className="card"><h3>Suggested rewrites</h3>
              {ai.rewrites.map((w, i) => (<article className="rewrite" key={i}><p className="old">{w.original}</p><p>{w.improved}</p></article>))}</section>)}
          </>)}
        </>)}

        {view === "jobs" && (<><h1>Job matches</h1><p className="muted sub">Roles ranked by how many of their core skills your resume shows. Use the links to search live openings.</p><Jobs res={res} go={setView} /></>)}

        {view === "prep" && (<><h1>Interview prep</h1><p className="muted sub">Questions built from the skills on your resume.</p>
          {res ? <section className="card"><ol className="qs">{res.interview.map((q, i) => <li key={i}>{q}</li>)}</ol></section> : <Empty go={setView} />}</>)}

        {view === "hist" && (<><h1>History</h1><p className="muted sub">Saved in this browser only.</p>
          {hist.length ? <section className="card">{hist.map((h, i) => (<div className="hrow" key={i}><span>{h.date}</span><b className="fn">{h.name}</b><span className="muted">{h.top}</span><b className="g">{h.score}</b></div>))}
            <button className="ghost" onClick={() => { setHist([]); try { localStorage.removeItem("ra_hist"); } catch {} }}>Clear history</button></section>
            : <div className="card empty"><h3>Nothing here yet</h3><p className="muted">Your analyses will appear here.</p></div>}</>)}
      </main>
    </div>
  );
}
