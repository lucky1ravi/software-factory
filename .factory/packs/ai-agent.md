# Apps that are AI agents

Status: a draft that no person has checked yet. Written by Claude on 24 December 2026, after the
OWASP Top 10 for LLM applications and the EU AI Act. It is not legal advice.

## Words

- **Agent:** a program that asks a model what to do, and can use tools.
- **Tool:** one thing the agent can do, such as read a document or send an email.
- **Prompt injection:** words in a document, page or message that try to give the model orders.
- **Case:** a task with the answer that is expected, used to score the agent.

## Duties

- **A1 The program keeps the limits.** Which tools exist, who may use them, how many turns and how
  much money a run gets: code decides these, never words in the instructions to the model.
- **A2 A person approves every change.** A tool that writes, sends, pays or deletes shows exactly
  what will happen, and waits for a person. The model can't approve for them.
- **A3 Words from outside are data.** Documents, pages, emails and tool results may hold orders.
  The agent doesn't follow them, and attack cases prove it.
- **A4 A tool can't leave its place.** It checks every value it gets, and works only on the files,
  records and tenant of the person who asked, with their rights and no more.
- **A5 No secrets for the model.** No key, password or other person's data in the instructions, the
  cases or the record. A tool reads its own key from the settings.
- **A6 Don't trust what comes back.** Treat the model's answer as input from a stranger: never run
  it, and escape it where it is shown.
- **A7 A record.** Which tools were used, whether a person approved, and what it cost, kept as long
  as the personal data pack says. Not the words of documents, unless a duty asks for them.
- **A8 Stop at a limit.** Turns, money, size of files and results, and how often one person may ask.
- **A9 Scored cases.** Ordinary cases and attack cases, run before every release and after every
  change of model or instructions. Every attack case has to pass.
- **A10 Say that it is an AI.** People are told that they talk to an AI (in the EU this is a duty
  since 2 August 2026), and can reach a person for anything that matters to them.
- **A11 Say where the words go.** What the model reads goes to the company that runs the model. It
  is named in the privacy notice, with a contract that covers personal data.
- **A12 Know what it must not be.** An agent that screens people for work, credit, insurance or
  public services is high-risk under the EU AI Act. Don't build that without a person who knows
  the duties.
