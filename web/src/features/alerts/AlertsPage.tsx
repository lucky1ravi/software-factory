import { useTickets } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Card from "../../components/Card";
import Loading from "../../components/Loading";
import SignalsForm from "./SignalsForm";
import TicketCard from "./TicketCard";

export default function AlertsPage() {
  const tickets = useTickets();
  return (
    <>
      <Band title="Alerts" note="Problems in running apps. Nothing gets fixed until you say so." />
      {!tickets.data ? (
        <Loading error={tickets.error} />
      ) : (
        <Body>
          <div className="grid items-start gap-5 @5xl/main:grid-cols-[minmax(0,1fr)_minmax(0,26rem)]">
            <div className="min-w-0 space-y-5">
              {tickets.data.length === 0 && <Card><p className="text-mute">No open tickets.</p></Card>}
              {tickets.data.map((ticket) => <TicketCard key={ticket.issue} ticket={ticket} />)}
            </div>
            <SignalsForm />
          </div>
        </Body>
      )}
    </>
  );
}
