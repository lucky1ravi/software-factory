import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { get, post } from "../../api/client";
import type { Member } from "../../api/types";
import { Problem } from "../../components/Problem";
import { ResetSignIn } from "./ResetSignIn";

export function MemberList({ myEmail }: { myEmail: string }) {
  const queries = useQueryClient();
  const team = useQuery({ queryKey: ["team"], queryFn: () => get<Member[]>("/api/team") });
  const switchOff = useMutation({
    mutationFn: (id: string) => post(`/api/team/${id}/deactivate`),
    onSuccess: () => queries.invalidateQueries({ queryKey: ["team"] }),
  });
  if (team.isPending) {
    return <p>Loading…</p>;
  }
  return (
    <>
      <Problem error={team.error ?? switchOff.error} />
      <ul className="divide-y divide-line rounded border border-line bg-white">
        {team.data?.map((member) => (
          <li key={member.id} className="flex flex-wrap items-center gap-3 px-4 py-3 [overflow-wrap:anywhere]">
            <span className="font-medium">{member.name}</span>
            <span className="text-soft">{member.email}</span>
            <span className="text-soft">{member.role === "ADMIN" ? "Admin" : "Member"}</span>
            {!member.active && <span className="text-danger">Switched off</span>}
            {member.active && member.email !== myEmail && (
              <>
                <button
                  type="button"
                  className="ml-auto underline"
                  onClick={() => switchOff.mutate(member.id)}
                >
                  Switch off {member.name}
                </button>
                <ResetSignIn member={member} />
              </>
            )}
          </li>
        ))}
      </ul>
    </>
  );
}
