import { AddMemberForm } from "./AddMemberForm";
import { MemberList } from "./MemberList";

export function TeamPage({ myEmail }: { myEmail: string }) {
  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-semibold">Team</h1>
      <MemberList myEmail={myEmail} />
      <section className="space-y-4">
        <h2 className="text-lg font-semibold">Add a person</h2>
        <AddMemberForm />
      </section>
    </div>
  );
}
