import { useSetup } from "./api/queries";
import ErrorNote from "./components/ErrorNote";
import Nav from "./components/Nav";
import AlertsPage from "./features/alerts/AlertsPage";
import ConnectPage from "./features/connect/ConnectPage";
import FactoryPage from "./features/factory/FactoryPage";
import LessonsPage from "./features/lessons/LessonsPage";
import MoneyPage from "./features/money/MoneyPage";
import ReportPage from "./features/report/ReportPage";
import ProductPage from "./features/products/ProductPage";
import ProductsPage from "./features/products/ProductsPage";
import NewRequestPage from "./features/request/NewRequestPage";
import RequestsPage from "./features/requests/RequestsPage";
import ReviewPage from "./features/review/ReviewPage";
import TeamsPage from "./features/teams/TeamsPage";
import RunPage from "./features/run/RunPage";
import SettingsPage from "./features/settings/SettingsPage";
import SignInPage from "./features/signin/SignInPage";
import TodayPage from "./features/today/TodayPage";
import { useRoute, type Route } from "./router";

function page(route: Route) {
  switch (route.page) {
    case "run":
      return <RunPage key={route.id} id={route.id} file={route.file} />;
    case "review":
      return <ReviewPage key={route.id} id={route.id} step={route.step} />;
    case "products":
      return <ProductsPage />;
    case "product":
      return <ProductPage key={route.name} name={route.name} tab={route.tab} />;
    case "requests":
      return <RequestsPage />;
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
    case "teams":
      return <TeamsPage />;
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
  // A review gets the whole window, so that nothing leads away from it.
  if (route.page === "review") return <main>{page(route)}</main>;
  return (
    <div className="lg:grid lg:grid-cols-[14rem_minmax(0,1fr)] print:block">
      <Nav current={route.page} web={setup.data.web} />
      <main className="min-w-0">{page(route)}</main>
    </div>
  );
}
