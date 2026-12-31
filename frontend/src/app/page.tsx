"use client";
import { useState } from "react";

type Repo = { id: number; full_name: string; html_url: string; description?: string; language?: string; stargazers_count: number; forks_count: number; license?: { spdx_id?: string }; pushed_at?: string; ossf_t1?: { score: number; dimensions: Record<string, number>; warnings: string[] }; ossf_t2?: { score: number; readme_available: boolean; required_mentions: string[]; warnings: string[] } };
const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
export default function Home() {
  const [query,setQuery] = useState("Find an actively maintained Python web scraping framework with JavaScript rendering and self-hosting");
  const [mode,setMode] = useState("project");
  const [loading,setLoading] = useState(false);
  const [error,setError] = useState("");
  const [results,setResults] = useState<Repo[]>([]);
  const [selected,setSelected] = useState<string[]>([]);
  const [stats,setStats] = useState<{total_discovered:number;t1_analysed:number;t2_analysed:number}|null>(null);
  async function search() {
    setLoading(true); setError(""); setResults([]); setSelected([]);
    try {
      const response = await fetch(`${API}/api/v1/search`, { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({query,mode,result_limit:20,manual_shortlist_limit:10,analysis_depth:"balanced"}) });
      if (!response.ok) throw new Error(`Search failed (${response.status}): ${await response.text()}`);
      const data = await response.json(); setResults(data.results || []); setStats(data);
    } catch(e) { setError(e instanceof Error ? e.message : "Unexpected search error"); }
    finally { setLoading(false); }
  }
  function toggle(name:string) { setSelected(old => old.includes(name) ? old.filter(x=>x!==name) : old.length<10 ? [...old,name] : old); }
  return <main className="shell">
    <header className="top"><div className="brand"><span className="mark">OS</span><div><strong>OpenSource Solution Finder</strong><small>Repository intelligence · Project discovery · Solution design</small></div></div><span className="status">PUBLIC GITHUB</span></header>
    <section className="hero"><p className="eyebrow">OPEN-SOURCE TECHNOLOGY INTELLIGENCE</p><h1>Find the right building blocks.<br/><em>Build better solutions.</em></h1><p className="sub">Describe the problem. We search public repositories, assess fit and project health, then surface up to ten candidates for your review.</p></section>
    <section className="search panel"><div className="mode"><button className={mode==="project"?"active":""} onClick={()=>setMode("project")}>Project discovery</button><button className={mode==="solution"?"active":""} onClick={()=>setMode("solution")}>Solution discovery</button></div><label htmlFor="query">What are you trying to build or solve?</label><textarea id="query" value={query} onChange={e=>setQuery(e.target.value)} rows={4}/><div className="searchFoot"><span>Searches public GitHub repositories only</span><button className="primary" disabled={loading || query.trim().length<5} onClick={search}>{loading?"Searching…":"Discover projects →"}</button></div></section>
    {error && <section className="error">{error}</section>}
    {stats && <section className="metrics"><div><strong>{stats.total_discovered}</strong><span>discovered</span></div><div><strong>{stats.t1_analysed}</strong><span>T1 screened</span></div><div><strong>{stats.t2_analysed}</strong><span>T2 analysed</span></div><div><strong>{results.length}</strong><span>shortlisted (max 10)</span></div></section>}
    {results.length>0 && <section className="results"><div className="resultHead"><div><p className="eyebrow">AUTOMATED SHORTLIST</p><h2>Projects worth a closer look</h2></div><div className="selection">{selected.length}/10 selected</div></div><div className="cards">{results.map((repo,i)=><article className="repo panel" key={repo.id}><div className="repoTop"><span className="rank">{String(i+1).padStart(2,"0")}</span><label className="pick"><input type="checkbox" checked={selected.includes(repo.full_name)} onChange={()=>toggle(repo.full_name)}/> Select</label></div><a className="repoName" href={repo.html_url} target="_blank" rel="noreferrer">{repo.full_name} ↗</a><p className="desc">{repo.description || "No repository description provided."}</p><div className="chips"><span>{repo.language || "Language unknown"}</span><span>{repo.license?.spdx_id || "License unknown"}</span><span>★ {repo.stargazers_count.toLocaleString()}</span><span>⑂ {repo.forks_count.toLocaleString()}</span></div><div className="scoreLine"><div><small>Functional & maturity signal</small><strong>{Math.round(repo.ossf_t2?.score ?? repo.ossf_t1?.score ?? 0)}<small>/100</small></strong></div><div><small>Maintenance</small><strong>{Math.round(repo.ossf_t1?.dimensions?.maintenance ?? 0)}<small>/100</small></strong></div><div><small>T2 README</small><strong>{repo.ossf_t2?.readme_available?"Found":"Missing"}</strong></div></div><p className="note">Preliminary screening score. README mentions are not proof of an implemented feature.</p></article>)}</div><div className="selectionBar"><span>{selected.length} selected for T3 deep analysis</span><button disabled={!selected.length} onClick={async()=>{const response=await fetch(`${API}/api/v1/selection`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({repository_full_names:selected})});const data=await response.json();alert(`${data.count} projects selected. T3 analysis is the next step.`)}}>Confirm selection →</button></div></section>}
    {!results.length&&!loading&&!stats && <section className="how"><div><span>01</span><strong>T1 · Screen all</strong><p>Metadata and README-level signals across discovered candidates.</p></div><div><span>02</span><strong>T2 · Refine the best</strong><p>Deeper documentation and capability checks on an internal candidate pool.</p></div><div><span>03</span><strong>Review up to ten</strong><p>Only the final ten are presented for manual selection.</p></div><div><span>04</span><strong>T3 · Deep inspect</strong><p>Static source, manifests, tests and architecture signals for selected projects.</p></div></section>}
    <footer><span>OpenSource Solution Finder · v0.1.0</span><span>Evidence first. No arbitrary repository code execution.</span></footer>
  </main>;
}