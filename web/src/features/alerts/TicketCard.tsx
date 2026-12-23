import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import type { Ticket } from "../../api/types";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Markdown from "../../components/Markdown";

interface Props {
  ticket: Ticket;
}

export default function TicketCard({ ticket }: Props) {
  const start = useSend((issue: number) => post(`/api/tickets/${issue}/start`));
  return (
    <Card title={ticket.title}>
      <Markdown text={ticket.body} />
      <div className="mt-4 space-y-2">
        {ticket.taken || start.isSuccess ? (
          <p role="status" className="font-semibold">The factory has this ticket.</p>
        ) : (
          <Button look="yours" disabled={start.isPending} onClick={() => start.mutate(ticket.issue)}>Let the factory fix it</Button>
        )}
        <ErrorNote error={start.error} />
      </div>
    </Card>
  );
}
