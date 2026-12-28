# Set up Anthropic (Claude)

Anthropic is the provider that the factory uses unless you choose another. You need one of two
logins. **Never paste a login into a chat, a file or a request.**

## Which login

| Login | You need | What it costs |
| --- | --- | --- |
| Claude plan token | A paid Claude subscription | Counts against your plan's limits |
| API key | An account in the Claude Console with credit | Paid for what you use |

One is enough. If you add both, check in the Claude Code documentation which one is used.

Both are saved on the same screen. Open **AI providers** in the menu at the top:

![The menu, with AI providers marked](images/anthropic-menu.png)

## Claude plan token

1. Install Claude Code on your computer, if you don't have it.
2. In a terminal, run `claude setup-token` and follow what it says. It prints a long token.
3. In the factory app, open **AI providers**.
4. Paste the token into **Claude plan token** and press **Save Claude plan token**. The line
   then says **Saved**.

   ![The box for the Claude plan token](images/anthropic-token.png)

## API key

1. Open <https://platform.claude.com> and sign in.
2. Make a new API key, and copy it. It is shown only once.
3. In the factory app, open **AI providers**, paste it into **API key** and press **Save API key**.

   ![The box for the API key](images/anthropic-key.png)

## If the app can't save it

The app saves a login with GitHub's `gh` command. Run `gh auth login` once on your computer,
then reload the page. Or add it on GitHub yourself: your factory's repository, **Settings**,
**Secrets and variables**, **Actions**, **New repository secret**, with the name
`CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY`.

## Test it

![Test connection, after a test that passed](images/anthropic-test.png)

Press **Test connection**. It asks Claude one tiny question on GitHub, which costs a few cents
of the plan or key. After a few minutes, reload: the card says **the login works** or
**it failed**. The reason for a failure is in GitHub, under **Actions**, in
**Test the AI provider**.

| What it says | What to do |
| --- | --- |
| Claude access isn't set up yet | No login is saved. Save one |
| Claude refused the login | It is wrong or has expired. Make a new one |
| The plan is used up | Wait until the limit resets |

## Choose models

Under **Provider and models**, pick a model for each agent, or use **Usual models**,
**All cheapest** or **All strongest**, then **Save**. An agent with another model than its usual
one hasn't passed its tests with it.

![Provider and models, with a model for each agent](images/anthropic-models.png)

## Remove a login

On GitHub: **Settings**, **Secrets and variables**, **Actions**, then delete the secret. Also
revoke the token or key where you made it.

*Pictures of the terminal and of the Claude Console are still to be added.*
