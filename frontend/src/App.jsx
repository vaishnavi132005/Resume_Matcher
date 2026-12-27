import { useEffect, useMemo, useRef, useState } from 'react'
import './styles.css'
import { STAGES, DAY, fmt, roadmap, coverNote, tips, questions } from './helpers.js'

const MARQUEE = ['Python','React','SQL','Machine Learning','FastAPI','Docker','AWS','NLP','TensorFlow','Power BI','JavaScript','Git']
const tier = s => s >= 75 ? ['Excellent', 'ex'] : s >= 60 ? ['Very good', 'vg'] : s >= 45 ? ['Good', 'gd'] : ['Stretch', 'st']

function useReveal(dep) {
  useEffect(() => {
    const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && e.target.classList.add('in')), { threshold: 0.12 })
    document.querySelectorAll('.rv:not(.in)').forEach(n => io.observe(n))
    return () => io.disconnect()
  }, [dep])
}

function Ring({ v, size = 96, w = 9 }) {
  const r = (size - w) / 2, c = 2 * Math.PI * r
  const [o, setO] = useState(c)
  useEffect(() => { const t = setTimeout(() => setO(c * (1 - v / 100)), 120); return () => clearTimeout(t) }, [v, c])
  return (
    <div className="ring" style={{ width: size, height: size }}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} className="rb" strokeWidth={w} />
        <circle cx={size / 2} cy={size / 2} r={r} className="rf" strokeWidth={w} strokeDasharray={c} strokeDashoffset={o} />
      </svg>
      <b style={{ fontSize: size / 4.2 }}>{Math.round(v)}%</b>
    </div>
  )
}

function Tilt({ children, className = '' }) {
  const r = useRef()
  const mv = e => {
    const b = r.current.getBoundingClientRect()
    const x = (e.clientX - b.left) / b.width - 0.5, y = (e.clientY - b.top) / b.height - 0.5
    r.current.style.transform = `perspective(900px) rotateY(${x * 5}deg) rotateX(${-y * 5}deg)`
  }
  return <div ref={r} className={'tilt ' + className} onMouseMove={mv} onMouseLeave={() => (r.current.style.transform = '')}>{children}</div>
}

const Chips = ({ a, c = '', n = 99 }) => (
  <div className="chips">{a.slice(0, n).map(s => <span key={s} className={'chip ' + c}>{s}</span>)}{a.length > n && <span className="chip">+{a.length - n}</span>}</div>
)

function Bar({ label, v, bad }) {
  const [w, setW] = useState(0)
  useEffect(() => { const t = setTimeout(() => setW(v), 150); return () => clearTimeout(t) }, [v])
  return <div className="bar"><span>{label}</span><div className="tr"><div className={'fl ' + (bad ? 'no' : '')} style={{ width: w + '%' }} /></div><b>{Math.round(v)}%</b></div>
}

function Nav() {
  return (
    <header className="nav">
      <a href="#top" className="logo"><i>R</i>ResumeMatch</a>
      <nav><a href="#how">How it works</a><a href="#try">Try it</a></nav>
      <a href="#try" className="btn sm">Upload resume</a>
    </header>
  )
}

function Hero() {
  return (
    <section className="hero" id="top">
      <div className="aurora"><span /><span /><span /></div>
      <div className="hero-t">
        <p className="eyebrow">Smart job matching</p>
        <h1>Your resume, <em>matched</em> to jobs that actually fit.</h1>
        <p className="lead">Upload once. See ranked roles, the skills you already have, the gaps to close, and your next step for every job.</p>
        <div className="row"><a href="#try" className="btn">Find my matches</a><a href="#how" className="btn ghost">See how it works</a></div>
      </div>
      <Tilt className="demo glass">
        <span className="tag">Example result</span>
        <div className="demo-top"><Ring v={92} size={120} w={11} /><div><h3>Machine Learning Intern</h3><p>AI Innovations · Remote</p></div></div>
        <Bar label="Skills" v={88} /><Bar label="Experience" v={100} /><Bar label="Meaning" v={90} />
        <Chips a={['Python', 'NLP', 'Pandas']} c="ok" /><Chips a={['TensorFlow']} c="no" />
      </Tilt>
    </section>
  )
}

function Marquee() {
  const row = [...MARQUEE, ...MARQUEE]
  return <div className="mq" aria-hidden="true"><div>{row.map((s, i) => <span key={i}>{s}</span>)}</div></div>
}

function How() {
  const steps = [
    ['01', 'Upload', 'Drop in a PDF or DOCX resume. Nothing is stored after analysis.'],
    ['02', 'Understand', 'We find your skills and estimate your experience.'],
    ['03', 'Match', 'Every job gets a score from meaning, skills and experience.'],
    ['04', 'Act', 'Save jobs, track each application, and learn the skills you are missing.']
  ]
  return (
    <section className="sec" id="how">
      <h2 className="rv">From resume to next step in <em>four moves</em></h2>
      <div className="steps">{steps.map(([n, t, d], i) => (
        <div key={n} className="glass step rv" style={{ transitionDelay: i * 90 + 'ms' }}><span>{n}</span><h3>{t}</h3><p>{d}</p></div>
      ))}</div>
    </section>
  )
}

function Upload({ onData }) {
  const [file, setFile] = useState(null), [loc, setLoc] = useState('Pune'), [busy, setBusy] = useState(false), [err, setErr] = useState(''), [over, setOver] = useState(false)
  const input = useRef()
  const pick = f => {
    setErr('')
    if (!f) return
    if (!/\.(pdf|docx)$/i.test(f.name)) return setErr('Please upload a PDF or DOCX resume.')
    setFile(f)
  }
  const go = async () => {
    setBusy(true); setErr('')
    const fd = new FormData(); fd.append('file', file); fd.append('location', loc)
    try {
      const r = await fetch('/analyze', { method: 'POST', body: fd })
      const d = await r.json().catch(() => ({}))
      if (!r.ok) throw new Error(d.detail || 'Something went wrong. Try again.')
      onData(d, file)
    } catch (e) {
      setErr(e.message === 'Failed to fetch' ? 'Cannot reach the backend. Make sure it is running on port 8000.' : e.message)
    }
    setBusy(false)
  }
  return (
    <div className={'glass drop' + (over ? ' over' : '')} tabIndex={0} role="button"
      onClick={() => input.current.click()} onKeyDown={e => e.key === 'Enter' && input.current.click()}
      onDragOver={e => { e.preventDefault(); setOver(true) }} onDragLeave={() => setOver(false)}
      onDrop={e => { e.preventDefault(); setOver(false); pick(e.dataTransfer.files[0]) }}>
      <input ref={input} type="file" accept=".pdf,.docx" hidden onChange={e => pick(e.target.files[0])} />
      {busy ? <><div className="spin" /><h3>Reading your resume…</h3><p>The first run can take a minute.</p></> : <>
        <div className="up">↑</div>
        <h3>{file ? file.name : 'Drop your resume here'}</h3>
        <p>{file ? 'Ready to analyse' : 'or click to choose a file (PDF or DOCX, max 5 MB)'}</p>
        {file && <div className="locrow" onClick={e => e.stopPropagation()}><input className="loc" value={loc} onChange={e => setLoc(e.target.value)} placeholder="City, e.g. Pune" aria-label="Job location" /><button className="btn" onClick={go}>Find my matches</button></div>}
      </>}
      {err && <div className="err" role="alert">{err}</div>}
    </div>
  )
}

function Results({ data, file, reset }) {
  const [tab, setTab] = useState('matches'), [min, setMin] = useState(0), [degOnly, setDegOnly] = useState(false), [open, setOpen] = useState(null)
  const [cmp, setCmp] = useState([]), [showCmp, setShowCmp] = useState(false), [pending, setPending] = useState(null), [ask, setAsk] = useState(null)
  const [tr, setTr] = useState(() => { try { return JSON.parse(localStorage.getItem('track') || '{}') } catch { return {} } })
  const save = n => { setTr(n); try { localStorage.setItem('track', JSON.stringify(n)) } catch {} }
  const put = (id, s) => { const c = tr[id] || { dates: {} }; save({ ...tr, [id]: { ...c, stage: s, dates: { ...c.dates, ...(s && !(c.dates || {})[s] ? { [s]: Date.now() } : {}) } } }) }
  const stage = id => (tr[id] || {}).stage
  const toggle = (id, s) => put(id, stage(id) === s ? undefined : s)
  const setNote = (id, v) => save({ ...tr, [id]: { dates: {}, ...(tr[id] || {}), note: v } })
  const dateOf = (id, s) => fmt(((tr[id] || {}).dates || {})[s])
  const due = id => stage(id) === 'Applied' && Date.now() - (tr[id].dates.Applied || Date.now()) > 7 * DAY
  const togCmp = id => setCmp(c => (c.includes(id) ? c.filter(x => x !== id) : [...c, id].slice(-2)))

  useEffect(() => {
    if (!pending) return
    const h = () => { if (document.visibilityState === 'visible') { setAsk(pending); setPending(null) } }
    document.addEventListener('visibilitychange', h)
    return () => document.removeEventListener('visibilitychange', h)
  }, [pending])

  const jobs = data.jobs, shown = jobs.filter(j => j.score >= min && (!degOnly || j.edu_required)), degCount = jobs.filter(j => j.edu_required).length, top = jobs[0], p = data.profile
  const tracked = jobs.filter(j => stage(j.id)), followUps = jobs.filter(j => due(j.id)).length
  const gaps = useMemo(() => {
    const m = {}; jobs.filter(j => j.score >= 40).forEach(j => j.missing.forEach(s => (m[s] = (m[s] || 0) + 1)))
    return Object.entries(m).sort((a, b) => b[1] - a[1]).slice(0, 10)
  }, [jobs])
  const csv = only => {
    const L = only ? tracked : jobs
    const rows = [['Rank', 'Title', 'Company', 'Location', 'Score', 'Stage', 'Saved on', 'Applied on', 'Interview on', 'Offer on', 'Notes', 'Matched', 'Missing'],
      ...L.map(j => [jobs.indexOf(j) + 1, j.title, j.company, j.location, j.score, stage(j.id) || '', dateOf(j.id, 'Saved'), dateOf(j.id, 'Applied'), dateOf(j.id, 'Interview'), dateOf(j.id, 'Offer'), (tr[j.id] || {}).note || '', j.matched.join('; '), j.missing.join('; ')])]
    const t = rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(',')).join('\n')
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([t], { type: 'text/csv' })); a.download = only ? 'my-applications.csv' : 'job-matches.csv'; a.click()
  }
  const stat = (v, l) => <div className="glass stat"><b>{v}</b><span>{l}</span></div>
  const cj = cmp.map(id => jobs.find(j => j.id === id)).filter(Boolean)
  const CR = [['Overall match', j => Math.round(j.score) + '%'], ['Skills', j => Math.round(j.breakdown.skills) + '%'], ['Experience', j => Math.round(j.breakdown.experience) + '%'], ['Meaning', j => Math.round(j.breakdown.semantic) + '%'], ['Location', j => j.location || 'Not listed'], ['Experience asked', j => (j.min_years ? j.min_years + '+ years' : 'Not stated')], ['You have', j => j.matched.join(', ') || 'None'], ['Education asked', j => j.edu_required || 'Not stated'], ['To learn', j => j.missing.join(', ') || 'Nothing']]
  const askJob = ask && jobs.find(j => j.id === ask)

  const detail = j => (
    <div className="more">
      <Bar label="Skills" v={j.breakdown.skills} /><Bar label="Experience" v={j.breakdown.experience} /><Bar label="Meaning" v={j.breakdown.semantic} />
      {j.breakdown.education != null
        ? <><Bar label="Education" v={j.breakdown.education} /><p className="hint">Asks for {j.edu_required} · your resume: {p.education}</p></>
        : <div className="bar"><span>Education</span><span>{j.edu_required ? 'Asks for ' + j.edu_required + ' (your degree was not detected)' : 'Not stated in this listing, so not scored'}</span><b /></div>}
      <p>{j.description}</p>
      {j.missing.length > 0 && <><b>To learn</b><Chips a={j.missing} c="no" /></>}
      <details className="sec"><summary>Cover note draft</summary>
        <textarea className="ta" rows={9} defaultValue={coverNote(j, p)} />
        <p className="hint">Edit this before sending, and remove anything that is not true for you.</p>
        <button className="btn ghost sm" onClick={e => navigator.clipboard && navigator.clipboard.writeText(e.currentTarget.parentNode.querySelector('textarea').value)}>Copy</button>
      </details>
      <details className="sec"><summary>Resume tips</summary><ul>{tips(j, p).map((t, i) => <li key={i}>{t}</li>)}</ul></details>
      <details className="sec"><summary>Learning roadmap</summary>
        {roadmap(j).length ? roadmap(j).map(r => <div key={r.skill}><b>{r.skill}</b><ol>{r.steps.map((s, i) => <li key={i}>{s}</li>)}</ol></div>) : <p className="hint">No missing skills found for this job.</p>}
      </details>
      <details className="sec"><summary>Interview questions</summary><ul>{questions(j).map((q, i) => <li key={i}>{q}</li>)}</ul></details>
      <details className="sec"><summary>My notes</summary>
        <textarea className="ta" rows={4} placeholder="Recruiter name, interview date, salary talk…" value={(tr[j.id] || {}).note || ''} onChange={e => setNote(j.id, e.target.value)} />
      </details>
    </div>
  )

  return (
    <div className="res">
      <div className="res-top"><div><h2>Your results</h2><p>{file.name} · {data.source === 'live' ? 'Live job listings' : 'Demo job listings'}{data.searched && data.searched.length > 0 && ' · Searched for: ' + data.searched.join(', ')}</p></div>
        <div className="row"><button className="btn ghost sm" onClick={() => csv(false)}>Download report</button><button className="btn ghost sm" onClick={() => csv(true)}>Export my applications</button><button className="btn sm" onClick={reset}>New resume</button></div></div>
      <div className="stats">
        {stat(p.skills.length, 'Skills found')}{stat(Math.round(top.score) + '%', 'Best match')}
        {stat(tracked.length, 'Jobs tracked')}{stat(followUps, 'Follow-ups due')}
      </div>
      <Tilt className="glass best">
        <Ring v={top.score} size={150} w={13} />
        <div><span className="tag">Best match</span><h3>{top.title}</h3><p>{top.company} · {top.location}</p>
          <Chips a={top.matched} c="ok" />{top.missing.length > 0 && <p className="hint">To learn: {top.missing.join(', ')}</p>}</div>
      </Tilt>
      <div className="glass prof"><b>Your skills</b><Chips a={p.skills} c="ok" /><p className="hint">Education: {p.education || "not detected"}</p></div>
      <div className="tabs">{[['matches', 'Matches'], ['pipeline', 'Pipeline'], ['gaps', 'Skill gaps']].map(([k, l]) =>
        <button key={k} className={tab === k ? 'on' : ''} onClick={() => setTab(k)}>{l}</button>)}</div>

      {tab === 'matches' && <>
        <label className="flt">Minimum match: {min}%<input type="range" min="0" max="90" step="5" value={min} onChange={e => setMin(+e.target.value)} /></label>
        <label className="flt flt-check"><input type="checkbox" checked={degOnly} onChange={e => setDegOnly(e.target.checked)} /> Show only jobs that state a degree ({degCount} of {jobs.length}) · Your degree: {p.education || 'not detected'}</label>
        {shown.length === 0 && <p className="empty">No jobs at this level. Lower the minimum match.</p>}
        {shown.map(j => (
          <div key={j.id} className="glass job">
            <div className="job-h" onClick={() => setOpen(open === j.id ? null : j.id)}>
              <Ring v={j.score} size={64} w={7} />
              <div className="grow"><h4>{j.title}</h4><p>{j.company} · {j.location} · {j.min_years ? j.min_years + '+ yrs' : 'Experience not stated'}</p>
                <Chips a={j.matched} c="ok" n={4} /></div>
              <div className="tags"><span className={'tag ' + tier(j.score)[1]}>{tier(j.score)[0]}</span>{due(j.id) && <span className="tag gd">Follow up?</span>}</div>
            </div>
            <div className="stages">
              {STAGES.map(s => <button key={s} className={stage(j.id) === s ? 'on' : ''} onClick={() => toggle(j.id, s)}>{s}{stage(j.id) === s && dateOf(j.id, s) ? ' · ' + dateOf(j.id, s) : ''}</button>)}
              <label className="cmpb"><input type="checkbox" checked={cmp.includes(j.id)} onChange={() => togCmp(j.id)} /> Compare</label>
              {j.url && <a className="btn sm apply" href={j.url} target="_blank" rel="noreferrer" onClick={() => setPending(j.id)}>Apply ↗</a>}
            </div>
            {open === j.id && detail(j)}
          </div>
        ))}
      </>}

      {tab === 'pipeline' && <div className="board">{STAGES.map(s => {
        const L = jobs.filter(j => stage(j.id) === s)
        return (
          <div key={s} className="glass col"><h4>{s} <span>{L.length}</span></h4>
            {L.map(j => <div key={j.id} className="kc"><b>{j.title}</b><p>{j.company}</p>
              {dateOf(j.id, s) && <p>{s} on {dateOf(j.id, s)}</p>}
              {due(j.id) && <span className="tag gd">Follow up?</span>}
              {(tr[j.id] || {}).note && <p className="nt">{tr[j.id].note.slice(0, 50)}</p>}
              <span>{Math.round(j.score)}%</span></div>)}
            {!L.length && <p className="empty">Nothing yet</p>}
          </div>)
      })}</div>}

      {tab === 'gaps' && <div className="glass gaps"><h3>Skills worth learning next</h3>
        {gaps.length ? gaps.map(([s, c]) => <Bar key={s} label={s} v={(c / gaps[0][1]) * 100} />) : <p className="empty">No gaps found.</p>}
        <p className="hint">Counted across jobs you match at 40% or more.</p></div>}

      {cmp.length > 0 && <div className="cmpbar glass"><span>{cmp.length} selected</span>
        {cmp.length === 2 ? <button className="btn sm" onClick={() => setShowCmp(true)}>Compare</button> : <span className="hint">Pick one more job</span>}
        <button className="btn ghost sm" onClick={() => setCmp([])}>Clear</button></div>}

      {showCmp && cj.length === 2 && <div className="modal" onClick={() => setShowCmp(false)}>
        <div className="glass mbox wide" role="dialog" onClick={e => e.stopPropagation()}>
          <h3>Compare jobs</h3>
          <table className="cmp"><thead><tr><th />{cj.map(j => <th key={j.id}>{j.title}<small>{j.company}</small></th>)}</tr></thead>
            <tbody>{CR.map(([l, f]) => <tr key={l}><td>{l}</td>{cj.map(j => <td key={j.id}>{f(j)}</td>)}</tr>)}</tbody></table>
          <div className="row"><button className="btn sm" onClick={() => setShowCmp(false)}>Close</button></div>
        </div></div>}

      {askJob && <div className="modal"><div className="glass mbox" role="dialog">
        <h3>Did you apply?</h3><p>{askJob.title} at {askJob.company}</p>
        <div className="row"><button className="btn sm" onClick={() => { put(askJob.id, 'Applied'); setAsk(null) }}>Yes, I applied</button>
          <button className="btn ghost sm" onClick={() => setAsk(null)}>Not yet</button></div></div></div>}
    </div>
  )
}

export default function App() {
  const [res, setRes] = useState(null)
  useReveal(res)
  return (
    <>
      <Nav /><Hero /><Marquee /><How />
      <section className="sec" id="try">
        <h2 className="rv">Try it with <em>your resume</em></h2>
        {res ? <Results data={res.data} file={res.file} reset={() => setRes(null)} /> : <Upload onData={(data, file) => setRes({ data, file })} />}
      </section>
      <footer>ResumeMatch · Demo job listings for practice. Scores are a guide, not a hiring decision.</footer>
      <svg width="0" height="0" style={{ position: 'absolute' }}><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#a78bfa" /><stop offset="1" stopColor="#38bdf8" /></linearGradient></defs></svg>
    </>
  )
}
