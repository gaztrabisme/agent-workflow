# The book principles behind each step

Use this when the owner asks why a step matters or wants to go deeper. One principle per step, the
apply-as-a-question form, and the source. Citation form: [book:<title>], chapter.

## Frame
- **Understand the problem before the solution.** When given a solution, ask "if this is the answer,
  what was the question?" and check whether one request hides several problems.
  [book:Software Requirements Essentials], Ch. 2, Practice #1. Prefer "give me an example of how this
  would be useful" and "is there an alternative solution?" over repeated whys
  [book:Specification by Example], Ch. 5.
- **A problem statement steers later choices.** Situation, problem, implication, benefit, vision; or
  in one sentence, who wants what by when and why. Accomplish, avoid or fix: all three means too
  sprawling. [book:Software Requirements Essentials], Ch. 2; [book:Semantic Software Design], Concept Canvas.
- **Model the problem, not the system.** Describe how the key variables have behaved over time before
  proposing a change. [book:Business Dynamics], Ch. 3; [book:Thinking in Systems], Ch. 7.

## User and outcome
- **Ask what people need to do, not which features they want.** List each actor's tasks, normal flow
  and exceptions; pick the one user to thrill. [book:Software Requirements Essentials], Ch. 3,
  Practice #6; [book:User Story Mapping], Ch. 1. Past behaviour predicts better than stated intent
  [book:Think Like a UX Researcher], Ch. 1 and 3.
- **Outcome, not output.** "We will know this worked when <actor> does <behaviour>." One feature per
  hypothesis. [book:Lean UX], Ch. 2-3; [book:Accelerate], Ch. 2.

## System
- **Draw the boundary from the question.** Context diagram; mark in scope, out of scope, interface to
  honour; ask what outside the box could change the result. [book:Thinking in Systems], Ch. 4;
  [book:Software Requirements Essentials], Ch. 2, Practice #3.
- **Stocks, flows, delays.** A growing backlog is often an outflow problem. [book:Thinking in Systems],
  Ch. 1; [book:Tools of Systems Thinkers], Stock-and-Flow Diagrams.
- **Feedback loops and symptomatic fixes.** Name the loop a design creates; pair any symptomatic fix
  with the fundamental one. [book:The Fifth Discipline], Ch. 4-6.
- **Indicators get gamed.** Ask what an agent maximising the number literally would do.
  [book:Thinking in Systems], Ch. 5-6; [book:The Tyranny of Metrics], Ch. 1-2.

## Options and decisions
- **Diverge, then converge.** Three truly different options including do nothing; unpack variants;
  only then filter. [book:Semantic Software Design], Divergent and convergent thinking;
  [book:Facilitating Software Architecture], Discerning Options and Their Consequences.
- **Constraints and qualities are inputs.** Three to five measurable quality attributes; mark the
  architecturally significant ones. [book:Software Requirements Essentials], Ch. 3, Practice #9;
  [book:Continuous Delivery], Ch. 9.
- **Explicit criteria, checked weights.** Weight before scoring; test whether one weight flips the
  winner. [book:Visualizing Project Management], Ch. 9; [book:Software Architecture: The Hard Parts], Ch. 15.
- **Record rejected options.** Context, options, decision, consequences.
  [book:Facilitating Software Architecture], Ch. 6.

## Experiments
- **Test the riskiest assumption first.** Rank by risk and value; add technical feasibility as a kind.
  [book:Lean UX], Ch. 3; [book:User Story Mapping], Ch. 2.
- **Smallest thing that answers the question.** Prototype or concierge test for value; spike or
  walking skeleton for feasibility; set the pass result first. [book:Lean UX], Ch. 5;
  [book:User Story Mapping], Ch. 4; [book:Growing Object-Oriented Software, Guided by Tests], Ch. 4.
  The first experiment can change the frame [book:SWEBOK], Ch. 15.

## Spec and stop
- **Key examples are the tests.** Every criterion gives a yes/no answer without asking the author.
  [book:Specification by Example], Ch. 7-8; [book:Writing Great Specifications], Ch. 1.
- **Stop at just enough.** Stop when further information would not change the decision; defer the
  rest to the last responsible moment, with a date. [book:UX for Lean Startups], Ch. 6;
  [book:Learning Agile], Ch. 7; [book:Artificial Intelligence: A Modern Approach], Ch. 16.

## Where the books disagree
- Repeated whys versus usefulness examples: both seek the need; use examples with an owner.
- Up-front qualities versus deferring decisions: decide the few significant qualities early, prove
  them with a walking skeleton, defer the rest.
- Leverage rankings are questions to ask, not a score.
