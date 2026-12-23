import { useMutation, useQueryClient } from "@tanstack/react-query";
import type { FormEvent } from "react";
import { post } from "../../api/client";
import { Button } from "../../components/Button";
import { Field } from "../../components/Field";
import { Problem } from "../../components/Problem";

export function AddMemberForm() {
  const queries = useQueryClient();
  const add = useMutation({
    mutationFn: (form: HTMLFormElement) =>
      post("/api/team", Object.fromEntries(new FormData(form))),
    onSuccess: async (_, form) => {
      form.reset();
      await queries.invalidateQueries({ queryKey: ["team"] });
    },
  });
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    add.mutate(event.currentTarget);
  };
  return (
    <form onSubmit={submit} className="grid gap-4 sm:grid-cols-2">
      <Field label="Name" name="name" required />
      <Field label="Email" name="email" type="email" required />
      <label className="space-y-1 font-medium">
        Role
        <select name="role" defaultValue="MEMBER">
          <option value="MEMBER">Member</option>
          <option value="ADMIN">Admin</option>
        </select>
      </label>
      <Field
        label="Temporary password"
        name="temporaryPassword"
        type="password"
        autoComplete="new-password"
        minLength={12}
        hint="The person changes it at the first sign-in."
        required
      />
      <div className="space-y-2 sm:col-span-2">
        <Problem error={add.error} />
        <Button type="submit" disabled={add.isPending}>
          Add person
        </Button>
      </div>
    </form>
  );
}
