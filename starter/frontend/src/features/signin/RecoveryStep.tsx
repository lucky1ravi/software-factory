import { useMutation } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import type { NextStep } from "../../api/types";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

/** For a lost phone: one saved code, and then the new phone is set up. */
export function RecoveryStep({ onNext }: { onNext: (next: NextStep) => void }) {
  const recover = useMutation({
    mutationFn: (code: string) => post<{ next: NextStep }>("/api/sign-in/recovery", { code }),
    onSuccess: (answer) => onNext(answer.next),
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    recover.mutate(String(new FormData(event.currentTarget).get("code")).trim());
  };
  return (
    <form onSubmit={submit} className="space-y-4">
      <Field
        label="Recovery code"
        name="code"
        autoComplete="off"
        hint="One of the codes you saved when you set up your phone. Each works once."
        required
      />
      <Problem error={recover.error} />
      <Button type="submit" disabled={recover.isPending}>
        Use this code
      </Button>
    </form>
  );
}
