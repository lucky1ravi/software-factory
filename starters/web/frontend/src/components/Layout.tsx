import { Outlet, useLocation, useNavigate } from "react-router-dom";
import type { Me } from "../api/types";
import { Bell } from "../features/notifications/Bell";
import { Frame, type Place } from "../kit/Frame";
import { Menu } from "../kit/Menu";
import { Face, Icon } from "../kit/parts";
import { photoAt } from "../kit/photo";
import { ErrorBoundary } from "./ErrorBoundary";
import { PRODUCT, SIGN } from "./product";

interface Props {
  me: Me;
  onSignOut: () => void;
}

const places = (me: Me): Place[] => [
  { to: "/", title: "Home", icon: "home" },
  ...(me.role === "ADMIN"
    ? ([
        { to: "/team", title: "Team", icon: "people" },
        { to: "/history", title: "History", icon: "clock" },
      ] as const)
    : []),
];

/** The frame with this product's pages, the bell and the person's own menu. */
export function Layout({ me, onSignOut }: Props) {
  const { pathname } = useLocation();
  const go = useNavigate();
  const role = me.role === "ADMIN" ? "Admin" : "Member";
  const top = (
    <>
      <Bell />
      <Menu
        className="k-me"
        head={
          <header>
            <Face name={me.name} photo={photoAt(me.photo)} />
            <div>
              <b>{me.name}</b>
              <small>{me.email}</small>
            </div>
          </header>
        }
        items={[
          { title: "Your profile", icon: "person", act: () => void go("/profile") },
          "-",
          { title: "Sign out", icon: "leave", act: onSignOut },
        ]}
      >
        <Face name={me.name} photo={photoAt(me.photo)} />
        <i className="k-hide">
          Account of {me.name}, {role}
        </i>
        <span aria-hidden="true">
          {me.name}
          <small>{role}</small>
        </span>
          <Icon name="down" size={15} />
        </Menu>
    </>
  );
  return (
    <Frame product={PRODUCT} sign={SIGN} places={places(me)} now={pathname} top={top}>
      <ErrorBoundary key={pathname}>
        <Outlet />
      </ErrorBoundary>
    </Frame>
  );
}
