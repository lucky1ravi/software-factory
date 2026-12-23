import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import type { NextStep } from "../../api/types";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

export function PasswordStep({ onNext }: { onNext: (next: NextStep) => void }) {
  const signIn = useMutation({
    mutationFn: (form: FormData) =>
      post<{ next: NextStep }>("/api/sign-in", Object.fromEntries(form)),
    onSuccess: (answer) => onNext(answer.next),
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    signIn.mutate(new FormData(event.currentTarget));
  };
  return (
    <form onSubmit={submit} className="space-y-4">
      <Field label="Email" name="email" type="email" autoComplete="username" required />
      <Field
        label="Password"
        name="password"
        type="password"
        autoComplete="current-password"
        required
      />
      <Problem error={signIn.error} />
      <Button type="submit" disabled={signIn.isPending}>
        Continue
      </Button>
    </form>
  );
}
