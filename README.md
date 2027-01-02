# Software factory

Write down what you need, and a team of 13 AI agents takes it to a tested, released product. People decide at four gates. A control program watches the money, the time and the rules. It is ordinary code with no AI in it, so no agent can talk it round.

**Status, 23 December 2026:** all 13 agents are built, and the auditor, agent 14, which watches them. A request goes from an issue to merged code, a release plan and a handover. Three things still need you: the login for your apps ([step 5 of the setup](docs/running.md#1-github-where-the-agents-run)), a person who carries out the release plan, and somebody who pastes the signals of a running app, because no app has a monitoring server yet.

## How to run it

**[The running guide](docs/running.md)** has the steps for all three parts:

- **GitHub**, where the agents run: set up once.
- **The app on your computer:** double-click `start-app.bat`, or run `./start-app.sh`.
- **The app on the web**, on your own AWS account: `publish-web.bat`.

The factory has its own screens, so you don't need to open GitHub. They show what waits for you, each run with its documents and prototype, the money used, the daily report and the alerts. You approve, send back, answer and stop there. Every button becomes a command on the run's issue, under your name.

## Use it

Press **New request** in the app, or open **Issues → New issue → Request**, and write what you want in plain words. The agents report on that issue. Agent 2 asks its questions there too, as many as it needs, each with a suggested answer. For a new product it always settles who uses it and how many, the busiest hour, growth, speed, downtime, data about people, how long that is kept, laws, and devices. Agent 3 then looks for faults in the requirements, and agent 2 corrects them.

If the work has screens, agent 4 builds a clickable prototype with hundreds of made-up entries, from ready-made parts such as tables, charts and sign-in pages. A program opens every screen in a real browser and uses it: it signs in, searches, sorts, filters and turns pages. Agent 4 then looks at the pictures and improves its own work. Agent 17 judges every page like a demanding client and sends weak ones back, up to four times, and agent 3 compares the result with the requirements. At Gate 1 you see the targets and how each is measured, everything that nobody said, the pictures of all screens, how to open the prototype on your own computer, and what is still open after the second look.

In the app, **Start the review** takes you through a gate one thing at a time. First you try the prototype. Then come the decisions: agent 3 picks at most eight points that you could regret later, says what follows from each, and offers choices. After them come the numbers, the known faults, and the small rules sorted by theme. There you change only what is wrong. Faults that you knew when you approved the last gate are folded away. The last page shows everything you chose. You can send it back with your changes, approve it, copy it, save it as a file or a PDF, or leave it for later. The later gates have the same review, but no agent picks decisions for them yet.

After Gate 1, agent 5 designs how to build it: the tools, the parts, the calls, the data and the monthly cost. It writes a decision record for every big choice. It uses what the app already has, and anything new is shown to you at Gate 2 with the reason. Agent 6 then looks for ways to attack or misuse the design, and agent 5 closes the holes. What is still open after the second look comes to you at Gate 2.

Agent 20 then writes the full design documents for the client. It thinks through what the short notes leave open: how much and how often, what happens when a part fails, what else was possible, and who does what. What the documents promise beyond the design gets a number and goes to everybody who builds.

If an app's settings have a `build` command and a `screens` folder, the machine that tests each change also builds the web page and takes a picture of it at computer and phone width. A page that stops with an error or scrolls sideways goes back to agent 9. The run's screen shows the newest pictures under **How it looks now**. They are taken without the app's server, so lists may look empty. Apps made from the two web starter kits have these settings.

After Gate 2, or right after agent 1 for a small fix, the work on the code starts:

1. **Agent 7** writes acceptance tests, before any code exists. It proves that they fail today, and holds back about one test in five that the Builder never sees.
2. **Agent 8** splits a bigger change into small tasks. A small fix skips this. If something has to be done that no agent may do, such as adding a package, the run stops there once and asks you.
3. **Agent 9** writes the code for one task. A clean machine then runs all tests, also the hidden ones. Meanwhile, tasks that don't depend on an unfinished one are built on other machines (at most 3 at once, `builds_at_once` in `.factory/workflow.yaml`; 1 builds one by one). Each of them is tested when its turn comes, on the code as it is then, and is reviewed and approved like the first. If it no longer fits, Agent 9 builds it again. This saves waiting time, not money: a build that is thrown away was paid for.
4. **Agent 10** looks for what the tests don't show, such as a removed old test or a setting that nobody asked for. **Agent 6** looks for security holes, if the change is risky.
5. **Gate 3:** you get a pull request in the app's repository. Approving it merges exactly the commit that was tested, and the next task starts.
6. **Agent 11** writes the release plan, and agent 10 checks it. **Gate 4** is your decision to release. A person carries out the plan, because no agent has a login for a server.
7. **Agent 12** writes the handover, corrects the app's own documents, and proposes at most three changes to our rules.

To add an app that exists already, use **New request → Connect an existing app**. The app writes the change on a branch named `connect/<app>`, and you merge it on GitHub. It needs a key with Contents "Read and write". The `code:` part, which agents need before they write code, is still added by hand.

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
| `/known off K5` or `/known on K5` | Stops agents reading one known mistake, or starts again. It counts in every run from the next step on | Approvers |

In the app you get one question at a time. The suggestion is already chosen, so you change only what you disagree with. **Look something up** opens the numbers, the rules and the documents beside the question. The last page shows all your answers, and only there you send them. If you agree with every suggestion, one button on the request's page accepts them all.

A reply counts only when it starts with the command.

## Start a new product

A new product begins as a copy of a safe, empty start. They are in `starters/`. The page **Starters** in the app shows each one with its tools and versions, what it's good for and what it lacks. There are four to choose from:

| Kind | Folder | What it is |
| --- | --- | --- |
| One web page, no server | `starters/page/` | For calculators and tools that keep nothing. React, with a private bucket and CloudFront on AWS |
| Web app with sign-in and a database | `starters/web/` | Sign-in with a second factor, roles, companies kept apart by the database, and a history of changes |
| Android app for phones | `starters/android/` | Kotlin and Jetpack Compose. Keeps its data on the phone, with no server |
| Something else | `starters/any/` | A service, a job, an integration or any other kind, in any language. The start is only a frame |

**The Android kind** is built and tested without a phone or an emulator. GitHub builds a file that you can try on a phone. Its set-up downloads a lot the first time, so a step takes longer than for a web page. The factory doesn't put it into a store: you sign it and publish it. Only the empty start has been built so far, on GitHub. No agent has added a feature to it yet, and there is no iPhone start, which needs Mac machines that cost money.

**The "Something else" kind has one step more.** Agent 16, the Project Starter, writes an empty project for the language and tools of the approved design. A clean machine installs it, runs its tests and scans it. At **Gate 0** you read what it made and merge it, before anything is built on it. Until you do, none of its commands run on the machine that holds the Claude login. After the merge, its set-up and test scripts are locked: a change can't add a package or change how tests run, and such a change is not supported yet. A product with a server (a `Dockerfile` on port 8080 that answers `GET /health`) can be put online: the app gets AWS files without a database, and the same release and UAT steps as the other kinds. Nothing is created until you run them. It has not yet been tried with the real Claude, or on AWS.

**From the app.** On **New request**, choose "A new app: create it for me", pick the kind and give it a name. When you approve the design, the factory makes a repository, puts the start in it, adds the app to `.factory/` and goes on. If you didn't say at the start, the run waits when code is needed, and its screen has **Create the app**. On the issue, the same is `/new-app page Loan Calculator`, `/new-app web Hiring Tracker`, `/new-app android Field Notes` or `/new-app any Night Loader`. Only approvers can.

Every new app's repository is **public**: GitHub runs its checks free of charge, so they never stop over billing. Anyone on the internet can read its code and documents, so keep anything confidential out of it. The one exception is a run marked as client work, which always gets a private repository; its checks use your account's paid minutes.

For this, `APPS_TOKEN` needs more than it did: see [running.md](docs/running.md). Without that, the factory says which one repository to make and give it.

**By hand,** for the other kits or to look at the copy first:

```
set PYTHONPATH=src        (on Mac or Linux: export PYTHONPATH=src)
python -m factory new-app --name "Hiring Tracker" --repo you/hiring-tracker --about "Positions, candidates and who waits on whom" --pack hiring --to ..\hiring-tracker
```

The command makes the copy and adds the app to `.factory/`. Then:

1. Make the empty repository on GitHub: public, or private for client work.
2. In the new folder: `git init -b main`, `git add .`, `git commit -m "Start"`, and push.
3. Give the factory's `APPS_TOKEN` access to that repository.
4. Commit the changes in `.factory/` here, and merge them.

## Build another agent

Add `--kit agent`. The copy then comes from `starters/agent/`: a small Python agent whose limits, approvals and tools are kept by code, with tests that need no key, and cases that score it with the real model.

```
python -m factory new-app --kit agent --name "Policy Helper" --repo you/policy-helper --about "Answers questions from our policies" --to ..\policy-helper
```

Such an app gets two things more than a web product:

- The duties of `.factory/packs/ai-agent.md` and of personal data, which the agents read.
- **A security review of every change**, small fixes too (`security_review: always` in `apps.yaml`).

The scores run in the app's own repository, when a person starts the `scores` workflow. It needs a paid API key in that repository; the factory itself never runs them.

From then on, ask for features on the new app like on any other.

### Duties of a field

`--pack hiring` gives the agents the duties of that field, from `.factory/packs/hiring.md`. Every new app gets `personal-data`. A pack is a list of numbered duties, and the agents name the number where a requirement comes from one. Both packs are drafts that no person has checked yet: have someone who knows the law read them, then change their status line. To add a field, write a new file in `.factory/packs/` and name it under `packs:` in `.factory/apps.yaml`.

## Attach documents, pictures and links

On the app's **New request** page you can add requirement documents (Word, PDF, text), pictures of screens, and links, 4 MB in all. Each gets a number, S1, S2 and so on. The requirements must say where they came from, and every attached source has to be built on or left out on purpose. The files are kept on the branch `factory-uploads`.

**Links to similar products.** When you send the request, the app opens the first 5 links, keeps their text as sources and lists what similar products do in the brief. Agents stay without internet. Pages behind a sign-in, and pages that are empty without their scripts (Figma, many single-page apps), can't be read: export pictures instead.

## Documents as Word files

Open any document of a run in the app and choose **Download as Word**. The file starts with its number, version, status, who prepared it and who approved it. For a PDF, save it as PDF from Word.

**The four design documents.** Before Gate 2, the Design Writer (agent 20) writes four formal documents for the client: solution design, architecture, database design, and data protection and security. [A standard](src/factory/papers/standard.yaml) says what each chapter must hold and how deep it goes. A program measures the documents with the same standard, and sends back what is missing, thin or invented. Then a second reader, who had no part in the writing, reads all four against each other and against the design, and the Design Writer corrects what contradicts, up to four times. What they promise beyond the design is listed in `05-additions.md`, which you see at Gate 2 and which everybody who builds gets. Each decision that they leave to a person is put to you before Gate 2, one question at a time, with a suggested answer. What you decide is written into the documents, and what you leave open stays on the list of open points at every later gate. If you answer a question or send work back while the product is built, the Design Writer corrects the documents once more before Gate 4, and the gate names the chapters that changed. The Word files have a cover, versions, who prepared, reviewed and approved them, contents, drawings, the prototype's screens and a place to sign.

```
python -m factory --records <folder> design-documents <run> --out <folder>
```

In the app, the request's page has them too: **Download all as Word**, or one at a time. A request that was designed before the factory wrote such documents offers **Write the documents** there, or write `/documents` on its issue. That works for an approver, when the request waits at a gate or is finished. If its tasks were planned already, what the documents add is listed as not built.

Each addition has a number, such as B1. The Task Planner gives every number one place: a task, the release or a person. The Builder reports on it, and the Verifier proves it.

The contents have no page numbers until you right-click them in Word and choose **Update field**.

## Watching the app itself

A monitor can ask `/api/health`. It answers without a sign-in and asks GitHub nothing.

## Who may approve

`approvers` in `.factory/workflow.yaml` may approve every gate. Under `gate_approvers` you can name people for one gate only, such as an architect for gate 2. Under `two_people` you can ask for two different people at a gate when a change touches sign-in, payments or personal data. It is off until you name the gates, because it needs two people who may approve.

## Plan a large product first

Tick **This is a large product: plan it first** on the New request page. Agent 15, the Product Planner, splits it into modules and releases and writes down the terms, data, roles and decisions that they share. When you approve the plan, every later run on that app reads it. Then send the modules one at a time, in order: each has its request ready in `15-modules.yaml`. For a new product, the form can create the app for you.

## One change to several apps

Some work touches two apps at once, such as a new call on the server and the screen that uses it. On the New request page, pick **Two or more apps together** and tick them in the order to build them, at most four. On GitHub, fill in **Which apps does it change?** on the request form.

- The requirements and the design are one piece of work for all the apps. The Architect also writes `05-contract.md`: every call between the apps, with an example, why the old callers keep working, and the order of release. You approve it at Gate 2, before any code exists.
- Then each app is built by itself, to that contract: its own tests (with at least one for its side of the contract), tasks, pull requests, release plan and Gate 4. The next app starts when the one before is through.
- Its files are under `apps/<app>/` in the run.

Each call of the contract has one example that both apps are tested against, so their field names can't drift apart. Apps call each other under `/api/apps/`, with a secret key for each calling app (see "Calls between apps" in an app's README).

After the apps are merged, you can try them against each other: on GitHub, open **Actions**, **Apps together**, **Run workflow**, and give the run's number. It starts each app with an empty database and fresh keys, checks that they can sign in to each other, sends each call of the contract with its example, and writes the result on the run's issue. A call that needs records which aren't there is listed as not tried. It works for apps made from the web starter, and costs no Claude use. It was tried on this kind of set-up with two copies of the starter, not yet on GitHub.

## Changed your mind?

While a run waits for you, write `/change what you want different` on its issue, or choose **Change the request** behind the three dots on the request's page. The requirements change first, then everything after them is done again, with the earlier documents as a start. Every gate asks again. What is already merged into the app stays.

## Lessons: the same mistake only once

When you approve a lesson, you can also say what the agent's work must **never** contain or must **always** contain. A program then checks it at every step, so the same mistake can't get through again. On a run's issue: put `never: TODO` or `always: Out of scope` on the lines under `/lesson approve L1`.

When you send work back, answer a question, write `/again` with advice or `/wrong`, the factory notes a lesson. What you only choose in a review is none, because it says how this app should be. Your own words there are one. The same happens when a checking agent finds a fault, and when the program's own check fails in a second run. The agent that corrects its work words the lesson as a general rule. `/good` notes what to keep doing.

It also learns from three more places:

- **Work you liked:** `/good` also keeps a copy of what that agent handed over. Once you approve the lesson, the agent sees the copy as an example, on the same app only.
- **Agent 12:** what it proposes changing in an agent's instructions at the end of a project becomes a lesson that waits for you. Its other proposals stay in `12-lessons.md`.
- **Faults in a running app:** an S1 or S2 ticket becomes a lesson for the agent that writes the tests, so that the next release is tested for that kind of fault.

**A lesson counts only after you approve it,** on the app's **Lessons** screen, where you can also change its words, stop using it or find it again. A number on the menu shows how many wait.

- **Where it counts:** for the app it was learned on. A lesson from a new product stays in that product's run until the product has a name in the settings. You can use a lesson in every run. A lesson from client work has to be written again in general words first.
- **Who reads it:** the agent, before each task. The agents that check its work read it too, and report a broken lesson as a fault. What each one was told stays in the run's `lessons/` folder.
- **When it happens again:** the factory counts it and tells you, so that you can make the rule clearer. That counts when you say the same words again, when a checking agent names the lesson, and when the program's check of the lesson stops the work.
- **Said in other words:** when a new lesson looks like an earlier one, the factory points it out. You decide: **Same mistake** joins the two and counts a repeat (`/lesson same L5 L1`). It compares words, and the agent that corrects its work can name the lesson too. It can miss two rules that share no words.
- **Tidying:** the Lessons screen says which lessons may say the same, which may disagree, and which are more than 6 months old. Two lessons whose program checks can't both pass are refused.
- **Limits:** 30 approved lessons for one agent at most. A lesson can't switch off a check, a gate or a security rule. Words that look like a password or key are never noted. Every approval and rejection is in the run's log.

### Mistakes known from the start

An agent doesn't have to make a mistake to know about it. `.factory/known-mistakes.yaml` holds rules from our own testing and from public reports, each with its source. Every step reads the rules of its agent, also in the agent tests. They are listed at the bottom of the Lessons screen. Your own lessons count before them. Change the file by pull request.

### Tests after a change to instructions

**Test changed agents** under **Actions** runs an agent's tests several times after its instructions change on `master`, and says how often all pass marks were reached. It is off until you set the repository variable `TEST_CHANGED_AGENTS` to `true`, because it uses your Claude plan. On your computer: `python -m factory test <agent> --times 3`.

### Tests from real mistakes

When you or a checking agent finds a fault, the factory keeps the files that the agent had. After you approve the lesson, the **Test lessons** run under **Actions** on GitHub lets the agent do the same step again with the rule. A program checks the `never:` and `always:` words, and a model judges whether the mistake came back. The Lessons screen shows **passed** or **failed**; a failed rule needs clearer words, and new words are tested again.

- It uses your Claude plan and stops at the money limit you give (2 US dollars unless you change it). To run it every night, set the repository variable `TEST_LESSONS` to `true`.
- On your computer: `python -m factory --records <folder> lesson-test`.
- Agents that work with code (the builder and the checkers of code) can't be replayed, so for them only the words are checked.

A lesson makes a repeat much less likely, but can't rule it out: an agent can still miss it. Only a check by a program can rule it out. The factory doesn't write such a check by itself: you name the words with `never:` or `always:`, and only a mistake that shows up as words can be checked that way.

## When an app is running

- **Agent 13** turns the signals of a running app into a few tickets: alerts, errors, messages from users and updates. Open **Actions → Look after an app → Run workflow** and paste them. Each ticket becomes an issue. Add the label `factory` to it, and a run repairs it.
- **Is it up?** Give the app a `health` address (https) in `.factory/apps.yaml` and set the repository variable `WATCH_HEALTH` to `true` (**Settings → Secrets and variables → Actions → Variables**). The workflow **Ask the running apps** then asks every hour, and when an app stops answering, agent 13 makes a ticket, once per outage. It is off until then, because the checks use your Actions minutes. It sees only whether the address answers: errors and slowness inside a working app still come to agent 13 by hand.
- **Agent 14, the auditor,** reads what the other agents did: every morning about the last day, and on Mondays about the week. It reports on the issue "Daily work of the factory", with what a person should look at: a run that waits for days, an agent that uses too much money, the same failure in several runs, or an approval within seconds. After a day without any work it doesn't start, and costs nothing.

## Security checks on every change

Every change that the Builder makes is checked by the control program, without AI, before anyone is asked to approve it. A new serious finding goes back to the Builder. If it stays, the run waits for you and no pull request is opened.

| What | How | Stops a change when |
| --- | --- | --- |
| Unsafe code and passwords in code | Semgrep, with public rule sets and our own rules in `.factory/scan-rules.yaml` | the change adds a serious one |
| Weak packages | the app's Java, npm and Python packages against OSV, a free public list | the change adds a high or critical one, or one without a rating |
| Licences | `blocked_licences` in `.factory/security.yaml` | a package only allows use in open code |
| Real keys, such as AWS or GitHub | fixed patterns, as before | always. The run stops |

What was wrong before the change stops nothing. It's listed in the run's `09-security-scan.md`, and `09-sbom.json` lists every package with its version.

**A false alarm.** Add it to `accepted` in `.factory/security.yaml`, with the reason and an end date. Only a person changes that file.

**Limits.** Rules can't see everything: a missing check of who may do something is still the Security Reviewer's and your job. For Java, a package that the change adds is checked itself, and what it brings with it shows in the next run. Licences of Python packages aren't known. The public rule sets are free for use inside a company. Selling a scanning service with them needs a licence from Semgrep.

To check a folder yourself:

```
pip install -r requirements-scan.txt   # best in its own environment
PYTHONPATH=src python -m factory scan <folder>
```

## Watching for new weak points

Every morning the workflow **Watch the apps** checks each app's packages against OSV. The first time it only remembers what is there. After that, something newly published goes to agent 13, which makes tickets. Claude is used only when there is something new. It needs `APPS_TOKEN` to read the apps.

## The rules it keeps

- **Money and time:** no agent has a limit of its own on money, turns or time, so none is cut short in the middle of its work. It may work as long as a job on GitHub can last, 4 to 5.5 hours for one try. A small run gets US$150 and 24 hours, a medium one US$600 and 90 hours, and a large one US$2,500 and 240 hours. All runs together get US$5,000 a day. You get a warning at 80%, and at the limit the run stops.
- **Your Claude plan:** when it's used up, the run waits and goes on by itself soon after the limit resets, day or night. In a public repository a job sleeps until then (`wake.yml`). A timer looks too, but GitHub often runs it hours late, so in a private repository the wait can be longer. `/again` tries sooner.
- **Tries:** an agent gets three tries. When the same failure comes back, a person decides.
- **Files:** an agent sees only its own input files, and can hand over only the files on its list.
- **Sources:** every requirement quotes what a person said or accepted, and the program looks the words up. If the team needs a rule that nobody gave, you get it to check. A reviewer has to quote the line that it finds wrong, too.
- **Logins:** the machine that runs an agent can't write to GitHub. The machines that can write have no Claude access.
- **Costs:** a design can use only prices from Amazon's official list, and the program calculates every amount again. Gate 2 shows the monthly cost, and says when it's above your limit.
- **Prototypes:** a prototype is one file that needs no internet. The browser that opens it has no login, and can't reach any other page or file.
- **Code:** agents that run commands do it in a closed box, without internet and without any login. An agent can change only its own part of an app, such as `src/` for agent 9, and never Git's own files. The machine that tests the change has no login at all.
- **Tests:** a change passes only when every test is green, also the hidden ones, and when the tests still reach as much of the code as before. A hidden test that still fails after a second try moves on to the next task, because it may need what that one builds. It has to pass by the last task.
- **Keys:** if an agent writes something that looks like a password or a key, the run stops and throws the change away.
- **Servers:** a release that deletes or replaces data, networks or names, opens a port or gives all rights goes to a person first.
- **Client work:** the person who started a run can't approve its merge. That needs a second approver, and there is none yet. Runs on client apps also wait until the client's permission is recorded in `.factory/apps.yaml`.
- **Reminders:** you get one after 4 hours. After 24 hours it goes to the backup too.
- **Records:** every run and its audit log stay on the branch `factory-runs`. In a public repository anyone can read them. Nothing deletes them. Keep them for 7 years, or for as long as the client's contract says.

Approvers, limits and routes are in `.factory/workflow.yaml`.

## Where things are

| Place | What it holds |
| --- | --- |
| `.factory/` | Settings: approvers, limits, gates, routes and the list of apps |
| `.factory/maps/` | What each app does today. Agent 12 rewrites an app's map from the merged code at the end of a run, and the factory saves it. Change it by hand if somebody changed the app without the factory |
| `.factory/brands/` | How each app looks: colours, type, page frame and labels. Agent 4 follows it, so that people recognise their app |
| `.factory/standards.md` | The tools that you normally build with, and your limit for monthly costs. Please check it once |
| `.factory/prices.yaml` | What cloud services cost in Mumbai. `python3 scripts/update_prices.py` writes it from Amazon's public price list |
| `.factory/screens.md` | How the screens of every product are built, such as sign-in pages, a first page with figures for the owner, and lists with search and pages. Agents add these without being asked |
| `.factory/product-standard.md` | What every product has without anyone asking, such as a way back for a forgotten password, roles that are made in the product, and a history. Agent 2 settles each point for a new product: it goes in, waits for later or doesn't apply, with the reason |
| `src/factory/kit/` | The ready-made parts for prototypes, how to use them, and an example |
| `.factory/rules/` | How we write code, for each language. Agent 9 follows them |
| `.factory/severity.md` | How bad a problem of a running app is, and how fast it gets an answer |
| `roster.yaml` | The 18 agents: model, limits, input files and output files |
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
