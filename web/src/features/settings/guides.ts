/** How to set up each provider. The app is where these are read, so they are kept here. */

export interface GuideStep {
  title: string;
  lines: string[];
  command?: string;
  link?: { href: string; label: string };
  picture?: { src: string; alt: string };
}

export interface Guide {
  needs: string[];
  steps: GuideStep[];
  notes: string[];
  problems: { says: string; todo: string }[];
}

const TEST_STEP: GuideStep = {
  title: "Test the connection",
  lines: [
    "Press Test connection. It asks one tiny question on GitHub, which costs a few cents.",
    "The result appears here in a few minutes. Press Refresh to look again.",
  ],
  picture: { src: "/assets/guides/test.png", alt: "Connection test, after a test that passed" },
};

const USE_STEP: GuideStep = {
  title: "Choose it and its models",
  lines: [
    "Open Provider and models in the menu at the side.",
    "Pick the provider in use, then a model for each agent, and press Save.",
  ],
  picture: { src: "/assets/guides/models.png", alt: "Provider and models" },
};

export const GUIDES: Record<string, Guide> = {
  anthropic: {
    needs: ["One of these: a paid Claude subscription, or an account in the Claude Console with credit."],
    steps: [
      {
        title: "Make a plan token (subscription)",
        lines: ["Install Claude Code, then run this in a terminal and follow what it says."],
        command: "claude setup-token",
      },
      {
        title: "Or make an API key (pay per use)",
        lines: ["Sign in to the Claude Console, make a key and copy it. It is shown only once."],
        link: { href: "https://platform.claude.com", label: "Open the Claude Console" },
      },
      {
        title: "Save it here",
        lines: ["Paste it into its box under Sign in, and press Save. The box then says Saved."],
        picture: { src: "/assets/guides/anthropic-signin.png", alt: "The Sign in part of the Anthropic page" },
      },
      TEST_STEP,
      USE_STEP,
    ],
    notes: ["A plan token counts against your plan's limits. An API key is paid for what you use."],
    problems: [
      { says: "Claude access isn't set up yet", todo: "No login is saved. Save one." },
      { says: "Claude refused the login", todo: "It is wrong or has expired. Make a new one." },
      { says: "The plan is used up", todo: "Wait until the limit resets." },
    ],
  },
  bedrock: {
    needs: [
      "An AWS account with billing set up.",
      "Permission to use Amazon Bedrock and to make a Bedrock API key.",
    ],
    steps: [
      {
        title: "Ask for access to Claude",
        lines: [
          "In the Amazon Bedrock console, open the Model catalog, pick an Anthropic model and send the use case form.",
          "You do this once for each AWS account. Access is granted straight after you send it.",
        ],
        link: { href: "https://console.aws.amazon.com/bedrock/", label: "Open Amazon Bedrock" },
      },
      {
        title: "Make a Bedrock API key",
        lines: [
          "In the same console, choose API keys in the menu at the left. On the Long-term API keys tab, choose Generate long-term API keys, pick when the key expires, and copy it.",
          "A short-term key lasts 12 hours at most, so the factory needs a long-term one.",
          "AWS recommends long-term keys only for trying things out.",
        ],
        link: {
          href: "https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys-generate.html",
          label: "AWS's page on API keys",
        },
      },
      {
        title: "Save the key and your region here",
        lines: [
          "Paste the key under Sign in and press Save.",
          "Under Connection settings, set your AWS region and press Save settings.",
          "Change the model IDs only if your account uses others.",
        ],
        picture: { src: "/assets/guides/bedrock-signin.png", alt: "The Sign in and Connection settings parts of the Amazon Bedrock page" },
      },
      TEST_STEP,
      USE_STEP,
    ],
    notes: [
      "The usual IDs start with global, so a request may be processed in any AWS region. If your data must stay in one area, use that area's IDs, such as ones that start with us.",
      "The Architect uses Claude Opus 5.6. Bedrock refuses it unless your account keeps data for AWS's review, or is confirmed for no data retention. Else give the Architect another model.",
      "Your requests and code go to your AWS account. For client work, use only providers the client allows.",
    ],
    problems: [
      { says: "Amazon Bedrock isn't set up yet", todo: "No API key is saved. Save one." },
      {
        says: "Amazon Bedrock refused the request",
        todo: "The key is wrong or expired, or the account has no access to the model. Check both, and the region.",
      },
    ],
  },
};
