import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { post } from "../../api/client";
import type { Member } from "../../api/types";
import { Button } from "../../components/Button";
import { Problem } from "../../components/Problem";

/** Asks first, because the person is signed out at once. */
export function SwitchOff({ member }: { member: Member }) {
  const [asked, setAsked] = useState(false);
  const queries = useQueryClient();
  const switchOff = useMutation({
    mutationFn: () => post(`/api/team/${member.id}/deactivate`),
    onSuccess: () => queries.invalidateQueries({ queryKey: ["team"] }),
  });
  if (!asked) {
    return (
      <button type="button" className="ml-auto underline" onClick={() => setAsked(true)}>
        Switch off {member.name}
      </button>
    );
  }
  return (
    <div role="group" aria-label={`Switch off ${member.name}?`} className="w-full space-y-3">
      <p>Switch off {member.name}? They are signed out and can't sign in again.</p>
      <Problem error={switchOff.error} />
      <div className="flex gap-3">
        <Button type="button" onClick={() => switchOff.mutate()} disabled={switchOff.isPending}>
          Yes, switch off
        </Button>
        <button
          type="button"
          className="underline"
          onClick={() => setAsked(false)}
          disabled={switchOff.isPending}
        >
          Cancel
        </button>
      </div>
    </div>
  );
}
