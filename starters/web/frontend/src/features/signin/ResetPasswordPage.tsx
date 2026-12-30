import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import { Button } from "../../components/Button";
import { Door } from "../../components/Door";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";
import { Note } from "../../kit/parts";

/** Opened from the link in the email. */
export function ResetPasswordPage({ token, onDone }: { token: string; onDone: () => void }) {
  const reset = useMutation({
    mutationFn: (password: string) => post("/api/sign-in/reset", { token, password }),
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    reset.mutate(String(new FormData(event.currentTarget).get("password")));
  };
  return (
    <Door title="Choose a new password">
      {reset.isSuccess ? (
        <>
          <Note icon="check">Your password is saved. Sign in with it.</Note>
          <Button type="button" onClick={onDone}>
            Go to sign in
          </Button>
        </>
      ) : (
        <form onSubmit={submit} className="k-form">
          <Field
            label="New password"
            name="password"
            type="password"
            autoComplete="new-password"
            minLength={12}
            hint="At least 12 characters. A few words together work well."
            required
          />
          <Problem error={reset.error} />
          <Button type="submit" disabled={reset.isPending}>
            Save password
          </Button>
          <button type="button" className="k-link" onClick={onDone}>
            Back to sign in
          </button>
        </form>
      )}
    </Door>
  );
}
