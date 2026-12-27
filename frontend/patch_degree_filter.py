p = "src/App.jsx"
s = open(p, encoding="utf-8").read()

if "degOnly" in s:
    print("already done: degree filter is in App.jsx")
    raise SystemExit

edits = [
    (
        "state",
        "[min, setMin] = useState(0),",
        "[min, setMin] = useState(0), [degOnly, setDegOnly] = useState(false),",
    ),
    (
        "filter",
        "shown = jobs.filter(j => j.score >= min),",
        "shown = jobs.filter(j => j.score >= min && (!degOnly || j.edu_required)), degCount = jobs.filter(j => j.edu_required).length,",
    ),
    (
        "checkbox",
        "onChange={e => setMin(+e.target.value)} /></label>",
        "onChange={e => setMin(+e.target.value)} /></label>\n"
        "        <label className=\"flt\"><input type=\"checkbox\" checked={degOnly} onChange={e => setDegOnly(e.target.checked)} /> "
        "Show only jobs that state a degree ({degCount} of {jobs.length}) · Your degree: {p.education || 'not detected'}</label>",
    ),
]

ok = True
for name, old, new in edits:
    if s.count(old) == 1:
        s = s.replace(old, new, 1)
        print("patched:", name)
    else:
        print("NOT FOUND:", name, "(found %d times)" % s.count(old))
        ok = False

if ok:
    open(p, "w", encoding="utf-8").write(s)
    print("saved. Refresh the website with Ctrl + Shift + R.")
else:
    print("Nothing was saved, because one change failed. Tell me which one.")
