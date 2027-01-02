export interface Me {
  login: string;
  approver: boolean;
  gates: string[];
}

export interface Mark {
  kind: string;
  state: string;
  label: string;
  app?: string | null;
}

export interface PlannedModule {
  id: string;
  name: string;
  release: number | null;
  request: string;
  state: "done" | "needs_you" | "under_way" | "starting" | "stopped" | "not_started";
  run_id: string | null;
  waits_for: string[];
  scope_in: string[];
  scope_out: string[];
  done_when: string[];
  doing: string;
  spent_usd: number;
  open_faults: number;
  finished_at: string | null;
  designed: boolean;
  /** The tracker. Milestones of one wave don't need each other. */
  wave?: number;
  requirements?: number;
  tasks_done?: number;
  tasks_all?: number;
  approvals?: number;
  needs_from_you?: string[];
  estimate_usd?: number | null;
  hours?: number;
  estimate_hours?: number | null;
  /** It changed requirements of the product, so the plan may need a look. */
  changed_product?: boolean;
}

export interface PlannedProduct {
  app: string;
  plan_run: string;
  app_exists: boolean;
  planned_at: string | null;
  /** False while the design of what all milestones share isn't approved yet. */
  ready?: boolean;
  modules: PlannedModule[];
}

export interface Summary {
  id: string;
  issue: number | null;
  title: string;
  app: string | null;
  type: string | null;
  status: string;
  waiting: string | null;
  since: string | null;
  needs_you: boolean;
  working_on: string;
  headline: string;
  spent_usd: number;
  held_usd: number;
  limit_usd: number;
  steps_done: number;
  steps: number;
  started_at: string;
  started_by: string;
  track: Mark[];
  finished_at?: string | null;
}

export interface RunsPage {
  rows: Summary[];
  total: number;
  page: number;
}

export interface ProductSummary {
  name: string;
  open: number;
  finished: number;
  needsYou: number;
  fixes: number;
  /** The run that has waited longest for a person. */
  next: { id: string; title: string } | null;
  lastActivity: string;
  spentUsd: number;
}

export interface Home {
  me: Me;
  /** What is not over, and what finished last. The rest is read a page at a time. */
  runs: Summary[];
  counts: { needs_you: number; under_way: number; done: number; stopped: number };
  spent_usd: number;
  starting: { issue: number; title: string; since: string }[];
  busy: number[];
  stopped_by: string | null;
  stopped_why: string | null;
  today_usd: number;
  day_usd: number;
  public?: boolean;
  warn_at: number;
  months: { month: string; usd: number }[];
  damaged: Record<string, string>;
}

export interface Step {
  kind: string;
  label: string;
  number: number | null;
  task: string | null;
  state: string;
  tries: number;
  usd: number;
  since?: string;
  app?: string | null;
}

export interface RunDocument {
  name: string;
  title: string;
  group: string;
  new: boolean;
  since?: "" | "new" | "changed" | "same";
}

export interface Question {
  number: number;
  question: string;
  suggested: string;
  choices: string[];
  many: boolean;
}

export interface Actions {
  approve: string | null;
  send_back: string | null;
  send_back_to: { agent: string; label: string }[];
  answer: boolean;
  again: boolean;
  advice_needed: boolean;
  resume: boolean;
  needs_app_name: boolean;
  create_app: boolean;
  stop: boolean;
  limit: boolean;
  change: boolean;
  /** The design documents can be written now, for a request that began without them. */
  documents: boolean;
}

export interface Why {
  happened: string;
  choices: { name: string; does: string }[];
  routine: boolean;
}

/** A point that needs a person's judgement. The first choice keeps it as it is. */
export interface DecisionPoint {
  title: string;
  now: string;
  why: string;
  choices: { choice: string; means: string; change: string }[];
  about: string[];
  screen?: string;
}

export interface Target {
  topic: string;
  target: string;
  measured: string;
  assumed: boolean;
  /** What the agents assumed here, unless the target says the same word for word. */
  note: string;
}

/** A small rule that an agent filled in. `text` is the whole of it. */
export interface Rule {
  text: string;
  title: string;
  parts: string[];
  /** The whole of it as a person reads it, where that isn't `text`. */
  plain?: string;
}

export interface Theme {
  title: string;
  about: string;
  rules: Rule[];
  /** Points that nobody decided, and not small rules. */
  undecided: boolean;
}

/** Something that is wrong and still in, with every report of it. */
export interface Fault {
  texts: string[];
  title: string;
  more: string;
  /** The sentences that only the other reports of it have. */
  also: string[];
  /** The reviewer asked for it to be put right. */
  open: boolean;
  /** The screen of the prototype that shows it, or empty if it isn't about one. */
  screen: string;
  /** Nobody had seen it when a gate was approved the last time. */
  new: boolean;
  /** The reports as a person reads them, where they aren't `texts`. */
  plain?: string[];
}

/** One thing that products like this one are expected to have, and how it stands. */
export interface Basic {
  /** What it is, in a few words and in full. */
  name: string;
  expected: string;
  area: string;
  state: "built" | "decided" | "later" | "unfit" | "out" | "open";
  /** The decision, the reason why not, or the requirements that build it. */
  words: string;
  /** Which of the questions is about it. -1 if none is. */
  ask: number;
}

/** Something about these things that needs a word from a person. */
export interface BasicAsk extends Omit<Basic, "ask"> {
  /** Nobody said it, the reviewer doesn't believe it, or nobody dealt with it. */
  why: "assumed" | "doubted" | "open";
  /** What the reviewer says, for a person: one sentence, and the rest. */
  title: string;
  more: string;
  /** The same as the agents wrote it, and where it stands. Both are for the agents. */
  texts: string[];
  place: string;
}

/** How a product stands against the list of what every product has. */
export interface Basics {
  /** One of these things, to say what kind of thing they are. Empty if none fits. */
  example: string;
  points: Basic[];
  /** What is said about the product itself, which decides what it needs. */
  product: Basic[];
  asks: BasicAsk[];
  /** These are the share of one part of a planned product, and not everything such a product has. */
  part: boolean;
}

/** What to look at before a gate, sorted by how much it needs a person. */
/** One piece of a product that is built in several. */
export interface Milestone {
  id: string;
  name: string;
  /** What a person can do when it is finished. */
  done_when: string[];
  has: string[];
  not_yet: string[];
  /** The milestones that it builds on. */
  needs: string[];
  requirements: number;
  /** Milestones of one wave don't need each other. 0 if unknown. */
  wave?: number;
  /** What the person must give before it can be built. */
  needs_from_you?: string[];
}

export interface Review {
  decisions: DecisionPoint[];
  targets: Target[];
  faults: Fault[];
  themes: Theme[];
  /** Only at the first gate of a new product. */
  basics?: Basics | null;
  /** Only at the first gate of a product that is too large to build in one go. */
  milestones?: Milestone[];
}

export interface Detail {
  review: Review;
  why?: Why | null;
  /** The app that the request form asked for, while there is none yet. */
  new_app?: { name: string; kind: string; private?: boolean } | null;
  summary: Summary;
  steps: Step[];
  tasks: { id: string; title: string; app?: string | null }[];
  documents: RunDocument[];
  actions: Actions;
  question: string;
  questions: Question[];
  /** What the product has to reach, and what nobody said. */
  targets: string[];
  assumptions: string[];
  notes: string[];
  open_points: string[];
  left_over: string[];
  pulls: Record<string, string>;
  /** The one of them that this decision is about, or empty. */
  pull: string;
  /** The folder of the app in hand, for a run that changes several. */
  part: string;
  app_tests: { result: string; text: string } | null;
  minutes_used: number;
  minutes_limit: number;
  log: { at: string; by: string; what: string }[];
  seen: string;
  agents: { agent: string; label: string }[];
  feedback: boolean;
}

export interface Lesson {
  id: string;
  agent: string;
  agent_title: string;
  app: string | null;
  kind: "avoid" | "keep";
  text: string;
  said: string;
  by: string;
  at: string;
  run_id: string;
  status: "waiting" | "approved" | "rejected";
  where: string;
  everywhere: boolean;
  client: boolean;
  repeats: number;
  never: string;
  always: string;
  like: string;
  like_text: string;
  doubts: string[];
  examples: number;
  test: "" | "ready" | "passed" | "failed";
  test_note: string;
}

export interface KnownMistake {
  id: string;
  rule: string;
  source: string;
  url: string;
  agents: { name: string; title: string }[];
  every_agent: boolean;
  on: boolean;
}

export interface Message {
  id: number;
  by: string;
  factory: boolean;
  at: string;
  body: string;
}

export interface RunView {
  detail: Detail;
  messages: Message[];
  busy: boolean;
  current: boolean;
}

export interface RunFile {
  name: string;
  kind: "markdown" | "text" | "patch" | "page" | "image";
  content: string;
  /** For a document: version, status and approvals, for a printed copy. */
  control?: [string, string][];
  /** For a document: its drawings as pictures, by the name that the text gives them. */
  pictures?: Record<string, string>;
}

export interface AppInfo {
  name: string;
  about: string;
  has_code: boolean;
  /** It was made from a starter, so it can take the starter's later fixes. */
  starter?: boolean;
}

/** What a new product can be made from. */
export interface Starter {
  id: string;
  title: string;
  picture: string;
  in_short: string;
  cost: string;
  runs: string;
  good_for: string[];
  not_for: string[];
  stack: { part: string; tool: string; does: string; version: string }[];
  ready: { title: string; text: string }[];
  missing: string[];
  /** The command that starts it on a computer. */
  start: string;
  folder: string;
  /** It can't be picked in a request: a developer starts it. */
  by_hand: boolean;
  /** Null when nobody keeps count. */
  products: string[] | null;
}

/** One agent's numbers over all runs. */
export interface Score {
  steps: number;
  first_time: number;
  sent_back: number;
  crashed: number;
  usd: number;
  repeated: number;
}

export interface FactorySettings {
  version: string;
  agents: {
    number: number;
    title: string;
    model: string;
    usd: number;
    minutes: number;
    score: Score | null;
  }[];
  gates: { name: string; title: string }[];
  approvers: string[];
  backup: string[];
  day_usd: number;
  runs: Record<string, { usd: number; hours: number }>;
}

export interface Estimate {
  size: string;
  runs: number;
  limit_usd: number;
  limit_hours: number;
  past: { usd: number; usd_low: number; usd_high: number; agent_minutes: number; hours: number } | null;
}

export interface ConnectOptions {
  rules: string[];
  private: boolean;
  may: boolean;
}

export interface Report {
  id: number;
  at: string;
  body: string;
}

export interface Release {
  /** Empty when no release of this app to this place has succeeded. */
  version: string;
  at: string;
  uat: "passed" | "failed" | "";
  newer: "under way" | "failed" | "";
}

export interface AppReleases {
  name: string;
  readable: boolean;
  where?: { staging?: Release; production?: Release };
  /** It has releases, made before their names said what they did. */
  unknown?: boolean;
}

export interface PastRelease {
  version: string;
  sha: string;
  environment: "staging" | "production";
  at: string;
  result: "released" | "failed" | "not released" | "under way";
  uat: "passed" | "failed" | "";
  url: string;
}

export interface ReleaseHistory {
  readable: boolean;
  releasable: boolean;
  unknown: boolean;
  /** There are older releases than the ones that were read. */
  more: boolean;
  repo: string;
  rows: PastRelease[];
}

export interface Ownership {
  teams: { name: string; members: string[] }[];
  products: Record<string, { owner: string; team: string }>;
  /** The products of the person who looks: their own, and their teams'. */
  mine: string[];
  editable: boolean;
  public: boolean;
}

export interface Ticket {
  issue: number;
  title: string;
  body: string;
  at: string;
  taken: boolean;
}

export interface Setup {
  ready: boolean;
  problem: string;
  /** True when the app runs on the web and not on your own computer. */
  web: boolean;
}

export type CommandName = "approve" | "send-back" | "change" | "answer" | "again" | "stop" | "resume" | "limit" | "new-app" | "documents";

export interface Decision {
  command: CommandName;
  seen: string;
  text?: string;
  gate?: string;
  agent?: string;
}

export interface Provider {
  id: string;
  name: string;
  about: string;
  settings: { name: string; label: string; help: string; default: string; value: string; options: [string, string][] }[];
  logins: { name: string; label: string; help: string; saved: boolean | null }[];
  models: { id: string; name: string }[];
  test: { conclusion: string; at: string } | null;
}

export interface ProviderSettings {
  active: string;
  may: boolean;
  can_save_logins: boolean;
  secrets_page: string;
  providers: Provider[];
  agents: { name: string; title: string; usual: string; model: string }[];
}
