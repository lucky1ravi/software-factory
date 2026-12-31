import type { Route } from "../router";
import type { IconName } from "./Icon";

export interface Place {
  page: Route["page"];
  href: string;
  label: string;
  icon: IconName;
}

/** The pages of the menu, by what somebody comes for. */
export const PLACES: { title: string; places: Place[] }[] = [
  {
    title: "Work",
    places: [
      { page: "today", href: "#/", label: "Today", icon: "home" },
      { page: "requests", href: "#/requests", label: "Requests", icon: "requests" },
      { page: "products", href: "#/products", label: "Products", icon: "product" },
    ],
  },
  {
    title: "Insights",
    places: [
      { page: "lessons", href: "#/lessons", label: "Lessons", icon: "bulb" },
      { page: "money", href: "#/money", label: "Money", icon: "coin" },
      { page: "report", href: "#/report", label: "Daily report", icon: "report" },
      { page: "alerts", href: "#/alerts", label: "Alerts", icon: "bell" },
    ],
  },
  {
    title: "Set up",
    places: [
      { page: "starters", href: "#/starters", label: "Starters", icon: "layers" },
      { page: "teams", href: "#/teams", label: "Teams", icon: "people" },
      { page: "factory", href: "#/factory", label: "Agents", icon: "robot" },
      { page: "settings", href: "#/settings", label: "AI providers", icon: "chip" },
    ],
  },
];

export const placeOf = (page: Route["page"]) => PLACES.flatMap((group) => group.places).find((place) => place.page === page);
