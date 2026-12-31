import { useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { post } from "../../api/client";
import type { Role, TeamLine } from "../../api/types";
import { Confirm } from "../../kit/Confirm";
import { DataTable, type Column } from "../../kit/DataTable";
import { useKit } from "../../kit/Kit";
import { Action, Badge, Head, Person } from "../../kit/parts";
import { photoAt } from "../../kit/photo";
import { AddPerson, ChangePerson, ResetSignIn } from "./PersonForms";

export const ROLES: [Role, string][] = [
  ["MEMBER", "Member"],
  ["ADMIN", "Admin"],
];

type Open = { what: "add" } | { what: "change" | "reset" | "off"; person: TeamLine } | null;

export function TeamPage({ myEmail }: { myEmail: string }) {
  const { tell } = useKit();
  const queries = useQueryClient();
  const [open, setOpen] = useState<Open>(null);
  const close = () => setOpen(null);
  const again = () => queries.invalidateQueries({ queryKey: ["team"] });
  const done = (text: string, undo?: () => void) => {
    close();
    tell(text, { undo });
    void again();
  };
  const switchOn = async (person: TeamLine) => {
    try {
      await post(`/api/team/${person.id}/activate`);
      tell(`${person.name} can sign in again`);
    } catch (error) {
      tell(error instanceof Error ? error.message : "That didn't work. Try again.", { icon: "warning" });
    }
    await again();
  };
  const columns: Column<TeamLine>[] = [
    {
      title: "Person",
      sort: "NAME",
      show: (p) => <Person name={p.name} line={p.email === myEmail ? `${p.email} · you` : p.email} photo={photoAt(p.photo)} />,
    },
    { title: "Role", sort: "ROLE", show: (p) => (p.role === "ADMIN" ? "Admin" : "Member") },
    { title: "Added", sort: "ADDED", show: (p) => (
        <span style={{ whiteSpace: "nowrap" }}>
          {new Date(p.added).toLocaleDateString(undefined, { dateStyle: "medium" })}
        </span>
      ),
    },
    {
      title: "Status",
      show: (p) => <Badge tone={p.active ? "good" : "bad"}>{p.active ? "Active" : "Switched off"}</Badge>,
    },
  ];
  return (
    <>
      <Head title="Team" text="Who can sign in, and what they may do.">
        <Action look="main" icon="plus" onClick={() => setOpen({ what: "add" })}>
          Add a person
        </Action>
      </Head>
      <DataTable<TeamLine>
        label="People"
        queryKey="team"
        path="/api/team/page"
        columns={columns}
        views={[
          { title: "All", value: "all" },
          { title: "Active", value: "active" },
          { title: "Switched off", value: "off" },
        ]}
        filters={[{ title: "Role", name: "role", options: ROLES }]}
        find="Search by name or email"
        sort={{ by: "NAME" }}
        name={(p) => p.name}
        acts={(person) => [
          { title: "Change", icon: "edit", act: () => setOpen({ what: "change", person }) },
          // Your own sign-in is for another admin, as the server says too.
          ...(person.email === myEmail
            ? []
            : person.active
              ? ([
                  { title: "Reset sign-in", icon: "again", act: () => setOpen({ what: "reset", person }) },
                  "-",
                  { title: "Switch off", icon: "block", danger: true, act: () => setOpen({ what: "off", person }) },
                ] as const)
              : ([{ title: "Switch on again", icon: "check", act: () => void switchOn(person) }] as const)),
        ]}
        empty={{ icon: "people", title: "Nobody here yet", text: "Add the first person." }}
      />
      {open?.what === "add" && <AddPerson onClose={close} onDone={done} />}
      {open?.what === "change" && (
        <ChangePerson person={open.person} me={open.person.email === myEmail} onClose={close} onDone={done} />
      )}
      {open?.what === "reset" && <ResetSignIn person={open.person} onClose={close} onDone={done} />}
      {open?.what === "off" && (
        <Confirm
          title={`Switch off ${open.person.name}?`}
          says={[
            "They are signed out at once and can't sign in again.",
            "Everything they did stays.",
            "You can switch them on again at any time.",
          ]}
          act="Switch off"
          danger
          onAct={() => post(`/api/team/${open.person.id}/deactivate`)}
          onDone={() => done(`${open.person.name} is switched off`, () => void switchOn(open.person))}
          onClose={close}
        />
      )}
    </>
  );
}
