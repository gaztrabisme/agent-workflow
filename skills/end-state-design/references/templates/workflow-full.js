// End-state design, FULL tier, steps 2 to 5: research, two blind designs, critique, synthesis, evaluation check.
//
// RUNNER: Claude Code's Workflow tool. This file is a Workflow-tool script, not a Node module: `export const meta`
// plus a body that the runner executes with the globals agent(prompt, opts), parallel(thunks), phase(title) and
// log(text) injected, top-level await allowed, and the top-level `return` value as the run's result.
// NO WORKFLOW RUNNER: dispatch the same briefs step by step through the lane plan, and run each GATE by hand.
//
// Steps 1 and 6 to 9 are not here: the goal and the decision are the owner's, and opinions, rechecks and
// think-wrong must run on non-author families through the lane plan. Every agent here runs on the session's own
// family; record that family as an author family (or a critic family) in the run record.
// Fill the CONFIG block. Copy each agent's tokens and minutes from the result into OUT/cost.csv.

// ---------- CONFIG ----------
const SUBJECT = '<X: one sentence on what is being designed>'
const CUSTOMER = '<who uses X daily and who pays for it>'
const GOAL = '<the goal paragraph confirmed with the owner in step 1>'
const OUT = '<absolute path of the output folder>'
const READ_FIRST = ['<absolute paths the agents skim first: overview, current goal or plan>']
const OUR_EVIDENCE = ['<absolute paths of retros, decision logs, run logs, defect registers>']
const COMPARABLES = '<the comparable systems, products or methods to study>'
const RESEARCH_TOPICS = '<the hard problems of X for the papers agent>'
const PROJECT_GOALS = '<the targets the end state must serve, or "none">'
const NEVER_READ = ['<credential files and private folders no agent may open>']
const WEB_TOOLS = '<how agents load web search and fetch, e.g. ToolSearch "select:WebSearch,WebFetch">'
const BOOK_TOOLS = '<how agents load the book-library search tools, or "none">'
const TODAY = '<YYYY-MM-DD>'
// ----------------------------

export const meta = {
  name: 'end-state-design',
  description: 'Research, design and evaluate the ideal end state of a subject (see CONFIG)',
  phases: [
    { title: 'Research', detail: 'comparables, papers, practice, our evidence, books' },
    { title: 'Design', detail: 'two blind end-state designs' },
    { title: 'Critique', detail: 'two adversarial critics on both designs' },
    { title: 'Synthesize', detail: 'END-STATE, EVAL-FRAMEWORK, DISPOSITION r1' },
    { title: 'Check', detail: 'evaluation check on r1' },
  ],
}

const NOTES = OUT + '/notes'
const CAPS = 'Stay within 10 searches and 6 full-source reads.'

const COMMON = `Subject: ${SUBJECT}
Customer: ${CUSTOMER}
Goal (confirmed with the owner): ${GOAL}
Skim first: ${READ_FIRST.join(', ')}. Today is ${TODAY}.
The owner wants an ideal END STATE that goes one step BEYOND the current meta, not a copy of it. The form is open.
Rules: cite every external claim with a URL; mark vendor claims as vendor and keep them apart from independent measurement; mark anything seen only in a search snippet; name book and chapter for book claims. Put your model family in the header of every file you write. Never read: ${NEVER_READ.join(', ')}. Do not edit any file outside ${OUT}; create ${NOTES} with mkdir -p if it is missing. Web tools: ${WEB_TOOLS}.`

// GATE: a cheap agent checks that files exist and are not empty. The run stops on any miss.
async function gate(step, files) {
  const reply = await agent(`Run in Bash: for f in ${files.map(f => `"${f}"`).join(' ')}; do test -s "$f" || echo "MISSING $f"; done. Reply with exactly OK if nothing printed, else the MISSING lines only. Change nothing.`,
    { label: `gate:${step}` })
  const ok = String(reply || '').trim() === 'OK'
  log(`gate ${step}: ${ok ? 'OK' : reply}`)
  return ok
}

const RESEARCH = [
  { key: 'comparables', prompt: `Study how these do X today: ${COMPARABLES}. For each: its model, main mechanisms, how quality is verified, cost control, failure handling, and what is explicitly missing. End with a table and a list of "what nobody does yet". ${CAPS}` },
  { key: 'papers', prompt: `Research papers from the last two to three years on: ${RESEARCH_TOPICS}. For each finding: what was measured, effect size, limits. End with "design implications" and "open questions nobody has answered". ${CAPS}` },
  { key: 'practice', prompt: `Research practitioner evidence on doing X: engineering blogs, postmortems and incidents, cost reports, standards. Keep vendor claims apart. End with the top recurring pains and the top patterns that work. ${CAPS}` },
  { key: 'ours', prompt: `Study OUR OWN evidence only, no web. Read: ${OUR_EVIDENCE.join(', ')}. Produce: the top 10 pains as the customer, each with dated evidence (rounds, tokens, failures, hours); what works and must be kept; what the owner has asked for repeatedly.` },
  { key: 'books', prompt: `Book-library tools: ${BOOK_TOOLS}. If there are none, write only "no book library" and the gap this leaves, and stop. Otherwise ground: (1) how to design an EVALUATION framework for X: measurement, outcome metrics not outputs, gaming (Goodhart, creaming), experiment design and statistical power, SLOs and error budgets, test adequacy, benchmark contamination; (2) design principles for X's kind of product or process. Read the strongest passages in context; find a second book that confirms or contradicts. Name book and chapter for every claim. ${CAPS}` },
]

phase('Research')
const research = await parallel(RESEARCH.map(r => () =>
  agent(`${COMMON}\n\nTASK (${r.key}): ${r.prompt} Save to ${NOTES}/${r.key}.md; return a 15-line summary.`,
    { label: `research:${r.key}`, phase: 'Research' })))
if (!(await gate('research', RESEARCH.map(r => `${NOTES}/${r.key}.md`)))) return { stopped: 'research', research }
const summaries = RESEARCH.map((r, i) => `## ${r.key}\n${research[i]}`).join('\n\n')

phase('Design')
const DESIGNS = [
  { key: 'evolutionary', angle: 'EVOLUTIONARY: the strongest end state reachable by growing today\'s X; keep what works, remove what hurts; bias to measurable increments.' },
  { key: 'radical', angle: 'RADICAL: ignore today\'s form; design X fresh for the next two years. Go beyond what anyone does today, but every mechanism must be buildable and testable.' },
]
await parallel(DESIGNS.map(d => () =>
  agent(`${COMMON}\n\nYou are the designer and also its demanding customer. Read every file in ${NOTES}/. Research summaries:\n${summaries}\n\nDesign the END STATE with this angle: ${d.angle}\nDo not read any other design file. Cover: one-sentence thesis; the jobs it does for each user; its form and why; core mechanisms; what it deliberately does NOT do; each claim that goes beyond the current meta, with the evidence gap it fills; how it serves these targets: ${PROJECT_GOALS}; the 3 riskiest assumptions; a staged path from today. Be concrete. Save to ${OUT}/design-${d.key}.md; return the thesis plus a 20-line outline.`,
    { label: `design:${d.key}`, phase: 'Design' })))
if (!(await gate('design', DESIGNS.map(d => `${OUT}/design-${d.key}.md`)))) return { stopped: 'design' }

phase('Critique')
const LENSES = ['buildability-and-safety', 'is-it-really-beyond-the-meta']
const critiques = await parallel(LENSES.map(lens => () =>
  agent(`${COMMON}\n\nAdversarial critic, lens: ${lens}. You wrote neither design. Read ${OUT}/design-evolutionary.md, ${OUT}/design-radical.md and the notes in ${NOTES}/. Try to break both: claims not backed by the research, mechanisms that cannot be built or tested, safety and misuse holes, things that are already standard, customer pains in ours.md left unsolved. Number each finding C1, C2, ...; give severity, which design, the fix. Then say which ideas from each design survive. Save to ${OUT}/critique-${lens}.md; return the top 12 findings.`,
    { label: `critique:${lens}`, phase: 'Critique' })))
if (!(await gate('critique', LENSES.map(l => `${OUT}/critique-${l}.md`)))) return { stopped: 'critique', critiques }

phase('Synthesize')
const synthesis = await agent(`${COMMON}\n\nRead ${OUT}/design-*.md, ${OUT}/critique-*.md and ${NOTES}/*.md. Write three documents, r1.
1) ${OUT}/END-STATE.md: the base is the design whose ideas the critiques preserve more of; state which and why. Graft the surviving ideas from the other; apply every critique fix or say why not. Sections: thesis; users and jobs; form; mechanisms; beyond-the-meta claims as a table with "what exists (cited)" and "falsified if"; non-goals; riskiest assumptions with the experiment for each; staged path from today with exit gates; how it serves ${PROJECT_GOALS}. Under 6 pages, plain English, short sentences.
2) ${OUT}/EVAL-FRAMEWORK.md: tells, release by release, whether X is closer to the end state. Ground it in books.md (book and chapter; if it says "no book library", cite papers and standards and record the gap) and papers.md. Every requirement and claim in END-STATE points to a metric or gate with: exact measure, a source a script can read, sample size and minimum detectable effect, the result that falsifies it, how it could be gamed and the check, the decision it changes. Include: north star and guard metrics (outcomes, not outputs); a private benchmark (held-out tasks, contamination control, runs per task, power); safety and misuse evaluations; detecting gaming; release gate rules; how the framework itself is evaluated.
3) ${OUT}/DISPOSITION.md: one row per numbered critique finding: item, fate (A accepted, AP in part, R rejected), where and reason.
Return a 25-line summary.`,
  { label: 'synthesize', phase: 'Synthesize' })
if (!(await gate('synthesize', ['END-STATE.md', 'EVAL-FRAMEWORK.md', 'DISPOSITION.md'].map(f => `${OUT}/${f}`)))) return { stopped: 'synthesize', synthesis }

phase('Check')
const check = await agent(`${COMMON}\n\nIndependent checker: you wrote neither document. Read ${OUT}/EVAL-FRAMEWORK.md and ${OUT}/END-STATE.md. Using the book-library tools if present (${BOOK_TOOLS}), test each metric: valid (measures what it claims), gameable, resolvable at the stated sample size (recompute bounds and power), scriptable from the stated source. List every END-STATE requirement or beyond-the-meta claim with no metric that would show it failing. Number defects E1, E2, ... with severity (critical, high, medium, low) and an exact fix. Give no verdict. Save to ${OUT}/CHECK-eval.md; return the defect list.`,
  { label: 'check:eval', phase: 'Check' })
if (!(await gate('check', [`${OUT}/CHECK-eval.md`]))) return { stopped: 'check', synthesis }

return { synthesis, check, critiques }
