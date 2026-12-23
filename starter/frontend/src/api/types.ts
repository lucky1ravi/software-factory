export type Role = "ADMIN" | "MEMBER";

export type NextStep = "NEW_PASSWORD" | "SET_UP_CODE" | "CODE";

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

export interface HistoryLine {
  id: number;
  who: string;
  action: string;
  subject: string;
  when: string;
}
