export const STAGES = ['Saved', 'Applied', 'Interview', 'Offer', 'Rejected']
export const DAY = 864e5
export const fmt = t => (t ? new Date(t).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }) : '')
const list = a => (a.length > 1 ? a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1] : a[0] || '')

const LEARN = {
  Python: ['Basics: variables, loops, functions', 'Lists, dictionaries and modules', 'Build a small script or project'],
  Java: ['Syntax and object-oriented basics', 'Collections and exceptions', 'Build a small console app'],
  JavaScript: ['Core syntax and the DOM', 'Async code: promises and fetch', 'Build an interactive web page'],
  'C++': ['Syntax, pointers and memory', 'Classes and the STL', 'Solve problems on a coding site'],
  SQL: ['SELECT, WHERE and ORDER BY', 'JOINs and GROUP BY', 'Design a small database'],
  'Machine Learning': ['Python, NumPy and pandas first', 'Regression and classification with scikit-learn', 'Evaluate models and finish one project'],
  'Deep Learning': ['Neural network basics', 'Train a model in PyTorch or TensorFlow', 'Build an image or text project'],
  NLP: ['Text cleaning and tokenizing', 'Embeddings and classification', 'Build a small text project'],
  TensorFlow: ['Tensors and Keras basics', 'Train and save a model', 'Build one small project'],
  PyTorch: ['Tensors and autograd', 'Write a training loop', 'Build one small project'],
  Pandas: ['Series and DataFrames', 'Cleaning and grouping data', 'Analyse a real dataset'],
  NumPy: ['Arrays and indexing', 'Vector maths and broadcasting', 'Use it inside a small project'],
  'Data Analysis': ['Excel or pandas basics', 'Statistics and summaries', 'Write up one analysis'],
  'Power BI': ['Import and model data', 'Build charts and a dashboard', 'Publish one report'],
  Excel: ['Formulas and lookups', 'Pivot tables', 'Build a small dashboard'],
  Tableau: ['Connect data and build charts', 'Dashboards and filters', 'Publish one dashboard'],
  React: ['JavaScript and JSX basics', 'State, props and hooks', 'Build a small app'],
  HTML: ['Page structure and semantic tags', 'Forms and links', 'Build a simple page'],
  CSS: ['Selectors and the box model', 'Flexbox and grid', 'Make a page responsive'],
  FastAPI: ['Python and REST basics', 'Routes and validation', 'Build a small API'],
  Flask: ['Routes and templates', 'Forms and databases', 'Build a small web app'],
  Django: ['Models, views and templates', 'Forms and authentication', 'Build a small site'],
  'REST API': ['HTTP methods and status codes', 'Design endpoints and JSON', 'Build and test one API'],
  Docker: ['Images and containers', 'Write a Dockerfile', 'Containerise one project'],
  AWS: ['Core services: EC2, S3, IAM', 'Deploy a simple app', 'Learn about cost and security'],
  Git: ['Commit, branch and merge', 'Pull requests on GitHub', 'Resolve a merge conflict'],
  Linux: ['Navigating the terminal', 'Permissions and processes', 'Write a shell script'],
  MongoDB: ['Documents and collections', 'Queries and indexes', 'Connect it to an app'],
  'Data Visualization': ['Chart types and when to use them', 'Matplotlib or Seaborn basics', 'Tell a story with one dataset']
}

export const roadmap = j => j.missing.slice(0, 4).map(s => ({ skill: s, steps: LEARN[s] || ['Read the official documentation', 'Follow a beginner tutorial', 'Build one small project with it'] }))

export function coverNote(j, p) {
  const m = j.matched.slice(0, 4), x = j.missing.slice(0, 2)
  const L = [`Dear Hiring Team at ${j.company},`, '', `I am writing to apply for the ${j.title} role${j.location ? ' in ' + j.location : ''}.`]
  L.push(m.length ? `My resume shows work with ${list(m)}, which matches what your posting asks for.` : 'I have been building a solid foundation in software and data skills.')
  if (p.years >= 1) L.push(`I have about ${p.years} years of experience.`)
  if (x.length) L.push(`I am keen to develop my skills in ${list(x)}.`)
  L.push('Please find my resume attached. I would welcome the chance to discuss how I can contribute.', '', 'Thank you for your time.', '[Your name]')
  return L.join('\n')
}

export function tips(j, p) {
  const t = []
  if (j.matched.length) t.push(`Put ${list(j.matched)} near the top of your skills section, because this job asks for it.`)
  if (j.missing.length) t.push(`If you have genuinely used ${list(j.missing.slice(0, 3))}, add it with one project or task that shows it. If not, leave it out and see the learning roadmap.`)
  if (j.min_years > (p.years || 0)) t.push(`The role asks for ${j.min_years}+ years. Highlight internships and projects, and be honest about your experience level.`)
  t.push('Use words from the job description only where they truthfully describe your work.', 'Show results with numbers where you can, such as users, speed or accuracy.')
  return t
}

export const questions = j => [
  ...j.skills.slice(0, 3).map(s => `Where have you used ${s}, and what did you build with it?`),
  ...(j.missing[0] ? [`You have less experience with ${j.missing[0]}. How would you get up to speed?`] : []),
  `Why do you want the ${j.title} role at ${j.company}?`,
  'Describe a problem you solved and what you learned from it.',
  'Tell me about a time you worked in a team.'
]
