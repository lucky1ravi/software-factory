# Software factory

Write down what you need, and a team of 13 AI agents takes it to a tested, released product. People decide at four gates. A control program watches the money, the time and the rules. It is ordinary code with no AI in it, so no agent can talk it round.

**Status, 23 December 2026:** all 13 agents are built, and the auditor, agent 14, which watches them. A request goes from an issue to merged code, a release plan and a handover. Three things still need you: the login for your apps (step 5 below), a person who carries out the release plan, and somebody who pastes the signals of a running app, because no app has a monitoring server yet.

## Set up once

This is done here. You only need it again for a copy of this repository.

1. Merge the first pull request. GitHub then makes the label `factory` by itself.
2. On your own computer, run `claude setup-token` in a terminal, and approve it in the browser. This needs [Claude Code](https://code.claude.com/docs/en/setup) and a paid Claude plan. The token that it prints works for one year.
3. In this repository, open **Settings → Secrets and variables → Actions** and choose **New repository secret**. Name it `CLAUDE_CODE_OAUTH_TOKEN` and paste the token there. Never put it in an issue, a file or a chat. Everything that the agents do counts towards your Claude plan.
4. Open **Actions → Test an agent → Run workflow**. It gives agent 1 its 30 test requests and shows the score.
5. The agents 7 to 12 read an app's code and open pull requests in its repository. For that, make a [fine-grained token](https://github.com/settings/personal-access-tokens/new) for the repositories of your apps only, with the permissions **Contents** and **Pull requests**, both "Read and write". Save it as the secret `APPS_TOKEN`, in the same place as in step 3. Until then, a run waits before agent 7 and says so.

## The app

The factory has its own screens, so you don't need to open GitHub. It shows what waits for you, each run with its documents and prototype, the money used, the daily report and the alerts. You approve, send back, answer and stop there. GitHub stays the engine underneath, and every button becomes a command on the run's issue, under your name.

It runs on your computer and only your computer can reach it.

1. Install [Python](https://www.python.org/downloads/) 3.11 or newer, once.
2. Download this repository (on its GitHub page: **Code → Download ZIP**, then unpack it), or clone it.
3. Windows: double-click `start-app.bat`. Mac or Linux: run `./start-app.sh`. The first start takes a minute or two, then your browser opens.
4. The first time, the app asks for a key. Make a [fine-grained token](https://github.com/settings/personal-access-tokens/new) for this repository only, with **Contents** "Read-only", and **Issues** and **Actions** "Read and write". Paste it into the app. It's kept in your computer's password store. Don't paste it anywhere else.

To look around first, without a key: `start-app.bat --demo` or `./start-app.sh --demo`. The runs you see then are made up, and nothing is sent anywhere.

The screens are written in React (folder `web/`) and the server in Python (`src/factory/web/`). The built screens are kept in the repository, so running the app needs no Node. After a change to `web/`, run `npm ci`, `npm test` and `npm run build` there, and commit the result.

### The app on the web

The same screens can run on your own AWS account, so you can open them from any browser, also on your phone. It uses AWS's free `cloudfront.net` address. Only the GitHub accounts that you allow get in, and your GitHub key is the sign-in.

1. Install the [AWS command line](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html), then run `aws login` and sign in to your account. Don't paste AWS keys anywhere.
2. Run `publish-web.bat` (Mac or Linux: `python3 deploy/publish.py`). It says what it will create and waits for your `yes`. The first time it takes about 10 minutes, and at the end it prints your web address.
3. Open the address and sign in with the same kind of key as above. The browser keeps it, locked, for 7 days.

**What it is:** one Lambda function in Mumbai with CloudFront in front of it (`deploy/app.yaml`). There is no database and no stored password or key. For one person it stays within AWS's [always-free amounts](https://aws.amazon.com/free/serverless); only the few stored files can cost some cents a month. If you give an email address when publishing, AWS writes to you if the account costs more than US$5 in a month.

**Bring it up to date** by running `publish-web.bat` again, also after you change `.factory/` or `agents/`, because the web app carries its own copy of them.

**Remove it** in the AWS console: delete the CloudFormation stack `software-factory-app` in Mumbai, then the S3 bucket whose name starts with `software-factory-app-`.

## Use it

Press **New request** in the app, or open **Issues → New issue → Request**, and write what you want in plain words. The agents report on that issue. Agent 2 asks its questions there too, at most 10, each with a suggested answer. Agent 3 then looks for faults in the requirements, and agent 2 corrects them.

If the work has screens, agent 4 builds a clickable prototype with sample data. A program opens it in a real browser, clicks every button and takes pictures, and agent 3 compares it with the requirements. At Gate 1 you see the pictures of all screens, how to open the prototype on your own computer, and what is still open after the second look.

After Gate 1, agent 5 designs how to build it: the tools, the parts, the calls, the data and the monthly cost. It writes a decision record for every big choice. It uses what the app already has, and anything new is shown to you at Gate 2 with the reason. Agent 6 then looks for ways to attack or misuse the design, and agent 5 closes the holes. What is still open after the second look comes to you at Gate 2.

After Gate 2, or right after agent 1 for a small fix, the work on the code starts:

1. **Agent 7** writes acceptance tests, before any code exists. It proves that they fail today, and holds back about one test in five that the Builder never sees.
2. **Agent 8** splits a bigger change into small tasks. A small fix skips this.
3. **Agent 9** writes the code for one task. A clean machine then runs all tests, also the hidden ones.
4. **Agent 10** looks for what the tests don't show, such as a removed old test or a setting that nobody asked for. **Agent 6** looks for security holes, if the change is risky.
5. **Gate 3:** you get a pull request in the app's repository. Approving it merges exactly the commit that was tested, and the next task starts.
6. **Agent 11** writes the release plan, and agent 10 checks it. **Gate 4** is your decision to release. A person carries out the plan, because no agent has a login for a server.
7. **Agent 12** writes the handover, corrects the app's own documents, and proposes at most three changes to our rules.

A new product has no repository yet. Before agent 7, the run asks for one. Make the repository, describe it in `.factory/apps.yaml`, and reply `/resume <app name>`.

You reply on the issue:

| Reply | What happens | Who can |
| --- | --- | --- |
| `/approve gate-1` | The run goes on. At Gate 3 and 4, it merges the pull request first | Approvers |
| `/send-back gate-1 what to change` | The usual agent for that gate does it again | Approvers |
| `/send-back gate-1 prototype-builder: what to change` | Only the screens change, not the requirements | Approvers |
| `/answer 1: only managers. 3: yes, but 10 days.` | Answers an agent's questions by number. Your own words replace its suggestion, "yes, but" changes a part of it, and skipping a question accepts it | Approvers, or whoever started the run |
| `/answer ok` | Accepts all its suggestions | The same people |
| `/again your advice` | The last agent tries once more | Approvers |
| `/stop` | Stops this run | Approvers, or whoever started the run |
| `/stop all` | Stops every run | Approvers |
| `/resume` or `/resume all` | Goes on after a stop | Approvers |
| `/limit 60` | Changes this run's money limit to US$60 | Approvers |
| `/good builder: what you liked` or `/wrong builder: what was wrong` | Teaches the agents. It changes nothing in the run | Approvers, or whoever started the run |
| `/lesson approve L1` or `/lesson reject L1` | Decides about a lesson | Approvers |

A reply counts only when it starts with the command.

## Lessons: the same mistake only once

When you send work back, answer a question, write `/again` with advice or `/wrong`, the factory notes a lesson. The same happens when a checking agent finds a fault, and when the program's own check fails in a second run. The agent that corrects its work words the lesson as a general rule. `/good` notes what to keep doing.

**A lesson counts only after you approve it,** on the app's **Lessons** screen, where you can also change its words, stop using it or find it again. A number on the menu shows how many wait.

- **Where it counts:** for the app it was learned on. A lesson from a new product stays in that product's run until the product has a name in the settings. You can use a lesson in every run. A lesson from client work has to be written again in general words first.
- **Who reads it:** the agent, before each task. The agents that check its work read it too, and report a broken lesson as a fault. What each one was told stays in the run's `lessons/` folder.
- **When it happens again:** the factory counts it and tells you, so that you can make the rule clearer.
- **Limits:** 30 approved lessons for one agent at most. A lesson can't switch off a check, a gate or a security rule. Words that look like a password or key are never noted. Every approval and rejection is in the run's log.

A lesson makes a repeat much less likely, but can't rule it out: an agent can still miss it. Only a check by a program can rule it out. Turning a repeated lesson into such a check isn't built yet.

## When an app is running

- **Agent 13** turns the signals of a running app into a few tickets: alerts, errors, messages from users and updates. Open **Actions → Look after an app → Run workflow** and paste them. Each ticket becomes an issue. Add the label `factory` to it, and a run repairs it.
- **Agent 14, the auditor,** reads what the other agents did: every morning about the last day, and on Mondays about the week. It reports on the issue "Daily work of the factory", with what a person should look at: a run that waits for days, an agent that uses too much money, the same failure in several runs, or an approval within seconds. After a day without any work it doesn't start, and costs nothing.

## The rules it keeps

- **Money and time:** a small run gets US$5 and 1 hour, a medium one US$40 and 6 hours, and a large one US$250 and 24 hours. All runs together get US$150 a day. You get a warning at 80%, and at the limit the run stops.
- **Your Claude plan:** when it's used up, the run waits and goes on by itself. It looks every two hours in the daytime. `/again` goes on sooner.
- **Tries:** an agent gets three tries. When the same failure comes back, a person decides.
- **Files:** an agent sees only its own input files, and can hand over only the files on its list.
- **Sources:** every requirement quotes what a person said or accepted, and the program looks the words up. If the team needs a rule that nobody gave, you get it to check. A reviewer has to quote the line that it finds wrong, too.
- **Logins:** the machine that runs an agent can't write to GitHub. The machines that can write have no Claude access.
- **Costs:** a design can use only prices from Amazon's official list, and the program calculates every amount again. Gate 2 shows the monthly cost, and says when it's above your limit.
- **Prototypes:** a prototype is one file that needs no internet. The browser that opens it has no login, and can't reach any other page or file.
- **Code:** agents that run commands do it in a closed box, without internet and without any login. An agent can change only its own part of an app, such as `src/` for agent 9, and never Git's own files. The machine that tests the change has no login at all.
- **Tests:** a change passes only when every test is green, also the hidden ones, and when the tests still reach as much of the code as before.
- **Keys:** if an agent writes something that looks like a password or a key, the run stops and throws the change away.
- **Servers:** a release that deletes or replaces data, networks or names, opens a port or gives all rights goes to a person first.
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
| `.factory/rules/` | How we write code, for each language. Agent 9 follows them |
| `.factory/severity.md` | How bad a problem of a running app is, and how fast it gets an answer |
| `roster.yaml` | The 14 agents: model, limits, input files and output files |
| `skills/<agent>/SKILL.md` | The agent's instructions. This is the text to edit |
| `agents/` | Made from the two above by `factory workers`. Don't edit these |
| `permissions/`, `checks/`, `schemas/` | What an agent may do, how code checks its work, and the forms |
| `tests/<agent>/` | Its test requests. Never use the `held-back` ones to correct an agent |
| `tests/apps/` | smart-queue with ten known bugs, for the tests of agents that work with code |
| `src/factory/` | The control program, with its own tests in `tests/base/` |
| `.github/workflows/` | How each step runs on GitHub |

## Change or add an agent

1. Edit its instructions in `skills/<agent>/SKILL.md`, or write a new agent's instructions, permissions, checks and test requests in the places above.
2. Run `uv run factory workers`. An agent counts as built once its file is in `agents/`.
3. Test it with real requests: **Actions → Test an agent → Run workflow**. It must reach the pass marks in its `cases.yaml`. While you correct it, run single requests with `only`. Tests use Claude Sonnet 5.6 at most, also for an agent that uses Opus 5.6 in real runs, because it costs half as much per token. Choose Opus under `model` for a last test on the model of the real runs.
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
