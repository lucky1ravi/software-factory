import { useQueryClient } from "@tanstack/react-query";
import { useRef, useState } from "react";
import { post, put } from "../../api/client";
import type { Me } from "../../api/types";
import { Card } from "../../kit/Card";
import { Confirm } from "../../kit/Confirm";
import { FormPanel } from "../../kit/FormPanel";
import { useKit } from "../../kit/Kit";
import { Action, Facts, Head } from "../../kit/parts";
import { Row, Rows } from "../../kit/sections";
import { PhotoCard } from "./PhotoCard";

type Open = "name" | "password" | "devices" | null;

const SHORTEST = 12;

export function ProfilePage({ me }: { me: Me }) {
  const { tell } = useKit();
  const queries = useQueryClient();
  const [open, setOpen] = useState<Open>(null);
  const version = useRef(me.version);
  const close = () => setOpen(null);
  const done = (text: string) => {
    close();
    tell(text);
  };
  /** The name and the photo are also in the lists. */
  const changed = (now: Me) => {
    queries.setQueryData(["me"], now);
    void queries.invalidateQueries({ queryKey: ["team"] });
    void queries.invalidateQueries({ queryKey: ["history"] });
  };
  return (
    <>
      <Head title="Your profile" text="People in your company see your photo and your name." />
      <div className="k-grid">
        <Card title="Photo" wide={6}>
          <PhotoCard me={me} onChanged={changed} />
        </Card>
        <Card
          title="Details"
          wide={6}
          acts={
            <Action
              small
              icon="edit"
              onClick={() => {
                version.current = me.version;
                setOpen("name");
              }}
            >
              Change name
            </Action>
          }
        >
          <Facts
            rows={[
              ["Name", me.name],
              ["Email", me.email],
              ["Role", me.role === "ADMIN" ? "Admin" : "Member"],
            ]}
          />
        </Card>
        <Card title="Sign-in">
          <Rows>
            <Row title="Password" text="After a change, your other devices have to sign in again.">
              <Action small onClick={() => setOpen("password")}>
                Change password
              </Action>
            </Row>
            <Row title="Other devices" text="For a lost phone, or a computer where you forgot to sign out.">
              <Action small onClick={() => setOpen("devices")}>
                Sign out other devices
              </Action>
            </Row>
          </Rows>
        </Card>
      </div>
      {open === "name" && (
        <FormPanel
          title="Change your name"
          fields={[{ name: "name", title: "Name", autoComplete: "name" }]}
          values={{ name: me.name }}
          save="Save"
          onSave={async (values) => changed(await put<Me>("/api/me", { ...values, version: version.current }))}
          onMine={(current) => {
            version.current = (current as Me).version;
          }}
          onDone={() => done("Saved")}
          onClose={close}
        />
      )}
      {open === "password" && (
        <FormPanel
          title="Change your password"
          text="Your other devices have to sign in again."
          fields={[
            { name: "current", title: "Your password now", type: "password", autoComplete: "current-password" },
            {
              name: "password",
              title: "New password",
              type: "password",
              autoComplete: "new-password",
              hint: `At least ${SHORTEST} characters. A few words are easier to keep in mind than signs.`,
              check: (value) => ([...value].length < SHORTEST ? `At least ${SHORTEST} characters.` : undefined),
            },
          ]}
          save="Change password"
          onSave={(values) => put("/api/me/password", values)}
          onDone={() => done("Your password is changed")}
          onClose={close}
        />
      )}
      {open === "devices" && (
        <Confirm
          title="Sign out your other devices?"
          says={["Everywhere but here, you have to sign in again.", "Text that isn't saved there is lost."]}
          act="Sign out other devices"
          onAct={() => post("/api/me/sign-out-elsewhere")}
          onDone={() => done("Your other devices are signed out")}
          onClose={close}
        />
      )}
    </>
  );
}
