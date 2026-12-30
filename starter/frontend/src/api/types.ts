export type Role = "ADMIN" | "MEMBER";

export type NextStep = "NEW_PASSWORD" | "SET_UP_CODE" | "CODE";

/** What the sign-in screen offers. `next` is the step that a company sign-in left open. */
export interface SignInOptions {
  passwordReset: boolean;
  companySignIn: boolean;
  next: NextStep | null;
}

/** Recovery codes come only when a phone was just set up. */
export interface SignedIn {
  recoveryCodes: string[];
}

export interface Me {
  name: string;
  email: string;
  role: Role;
}

export interface Member {
  id: string;
  email: string;
  name: string;
  role: Role;
  active: boolean;
}

/** One line in the list of people. `version` goes back with every change. */
export interface TeamLine extends Member {
  version: number;
  added: string;
}

/** One page of a long list, as the server cuts it. */
export interface PageOf<T> {
  rows: T[];
  found: number;
  total: number;
  page: number;
  size: number;
  counts: Record<string, number>;
}

export interface HistoryLine {
  id: number;
  who: string;
  action: string;
  subject: string;
  when: string;
}
