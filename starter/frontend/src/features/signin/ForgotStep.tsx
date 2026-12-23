import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

export function ForgotStep() {
  const ask = useMutation({
    mutationFn: (email: string) => post("/api/sign-in/forgot", { email }),
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    ask.mutate(String(new FormData(event.currentTarget).get("email")));
  };
  if (ask.isSuccess) {
    return (
      <p role="status">
        If that address has an account, a link is on its way. It works for 30 minutes.
      </p>
    );
  }
  return (
    <form onSubmit={submit} className="space-y-4">
      <p>We send a link to choose a new password.</p>
      <Field label="Email" name="email" type="email" autoComplete="username" required />
      <Problem error={ask.error} />
      <Button type="submit" disabled={ask.isPending}>
        Send the link
      </Button>
    </form>
  );
}
