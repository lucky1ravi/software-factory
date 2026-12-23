# Software factory

Write down what you need, and a team of 13 AI agents takes it to a tested, released product. People decide at four gates. A control program watches the money, the time and the rules. It is ordinary code with no AI in it, so no agent can talk it round.

**Status, 23 December 2026:** the control program and six agents are built: agent 1 (Intake & Router), agent 2 (Product Analyst), agent 3 (Spec Critic & Scope Guard), agent 4 (Prototype Builder), agent 5 (Architect) and agent 6 (Security Reviewer). A request for a demo goes all the way: it ends with an approved, clickable prototype. Every other run goes on until it needs one of the agents 7 to 13, which aren't built yet. For most requests, that is after Gate 2, the approved design. Agent 6 reviews only designs so far, and its review of code comes together with agent 9.

## Set up once

This is done here. You only need it again for a copy of this repository.

1. Merge the first pull request. GitHub then makes the label `factory` by itself.
2. On your own computer, run `claude setup-token` in a terminal, and approve it in the browser. This needs [Claude Code](https://code.claude.com/docs/en/setup) and a paid Claude plan. The token that it prints works for one year.
3. In this repository, open **Settings → Secrets and variables → Actions** and choose **New repository secret**. Name it `CLAUDE_CODE_OAUTH_TOKEN` and paste the token there. Never put it in an issue, a file or a chat. Everything that the agents do counts towards your Claude plan.
4. Open **Actions → Test an agent → Run workflow**. It gives agent 1 its 30 test requests and shows the score.

## Use it

Open **Issues → New issue → Request** and write what you want in plain words. The agents report on that issue. Agent 2 asks its questions there too, at most 10, each with a suggested answer. Agent 3 then looks for faults in the requirements, and agent 2 corrects them.

If the work has screens, agent 4 builds a clickable prototype with sample data. A program opens it in a real browser, clicks every button and takes pictures, and agent 3 compares it with the requirements. At Gate 1 you see the pictures of all screens, how to open the prototype on your own computer, and what is still open after the second look.

After Gate 1, agent 5 designs how to build it: the tools, the parts, the calls, the data and the monthly cost. It writes a decision record for every big choice. It uses what the app already has, and anything new is shown to you at Gate 2 with the reason. Agent 6 then looks for ways to attack or misuse the design, and agent 5 closes the holes. What is still open after the second look comes to you at Gate 2.

You reply on the issue:

| Reply | What happens | Who can |
| --- | --- | --- |
| `/approve gate-1` | The run goes on | Approvers |
| `/send-back gate-1 what to change` | The usual agent for that gate does it again | Approvers |
| `/send-back gate-1 prototype-builder: what to change` | Only the screens change, not the requirements | Approvers |
| `/answer 1: only managers. 3: yes, but 10 days.` | Answers an agent's questions by number. Your own words replace its suggestion, "yes, but" changes a part of it, and skipping a question accepts it | Approvers, or whoever started the run |
| `/answer ok` | Accepts all its suggestions | The same people |
| `/again your advice` | The last agent tries once more | Approvers |
| `/stop` | Stops this run | Approvers, or whoever started the run |
| `/stop all` | Stops every run | Approvers |
| `/resume` or `/resume all` | Goes on after a stop | Approvers |
| `/limit 60` | Changes this run's money limit to US$60 | Approvers |

A reply counts only when it starts with the command.

## The rules it keeps

- **Money and time:** a small run gets US$5 and 1 hour, a medium one US$40 and 6 hours, and a large one US$250 and 24 hours. All runs together get US$150 a day. You get a warning at 80%, and at the limit the run stops.
- **Your Claude plan:** when it's used up, the run waits and goes on by itself. It looks every two hours in the daytime. `/again` goes on sooner.
- **Tries:** an agent gets three tries. When the same failure comes back, a person decides.
- **Files:** an agent sees only its own input files, and can hand over only the files on its list.
- **Sources:** every requirement quotes what a person said or accepted, and the program looks the words up. If the team needs a rule that nobody gave, you get it to check. A reviewer has to quote the line that it finds wrong, too.
- **Logins:** the machine that runs an agent can't write to GitHub. The machines that can write have no Claude access.
- **Costs:** a design can use only prices from Amazon's official list, and the program calculates every amount again. Gate 2 shows the monthly cost, and says when it's above your limit.
- **Prototypes:** a prototype is one file that needs no internet. The browser that opens it has no login, and can't reach any other page or file.
- **Client work:** the person who started a run can't approve its merge. That needs a second approver, and there is none yet. Runs on client apps also wait until the client's permission is recorded in `.factory/apps.yaml`.
- **Reminders:** you get one after 4 hours. After 24 hours it goes to the backup too.
- **Records:** every run and its audit log stay on the branch `factory-runs`. Nothing deletes them. Keep them for 7 years, or for as long as the client's contract says.

Approvers, limits and routes are in `.factory/workflow.yaml`.

## Where things are

| Place | What it holds |
| --- | --- |
| `.factory/` | Settings: approvers, limits, gates, routes and the list of apps |
| `.factory/maps/` | What each app does today. Update a map when its app has changed, or the agents ask about things that exist already |
| `.factory/brands/` | How each app looks: colours, type, page frame and labels. Agent 4 follows it, so that people recognise their app |
| `.factory/standards.md` | The tools that you normally build with, and your limit for monthly costs. Please check it once |
| `.factory/prices.yaml` | What cloud services cost in Mumbai. `python3 scripts/update_prices.py` writes it from Amazon's public price list |
| `roster.yaml` | The 13 agents: model, limits, input files and output files |
| `skills/<agent>/SKILL.md` | The agent's instructions. This is the text to edit |
| `agents/` | Made from the two above by `factory workers`. Don't edit these |
| `permissions/`, `checks/`, `schemas/` | What an agent may do, how code checks its work, and the forms |
| `tests/<agent>/` | Its test requests. Never use the `held-back` ones to correct an agent |
| `src/factory/` | The control program, with its own tests in `tests/base/` |
| `.github/workflows/` | How each step runs on GitHub |

## Build the next agent

1. Write its instructions, permissions, checks and test requests, in the places above. Agent 1 is the example for an agent that fills in a form, agent 2 for one that writes documents, agent 3 for one that reviews, and agent 4 for one that builds something.
2. Run `uv run factory workers`. The agent counts as built once its file is in `agents/`.
3. Test it with real requests: **Actions → Test an agent → Run workflow**. It must reach the pass marks in its `cases.yaml`. While you correct it, run single requests with `only`. Tests use Claude Sonnet 5.6 at most, also for an agent that uses Opus 5.6 in real runs, because Sonnet uses about half as much of your plan. Choose Opus under `model` for a last test on the model of the real runs.
4. Open a pull request. Runs that wait for this agent go on after you merge it and reply `/resume`.

## Try it on your computer

This is tested on Linux. You need [uv](https://docs.astral.sh/uv/), Claude Code, Google Chrome and the program `bubblewrap`. Set the token from step 2 as `CLAUDE_CODE_OAUTH_TOKEN` in the same terminal.

Claude Code then leaves empty files in your home folder, such as `.bash_profile`. Delete the empty ones afterwards, because an empty `.bash_profile` hides your own `.profile`.

```bash
uv run pytest
uv run factory start 0001-my-test --request request.md --by lucky1ravi
uv run factory run 0001-my-test
uv run factory do 0001-my-test "/approve gate-1" --by lucky1ravi
```
