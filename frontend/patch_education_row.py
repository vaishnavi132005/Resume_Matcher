"""Run inside the frontend folder:  python3 patch_education_row.py
Adds an always-visible Education row to every opened job."""
p = "src/App.jsx"
s = open(p).read()
NEW = ('{j.breakdown.education != null\n'
       '        ? <><Bar label="Education" v={j.breakdown.education} /><p className="hint">Asks for {j.edu_required} · your resume: {p.education}</p></>\n'
       "        : <div className=\"bar\"><span>Education</span><span>{j.edu_required ? 'Asks for ' + j.edu_required + ' (your degree was not detected)' : 'Not stated in this listing, so not scored'}</span><b /></div>}")
END1 = 'not stated in this listing"}</p>'
END2 = '{j.edu_required && <p className="hint">Asks for: {j.edu_required}{p.education ? " · Your resume: " + p.education : ""}</p>}'
PLAIN = '<Bar label="Meaning" v={j.breakdown.semantic} />\n      <p>{j.description}</p>'
if "Not stated in this listing, so not scored" in s:
    print("already done")
elif "{j.breakdown.education != null" in s:
    a = s.index("{j.breakdown.education != null")
    if END1 in s[a:]:
        b = s.index(END1, a) + len(END1)
    elif END2 in s[a:]:
        b = s.index(END2, a) + len(END2)
    else:
        b = None
    if b is None:
        print("NOT FOUND: tell me and I will check the file")
    else:
        s = s[:a] + NEW + s[b:]
        open(p, "w").write(s)
        print("patched: education row")
elif PLAIN in s:
    s = s.replace(PLAIN, '<Bar label="Meaning" v={j.breakdown.semantic} />\n      ' + NEW + '\n      <p>{j.description}</p>', 1)
    open(p, "w").write(s)
    print("patched: education row added")
else:
    print("NOT FOUND: tell me and I will check the file")
