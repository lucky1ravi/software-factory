# The factory against the ten main risks for AI agents

The list is the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/).
Checked against the code on 25 December 2026, by Claude. It is not an audit by a person.

| Risk | What covers it here | What is missing |
| --- | --- | --- |
| ASI01 A stranger's text changes what an agent does | Only the owner and invited people start or steer a run. Every agent's instructions say that the files are information, not orders. No agent can browse or search the web. A person approves at the gates. Some test cases carry orders from strangers. | Attack tests (`attacks.yaml`) cover the intake, the Product Analyst, the Security Reviewer, the Verifier, the Builder, the Project Starter, Operate & Maintain, the Spec Critic, the Prototype Builder, the Architect, the Test Designer and the product planner; the last eight are written and not yet run. The other agents, which don't read attached files, have none. Attached files and linked pages are read by agents, so an order hidden in them relies on the instructions and the gates. |
| ASI02 An agent misuses a tool | Each agent has its own short list of what it may read and write. Commands run only for agents that work with code, in a box with no network. A change outside the files an agent may change stops the run. Money, time and turn limits. | The limits are per run and per day, not per month. |
| ASI03 Stolen or borrowed rights | The machine that runs an agent has read access only, and never gets the token for the app repositories. A session gets only the listed environment variables. Output is scanned for keys and passwords. An app can have a token of its own (`APPS_TOKEN_<NAME>`), which is then used for every change to it (`running.md`, step 5). | Until a person makes those, one `APPS_TOKEN` opens every app repository the factory serves. |
| ASI04 A tool or package that was tampered with | Outside actions are pinned by commit, Python packages by hash, Claude Code by version. Agents get no plugins or outside tool servers. New apps list their packages (SBOM) and check them for weak points. | The npm packages of the factory's own screens are held by the lock file only. The model itself is trusted. |
| ASI05 Unsafe code runs | Agents' commands are boxed. The app's tests run on a fresh machine without logins or secrets. Code is scanned. A person approves before it is merged. | Semgrep and the Security Reviewer can miss things. A penetration test by people is still needed before client launch. |
| ASI06 Poisoned memory | A lesson counts only after a person approves it, and can't switch off a check. Known mistakes change by pull request. Every step's files are kept. | Anyone with write access to the repository can change the records branch. Records are not signed. An app's description is written by agent 12 and saved without a person's approval; later agents read it. A program checks its shape and size, and each change is its own commit. |
| ASI07 Agents' messages are forged | Agents don't talk to each other. The program passes files, checks each agent's form, and knows which step it asked for. | As ASI06: write access to the repository is trusted. |
| ASI08 One error spreads | Fixed checks after every step, a second agent that didn't write the change, gates, a limit on tries, and a stop button. | An error that all agents and the person miss still spreads. |
| ASI09 People trust agents too much | Gates show open points and risks first. The auditor reports approvals that were faster than reading. Two people can be required. | Two-person approval is off until you name the gates. |
| ASI10 An agent goes its own way | It can't merge, release or change its own instructions. Only the program moves a run, and every move is logged. The auditor reads the log each day. | The auditor's findings have no automatic stop. |

## What to do first

1. **The factory's repository is public.** So every request, attached file, link, document and
   record in it can be read by anyone. Don't put client material in a request. For client
   work, make the repository private first; GitHub Actions then needs billing on your account.
2. Make each app its own token (`running.md`, step 5). The factory takes them by itself.
3. Run the attack tests that were never run: Builder, Project Starter, Operate &
   Maintain, Spec Critic, Prototype Builder, Architect, Test Designer and product planner
   (**Actions**, **Test an agent**, set `attacks`). They use your Claude limit.
4. Turn on two-person approval once two people may approve.
