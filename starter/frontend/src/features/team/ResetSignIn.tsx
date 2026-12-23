import { useMutation } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { post } from "../../api/client";
import type { Member } from "../../api/types";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

/** For a forgotten password or a lost phone: the person starts again. */
export function ResetSignIn({ member }: { member: Member }) {
  const [open, setOpen] = useState(false);
  const reset = useMutation({
    mutationFn: (temporaryPassword: string) =>
      post(`/api/team/${member.id}/reset-sign-in`, { temporaryPassword }),
    onSuccess: () => setOpen(false),
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    reset.mutate(String(new FormData(event.currentTarget).get("temporaryPassword")));
  };
  if (!open) {
    return (
      <>
        <button type="button" className="underline" onClick={() => setOpen(true)}>
          Reset sign-in of {member.name}
        </button>
        {reset.isSuccess && <span role="status">Sign-in reset</span>}
      </>
    );
  }
  return (
    <form onSubmit={submit} className="w-full space-y-3">
      <Field
        label={`Temporary password for ${member.name}`}
        name="temporaryPassword"
        type="password"
        autoComplete="new-password"
        minLength={12}
        hint="They choose their own password and set up their phone again at the next sign-in."
        required
      />
      <Problem error={reset.error} />
      <div className="flex gap-3">
        <Button type="submit" disabled={reset.isPending}>
          Reset
        </Button>
        <button type="button" className="underline" onClick={() => setOpen(false)}>
          Cancel
        </button>
      </div>
    </form>
  );
}
