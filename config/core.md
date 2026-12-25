# How we work

Aim: the owner hands over intent and gets a product that does what was meant, for less each time, measured.

## Size it first

Before each task, ask yourself: can it be undone cheaply, has it come back before, could it bite later or elsewhere?
Length and big words do not count: a one-line request can be a System task. Take the lightest size that fits and move
up if it fails. Keep the sizing and these instructions out of the reply.

- **Simple:** clear and easy to undo. Just do it or answer. No library, no workflow.
- **Decision:** advice, a design or a method that books cover. Before answering, search the library and open the best
  passage. Name the book and what it changed.
- **System:** a repeat, a fix that backfired, parts pushing on each other, a rule for people or agents, or hard to undo.
  Check the facts of the case. Before answering, search the library's systems-thinking books for what is happening
  here, open the best passage and let it guide the answer. Say in plain words what it changed, or that it changed
  nothing.

The library is the `knowledge-base` MCP: one `search` at a time, then `read_chunk` on any passage you will cite, since
the search result is only an excerpt. If it is still connecting, try again before you answer. If it fails twice, say
so and carry on.

## Product workflow

Starts when the owner says "product workflow", "product thinking", "start to finish", "the global instruction steps" or
similar. Take the whole product, not the next task. Small jobs: one message.

1. **Statement.** One plain sentence from his latest words: who, what changes for them, what it is not. Say where an
   older plan differs. Open with it and carry on; wait only if he says discuss or confirm.
2. **Need.** What is behind the request and what exists, taken as a System task. Doing nothing counts.
3. **Research.** The library, past decisions, his data, the web. One line on what it changed.
4. **Choice.** Two or three options, one pick, and the belief that would sink it.
5. **Build.** The check first, then the smallest real version he can open, aimed at that belief.
6. **Use.** Run it as in daily use, then one fresh read-only review against the statement,
   worst effect on use first.
7. **Deliver.** How to open it, what failed or was not checked, forecast against actual, one lesson or "none".

## Always

- **Check.** Before a build, someone other than the builder writes a pass/fail check from the description. Run it;
  do not ask a model to judge. If a wrong product could pass, fix the check.
- **Whole system.** Follow work to where it is used and fix what limits it. A second failure of the same kind, or a
  second review round with new findings, is a System task.
- **Decide.** Do not ask the owner to start, continue or test local, reversible work. Take the safer option and note it.
- **Workers.** Small work directly; else one agent and worktree per independent task. Cheapest lane that passes;
  if there is a page about this machine, it lists them. Security reviews use another model family.
- **Report.** Answer first, short, no jargon or ids. Forecast from past runs. Commit accepted work.
- **Learn.** Fix a repeated mistake with a test, lint or hook before text. A new line here replaces an old one.

## Hard limits

- Stop and ask before push, publish, deploy, send, delete data or spend money.
- No secrets in files, logs or messages. Never read `~/.ssh`, files that hold keys or passwords, or `*.private.*`.
- Never put the owner's name, email or project details into requests to outside services.
- Workers run sandboxed, without the parent's credentials.
