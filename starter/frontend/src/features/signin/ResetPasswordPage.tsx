import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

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
    <main className="mx-auto mt-16 max-w-sm space-y-6 rounded border border-line bg-white p-8">
      <h1 className="text-2xl font-semibold">Choose a new password</h1>
      {reset.isSuccess ? (
        <>
          <p role="status">Your password is saved. Sign in with it.</p>
          <Button type="button" onClick={onDone}>
            Go to sign in
          </Button>
        </>
      ) : (
        <form onSubmit={submit} className="space-y-4">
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
          <button type="button" className="block underline" onClick={onDone}>
            Back to sign in
          </button>
        </form>
      )}
    </main>
  );
}
