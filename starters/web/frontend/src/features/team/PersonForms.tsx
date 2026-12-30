import { useRef } from "react";
import { post, put } from "../../api/client";
import type { TeamLine } from "../../api/types";
import { FormPanel, type Field } from "../../kit/FormPanel";
import { ROLES } from "./TeamPage";

interface Props {
  onClose: () => void;
  onDone: (told: string) => void;
}

const SHORTEST = 12;

const temporary = (hint: string): Field => ({
  name: "temporaryPassword",
  title: "Temporary password",
  type: "password",
  autoComplete: "new-password",
  hint: `At least ${SHORTEST} characters. ${hint}`,
  check: (value) =>
    [...value].length < SHORTEST ? `At least ${SHORTEST} characters. This has ${[...value].length}.` : undefined,
});

const mail = (value: string) => (/^\S+@\S+\.\S+$/.test(value.trim()) ? undefined : "This isn't a whole email address.");

export function AddPerson({ onClose, onDone }: Props) {
  const name = useRef("");
  return (
    <FormPanel
      title="Add a person"
      text="They sign in with their email and the temporary password."
      fields={[
        { name: "name", title: "Name" },
        { name: "email", title: "Email", type: "email", check: mail },
        { name: "role", title: "Role", type: "select", options: ROLES, hint: "Admins look after people and see the history." },
        temporary("The person changes it at the first sign-in."),
      ]}
      save="Add person"
      onSave={(values) => {
        name.current = values.name?.trim() ?? "";
        return post("/api/team", { ...values, email: values.email?.trim() });
      }}
      onDone={() => onDone(`${name.current} is added`)}
      onClose={onClose}
    />
  );
}

export function ChangePerson({ person, me, onClose, onDone }: Props & { person: TeamLine; me: boolean }) {
  const version = useRef(person.version);
  return (
    <FormPanel
      title={`Change ${person.name}`}
      text={person.email}
      fields={[
        { name: "name", title: "Name" },
        {
          name: "role",
          title: "Role",
          type: "select",
          options: ROLES,
          hint: "With another role, they have to sign in again.",
          locked: me ? "Another admin has to change your own role." : undefined,
        },
      ]}
      values={{ name: person.name, role: person.role }}
      save="Save"
      onSave={(values) => put(`/api/team/${person.id}`, { ...values, version: version.current })}
      onMine={(current) => {
        version.current = (current as TeamLine).version;
      }}
      onDone={() => onDone("Saved")}
      onClose={onClose}
    />
  );
}

/** For a forgotten password or a lost phone: the person starts again. */
export function ResetSignIn({ person, onClose, onDone }: Props & { person: TeamLine }) {
  return (
    <FormPanel
      title={`Reset sign-in of ${person.name}`}
      text="For a forgotten password or a lost phone. They are signed out everywhere."
      fields={[temporary("At the next sign-in they choose their own and set up their phone again.")]}
      save="Reset sign-in"
      onSave={(values) => post(`/api/team/${person.id}/reset-sign-in`, values)}
      onDone={() => onDone(`The sign-in of ${person.name} is reset`)}
      onClose={onClose}
    />
  );
}
