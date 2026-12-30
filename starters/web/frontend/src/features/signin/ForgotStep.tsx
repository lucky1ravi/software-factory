import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";
import { Note } from "../../kit/parts";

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
      <Note icon="mail">
        If that address has an account, a link is on its way. It works for 30 minutes. Look in the
        folder for unwanted mail too.
      </Note>
    );
  }
  return (
    <form onSubmit={submit} className="k-form">
      <Field label="Email" name="email" type="email" autoComplete="username" required />
      <Problem error={ask.error} />
      <Button type="submit" disabled={ask.isPending}>
        Send the link
      </Button>
    </form>
  );
}
