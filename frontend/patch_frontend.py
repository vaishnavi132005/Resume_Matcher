"""Run this inside the frontend folder:  python3 patch_frontend.py
It adds Education to the website. It contains no keys and changes only src/App.jsx."""
p = "src/App.jsx"
s = open(p).read()
patches = [
    ("Education bar in each job",
     '<Bar label="Meaning" v={j.breakdown.semantic} />\n      <p>{j.description}</p>',
     '<Bar label="Meaning" v={j.breakdown.semantic} />\n      {j.breakdown.education != null && <Bar label="Education" v={j.breakdown.education} />}\n      {j.edu_required && <p className="hint">Asks for: {j.edu_required}{p.education ? " · Your resume: " + p.education : ""}</p>}\n      <p>{j.description}</p>'),
    ("Education in your profile",
     '<b>Your skills</b><Chips a={p.skills} c="ok" /></div>',
     '<b>Your skills</b><Chips a={p.skills} c="ok" /><p className="hint">Education: {p.education || "not detected"}</p></div>'),
    ("Education row in Compare",
     "['To learn', j => j.missing.join(', ') || 'Nothing']]",
     "['Education asked', j => j.edu_required || 'Not stated'], ['To learn', j => j.missing.join(', ') || 'Nothing']]"),
    ("Searched-for roles line",
     "{data.source === 'live' ? 'Live job listings' : 'Demo job listings'}</p>",
     "{data.source === 'live' ? 'Live job listings' : 'Demo job listings'}{data.searched && data.searched.length > 0 && ' · Searched for: ' + data.searched.join(', ')}</p>"),
]
for name, a, b in patches:
    if b in s:
        print("already done:", name)
    elif a in s:
        s = s.replace(a, b, 1)
        print("patched:", name)
    else:
        print("NOT FOUND:", name)
open(p, "w").write(s)
