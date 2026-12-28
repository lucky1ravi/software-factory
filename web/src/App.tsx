import { useSetup } from "./api/queries";
import ErrorNote from "./components/ErrorNote";
import Nav from "./components/Nav";
import AlertsPage from "./features/alerts/AlertsPage";
import ConnectPage from "./features/connect/ConnectPage";
import FactoryPage from "./features/factory/FactoryPage";
import LessonsPage from "./features/lessons/LessonsPage";
import MoneyPage from "./features/money/MoneyPage";
import ReportPage from "./features/report/ReportPage";
import NewRequestPage from "./features/request/NewRequestPage";
import RunPage from "./features/run/RunPage";
import SettingsPage from "./features/settings/SettingsPage";
import SignInPage from "./features/signin/SignInPage";
import TodayPage from "./features/today/TodayPage";
import { useRoute, type Route } from "./router";

function page(route: Route) {
  switch (route.page) {
    case "run":
      return <RunPage key={route.id} id={route.id} file={route.file} />;
    case "new":
      return <NewRequestPage />;
    case "connect":
      return <ConnectPage />;
    case "lessons":
      return <LessonsPage />;
    case "money":
      return <MoneyPage />;
    case "report":
      return <ReportPage />;
    case "alerts":
      return <AlertsPage />;
    case "factory":
      return <FactoryPage />;
    case "settings":
      return <SettingsPage section={route.section} />;
    default:
      return <TodayPage />;
  }
}

export default function App() {
  const setup = useSetup();
  const route = useRoute();
  if (setup.error) return <ErrorNote error={setup.error} />;
  if (!setup.data) return null;
  if (!setup.data.ready) return <SignInPage problem={setup.data.problem} web={setup.data.web} />;
  return (
    <>
      <Nav current={route.page} web={setup.data.web} />
      <main>{page(route)}</main>
    </>
  );
}
