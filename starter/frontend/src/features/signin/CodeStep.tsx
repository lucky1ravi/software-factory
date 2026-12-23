import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import type { SignedIn } from "../../api/types";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

export function CodeStep({ onDone }: { onDone: (answer: SignedIn) => void }) {
  const check = useMutation({
    mutationFn: (code: string) => post<SignedIn>("/api/sign-in/code", { code }),
    onSuccess: onDone,
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    check.mutate(String(new FormData(event.currentTarget).get("code")).trim());
  };
  return (
    <form onSubmit={submit} className="space-y-4">
      <Field
        label="Six-digit code from your app"
        name="code"
        inputMode="numeric"
        autoComplete="one-time-code"
        pattern="[0-9]{6}"
        required
      />
      <Problem error={check.error} />
      <Button type="submit" disabled={check.isPending}>
        Sign in
      </Button>
    </form>
  );
}
