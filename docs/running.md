# How to run the software factory

There are three parts. The agents always run on **GitHub**. You watch and approve them in the app, which runs on **your computer** or **on the web** (your own AWS account). You need GitHub and one of the two apps, not both.

| I want to | Go to |
| --- | --- |
| Set up the factory (once) | [1. GitHub](#1-github-where-the-agents-run) |
| Use the screens on my own computer | [2. Your computer](#2-the-app-on-your-computer) |
| Open the screens from anywhere, also on a phone | [3. The web](#3-the-app-on-the-web-your-aws-account) |
| Change or test the factory itself | [4. For developers](#4-for-developers) |

**Never paste a token or key in an issue, a file or a chat.**

## 1. GitHub: where the agents run

This is done for `lucky1ravi/software-factory`. You only need it again for a copy of this repository.

1. Merge the first pull request. GitHub then makes the label `factory` by itself.
2. On your own computer, run `claude setup-token` in a terminal, and approve it in the browser. This needs [Claude Code](https://code.claude.com/docs/en/setup) and a paid Claude plan. The token that it prints works for one year.
3. In this repository, open **Settings → Secrets and variables → Actions** and choose **New repository secret**. Name it `CLAUDE_CODE_OAUTH_TOKEN` and paste the token there. Never put it in an issue, a file or a chat. Everything that the agents do counts towards your Claude plan.
4. Open **Actions → Test an agent → Run workflow**. It gives agent 1 its 30 test requests and shows the score.
5. The agents 7 to 12 read an app's code and open pull requests in its repository. For that, make a [fine-grained token](https://github.com/settings/personal-access-tokens/new) for the repositories of your apps only, with the permissions **Contents** and **Pull requests**, both "Read and write", and **Actions** "Read-only". With the last one, the approval screen can say how the app's own tests on GitHub ended. Save it as the secret `APPS_TOKEN`, in the same place as in step 3. Until then, a run waits before agent 7 and says so.
   Optional: give one app a token of its own, for that repository only and with the same three permissions, and save it as `APPS_TOKEN_` followed by the repository's name in capitals, with `_` for every other character (`you/bench-tracker` gives `APPS_TOKEN_BENCH_TRACKER`). The factory then uses it when it changes that app, and `APPS_TOKEN` for the rest. Once every app has its own, `APPS_TOKEN` is still needed to read apps together (**Watch** and **Apps together**) and to make new ones.
6. To let the factory make a new product's repository by itself, give `APPS_TOKEN` **All repositories**, with **Administration**, **Contents**, **Pull requests** and **Workflows** set to "Read and write". Such a key can also delete repositories, so it belongs only in GitHub's secrets. If you would rather not, keep the key to chosen repositories: make each new repository yourself (empty; public or private, as you chose for the app), add it to the key with Contents, Pull requests and Workflows, and press **Create the app**.
7. Optional: a Teams message when a run waits for you. In Teams, open the channel's **… → Workflows** and add **Post to a channel when a webhook request is received**. Save the address that it shows as the secret `TEAMS_WEBHOOK`. Keep the address private: anyone who has it can post to the channel. The message names the run and what it waits for, with a link, and nothing else. For email, GitHub's own notifications for the run's issue already reach you.

To give work without the app, open **Issues → New issue → Request**. Reply to the agents on that issue; the [replies are listed in the README](../README.md#use-it).

## 2. The app on your computer

Only your computer can reach it.

1. Install [Python](https://www.python.org/downloads/) 3.11 or newer, once.
2. Get the repository: clone it, or on its GitHub page choose **Code → Download ZIP** and unpack it.
3. Windows: double-click `start-app.bat`. Mac or Linux: run `./start-app.sh`. The first start takes a minute or two, then your browser opens.
4. The first time, the app asks for a key. Make a [fine-grained token](https://github.com/settings/personal-access-tokens/new) for this repository only, with **Contents** "Read-only", and **Issues** and **Actions** "Read and write". To attach files to a request, the app needs **Contents** "Read and write" instead. That also lets the key change the factory's code, so give it only if you attach files, and keep the key to yourself. Paste it into the app. It's kept in your computer's password store.

To look around without a key: `start-app.bat --demo` or `./start-app.sh --demo`. The runs you see then are made up, and nothing is sent anywhere.

## 3. The app on the web (your AWS account)

The same screens on AWS's free `cloudfront.net` address. Only the GitHub accounts that you allow get in.

You need Python (as above) and the [AWS command line](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html).

1. Get the latest code: `git pull` in the repository's folder. If Git on Windows says `Unsupported SSL backend`, use `git -c http.sslBackend=schannel pull`.
2. Run `aws login` and sign in to **your own** AWS account.
3. Windows: double-click `publish-web.bat`. Mac or Linux: `python3 deploy/publish.py`. It shows which account you're signed in to. **If that isn't your own account, don't type `yes`.** The first time takes about 10 minutes.
4. Open the address that it prints, and sign in with a GitHub key like the one in part 2. The browser keeps it, encrypted, for 7 days, so save it in your password manager. After 5 failed sign-ins from one address, the app refuses more from it for 15 minutes. The **Agents and gates** page shows which build is running.

**What it is:** one Lambda function in Mumbai with CloudFront in front of it (`deploy/app.yaml`). There is no database and no stored password or key.

**Cost:** for one person it stays within AWS's [always-free amounts](https://aws.amazon.com/free/serverless); only the few stored files can cost some cents a month. If you give an email address when publishing, AWS writes to you if the account costs more than US$5 in a month.

**Bring it up to date:** repeat steps 1 to 3. Do this also after you change `.factory/` or `agents/`, because the web app carries its own copy of them.

**Remove it:** in the AWS console, delete the CloudFormation stack `software-factory-app` in Mumbai, then the S3 bucket whose name starts with `software-factory-app-`.

## 4. For developers

### The app's code

The screens are written in React (folder `web/`) and the server in Python (`src/factory/web/`). The built screens are kept in the repository, so running the app needs no Node. After a change to `web/`, run `npm ci`, `npm test` and `npm run build` there, and commit the result.

### The factory's own tests

They use no Claude. On Linux, `uv run pytest` runs them. On Windows or a Mac some of them can't run, so run them in Docker, where ten containers work side by side:

```bash
scripts/tests.sh                         # all of them
scripts/tests.sh quick                   # all but the one file that opens hundreds of pages in a browser
scripts/tests.sh tests/base/test_a.py    # only these files
AT_ONCE=4 scripts/tests.sh               # fewer containers, for a small computer
```

On a computer with twelve processors, all of them take about four and a half minutes, and `quick` about two. The first run builds an image with Linux, the packages and a browser, which takes some minutes more. The tests run on your last commit plus what you changed in files that git knows, so name a new file to git with `git add` first. Two tests that need PostgreSQL are left out there. GitHub runs every test on each pull request.

### Run the agents on your own computer

This is tested on Linux. You need [uv](https://docs.astral.sh/uv/), Claude Code, Google Chrome and the program `bubblewrap`. Set the token from part 1 as `CLAUDE_CODE_OAUTH_TOKEN` in the same terminal.

Claude Code then leaves empty files in your home folder, such as `.bash_profile`. Delete the empty ones afterwards, because an empty `.bash_profile` hides your own `.profile`.

```bash
uv run pytest
uv run factory start 0001-my-test --request request.md --by lucky1ravi
uv run factory run 0001-my-test
uv run factory do 0001-my-test "/approve gate-1" --by lucky1ravi
```

## Records in PostgreSQL (optional)

For searching and reporting, copy the records into any PostgreSQL. Git stays the truth, so the copy can be loaded again at any time. Start one on your computer with Docker, then load:

```
docker run -d --name factory-db -e POSTGRES_PASSWORD=choose-one -p 127.0.0.1:5432:5432 postgres:16
git fetch origin factory-runs && git worktree add records origin/factory-runs
pip install "psycopg[binary]"
set DATABASE_URL=postgresql://postgres:choose-one@localhost/postgres     (Mac or Linux: export ...)
set PYTHONPATH=src
python -m factory --records records/.factory/runs db-load
```

The tables are `runs`, `attempts`, `approvals`, `events` and `lessons`, with two ready views: `agent_numbers` and `app_months`. A database on AWS would cost money, so nothing is created there.

