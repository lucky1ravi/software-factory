import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import type { NextStep } from "../../api/types";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

export function NewPasswordStep({ onNext }: { onNext: (next: NextStep) => void }) {
  const change = useMutation({
    mutationFn: (password: string) =>
      post<{ next: NextStep }>("/api/sign-in/new-password", { password }),
    onSuccess: (answer) => onNext(answer.next),
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    change.mutate(String(new FormData(event.currentTarget).get("password")));
  };
  return (
    <form onSubmit={submit} className="space-y-4">
      <p>Your password was set by someone else. Choose your own.</p>
      <Field
        label="New password"
        name="password"
        type="password"
        autoComplete="new-password"
        minLength={12}
        hint="At least 12 characters. A few words together work well."
        required
      />
      <Problem error={change.error} />
      <Button type="submit" disabled={change.isPending}>
        Save password
      </Button>
    </form>
  );
}
