"""Run inside the frontend folder:  python3 patch_education_line.py
1) Every opened job shows an Education line.  2) 'Fresher friendly' is replaced by 'Experience not stated'."""
p = "src/App.jsx"
s = open(p).read()
NEW = ('{j.breakdown.education != null && <Bar label="Education" v={j.breakdown.education} />}\n'
       '      <p className="hint">Education: {j.edu_required ? "asks for " + j.edu_required + (p.education ? " · your resume: " + p.education : "") : "not stated in this listing"}</p>')
OLD_EDU = '{j.edu_required && <p className="hint">Asks for: {j.edu_required}{p.education ? " · Your resume: " + p.education : ""}</p>}'
PLAIN = '<Bar label="Meaning" v={j.breakdown.semantic} />\n      <p>{j.description}</p>'
if 'not stated in this listing' in s:
    print("education line: already done")
elif OLD_EDU in s:
    a = s.index('{j.breakdown.education != null')
    b = s.index(OLD_EDU) + len(OLD_EDU)
    s = s[:a] + NEW + s[b:]
    print("education line: patched")
elif PLAIN in s:
    s = s.replace(PLAIN, '<Bar label="Meaning" v={j.breakdown.semantic} />\n      ' + NEW + '\n      <p>{j.description}</p>', 1)
    print("education line: added")
else:
    print("education line: NOT FOUND")
if "'Fresher friendly'" in s:
    s = s.replace("'Fresher friendly'", "'Experience not stated'")
    print("label: patched")
else:
    print("label: already done or not found")
open(p, "w").write(s)
