# Plan: run the factory with any AI provider

Written on 28 December 2026. **Steps A and B were approved the same day, and later the Amazon Bedrock part of step C and the
GitHub Copilot part of step D. The rest isn't approved.**

## Goal

- The factory works with any supported AI provider, such as Anthropic, GitHub Copilot,
  Amazon Bedrock, Azure AI Foundry, Google and OpenAI.
- You switch the provider in the app.
- For the chosen provider, you choose the model for each agent.
- Each provider has its own connector.
- You set up everything about a provider in the app.
- Each provider has instructions with pictures, so that anyone can set it up.

This is about not depending on one supplier, not only about cost.

## Two things that are chosen

- **Where the model comes from:** the provider, for example Bedrock.
- **What runs the agent:** the program that gives the model its files and tools, for example
  Claude Code or the Copilot command-line tool.

A connector covers one working pair. Today there is one: Claude Code with Anthropic.

| Connector | Runs the agent | Models | Checked in official pages |
| --- | --- | --- | --- |
| Anthropic | Claude Code | Claude | In use today |
| Amazon Bedrock | Claude Code | Claude | [Yes](https://code.claude.com/docs/en/amazon-bedrock) |
| Azure AI Foundry | Claude Code | Claude | [Yes](https://code.claude.com/docs/en/microsoft-foundry) |
| Google Cloud | Claude Code | Claude | [Yes](https://code.claude.com/docs/en/google-vertex-ai) |
| GitHub Copilot | Copilot command-line tool | What your Copilot plan offers | [Yes](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference) |
| Your own model service (Azure OpenAI, Anthropic, or OpenAI-compatible) | Copilot command-line tool | What the service offers | [Yes](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-llm-models) |
| OpenAI, and OpenAI models on Bedrock | Codex command-line tool | OpenAI | [Yes](https://learn.chatgpt.com/codex/non-interactive-mode) |
| Google Gemini | Antigravity command-line tool | Gemini and others it lists | [Yes](https://antigravity.google/docs/cli/headless) |

Other models on Bedrock or Azure that none of these pairs reaches would need a program of our
own to run the agent. That is not in this plan.

## What every connector does

1. Says which settings and logins it needs.
2. Tests the connection.
3. Lists the models you can use.
4. Runs one agent with a chosen model and gets the answer in the factory's form.
5. Holds it to limits: time, turns, and money or credits.
6. Allows only the files and tools the agent may use.
7. Reports what the step used. If the provider doesn't say, the app shows "not reported".
8. Turns the provider's errors into plain words: wrong login, limit reached, model not there.

Claude Code does 5, 6 and part of 4 today. For another program the factory has to do what is
missing, and prove it with tests.

## In the app: Settings → AI providers

- **A card for each provider:** its fields (such as key, region or address), **Save**,
  **Test connection** and **How to set this up**.
- **Active provider:** one choice. A run that has started stays with its provider.
- **Models:** a table of the 17 agents with a model for each, from that provider's list. Three
  quick choices fill it: strongest, balanced, cheapest. Any line can be changed.
- **What has been checked:** for each agent and model, whether it passed the agent's tests.
  Using one that hasn't asks you first.

**Where logins go.** You type them in the app, which saves them as GitHub secrets from your
computer. They are never shown again, never written to a file in the project, and never given to
an agent beyond the login it needs to reach its model. Sign-in without a stored key is preferred
where the cloud offers it. **Test connection** runs on GitHub, because only there can a saved
secret be read.

## Instructions with pictures

One guide for each provider, part of the app itself (`web/src/features/settings/guides.ts`):

- What you need first (account, plan, rights) and what it costs.
- Each step at the provider, with a picture of the screen and the place to click marked.
- Each field in the factory, and where its value comes from.
- How to choose models, how to test, and what the common errors mean.
- How to remove the login again.

The pictures are taken from the real screens while a connector is built. For the provider's own
pages, you sign in or send the screenshots. Account numbers, names and keys are blurred, because
the project is public. A guide is done when a person who didn't build it can follow it.

## Steps

A provider's step is done only with its guide and a successful real test.

| Step | What you get | AI use |
| --- | --- | --- |
| A | The connector design, with Claude moved behind it. Nothing changes for you | None |
| B | The Settings screen: logins, test connection, models for each agent. With Anthropic and its guide | Very little |
| C | Claude on Amazon Bedrock, Azure AI Foundry and Google Cloud. Same program, so the safety box stays | A small test at each |
| D | GitHub Copilot and your own model service, first for the 13 agents that run no commands | Agent tests |
| E | Our own safety box, then the 3 agents that write and run code on other programs. Includes a test that tries to break out | Agent tests |
| F | OpenAI (Codex) and Google Gemini (Antigravity) | Agent tests |

## Built so far (steps A and B, Bedrock and Copilot)

- The connectors are in `src/factory/providers.py`: Anthropic and Amazon Bedrock, both with
  Claude Code. The money limits still use Claude Code's own estimate.
- Bedrock signs in with a Bedrock API key. Sign-in by AWS role, without a stored key, isn't
  built yet.
- The models offered are the three the connector lists, not asked from the provider.
- Each provider has a page of its own in the app, with its setup guide.
- **Not built:** which agent and model passed its tests; a started run staying with its
  provider; the pictures of the providers' own screens.
- Anthropic passed a real connection test on 28 December 2026. Bedrock hasn't been tried
  with a real account, so it isn't done.

### GitHub Copilot

- `src/factory/copilot.py` runs the agents that run no commands. It offers them no shell, web
  or sub-agent tool, undoes any change to a file the agent may not write, and checks the
  form at the end of the answer.
- Agents that run commands stop, or go to Anthropic or Bedrock if you choose so.
- Copilot reports no cost, so the factory's money limits don't count its work.
- It hasn't been tried with a real token, and no agent has passed its tests on it.
- Your own model service (the other half of step D) isn't built.

## Things to know

- A model that passed on one provider may not be as good on another. The agent tests tell.
- Copilot Free picks the model itself. Choosing a model for each agent needs a paid plan or your
  own model service.
- Switching never happens by itself. If a provider refuses or reaches its limit, the run waits
  and says why.
- Prices differ. Where a provider doesn't report cost, the money limit can't protect you, so the
  app limits time and number of steps instead.
- Your requests and code go to the provider you choose. For client work, use only providers the
  client allows.

## What you do yourself

Create the accounts and keys, accept the provider's terms, and type the logins into the app.
Don't paste them in a chat.

## For you to decide

| Question | My suggestion |
| --- | --- |
| Start with which steps? | A and B |
| Which provider after Anthropic? | Whichever you already have an account for: AWS, Azure or Copilot |
| Which stays the default? | Anthropic, until another passes the same tests |
