import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import type { Me } from "../api/types";
import type { IconName } from "../kit/icons";
import { Menu } from "../kit/Menu";
import { Face, Icon } from "../kit/parts";
import { Bell } from "../features/notifications/Bell";
import { photoAt } from "../kit/photo";
import { ErrorBoundary } from "./ErrorBoundary";

interface Props {
  me: Me;
  onSignOut: () => void;
}

interface Place {
  to: string;
  title: string;
  icon: IconName;
}

const PRODUCT = document.title || "Product";
const PHONE = "(max-width: 820px)";
const FOLDED = "menu-folded";

const places = (me: Me): Place[] => [
  { to: "/", title: "Home", icon: "home" },
  ...(me.role === "ADMIN"
    ? ([
        { to: "/team", title: "Team", icon: "people" },
        { to: "/history", title: "History", icon: "clock" },
      ] as const)
    : []),
];

function usePhone(): boolean {
  const ask = () => window.matchMedia?.(PHONE).matches ?? false;
  const [phone, setPhone] = useState(ask);
  useEffect(() => {
    const list = window.matchMedia?.(PHONE);
    const look = () => setPhone(ask());
    list?.addEventListener("change", look);
    return () => list?.removeEventListener("change", look);
  }, []);
  return phone;
}

/** A browser may refuse to keep anything. Then the menu is simply open the next time. */
function remembered(): boolean {
  try {
    return localStorage.getItem(FOLDED) === "yes";
  } catch {
    return false;
  }
}

function remember(folded: boolean) {
  try {
    localStorage.setItem(FOLDED, folded ? "yes" : "no");
  } catch {
    // Nothing is lost but the wish.
  }
}

/** The frame around all pages: the menu at the side, and at the top the person's own menu. */
export function Layout({ me, onSignOut }: Props) {
  const phone = usePhone();
  const [folded, setFolded] = useState(remembered);
  const { pathname } = useLocation();
  const go = useNavigate();
  const fold = () => {
    setFolded(!folded);
    remember(!folded);
  };
  useEffect(() => {
    const press = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "b" && !phone) {
        event.preventDefault();
        fold();
      }
    };
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  });
  const role = me.role === "ADMIN" ? "Admin" : "Member";
  const words = `${folded ? "Show" : "Hide"} the menu`;
  const links = places(me).map((place) => (
    <NavLink key={place.to} to={place.to} end={place.to === "/"} title={folded && !phone ? place.title : undefined}>
      <Icon name={place.icon} size={phone ? 21 : 19} />
      {phone ? place.title : <span>{place.title}</span>}
    </NavLink>
  ));
  return (
    <>
      <div className={`k-frame ${folded ? "slim" : ""}`}>
        {!phone && (
          <nav className="k-side" aria-label="Main menu">
            <div className="k-logo">
              <span className="k-mark">{[...PRODUCT][0]}</span>
              <div>{PRODUCT}</div>
            </div>
            {links}
          </nav>
        )}
        <div className="k-column">
          <header className="k-top">
            {phone ? (
              <b>{PRODUCT}</b>
            ) : (
              <button
                type="button"
                className="k-round"
                onClick={fold}
                aria-label={words}
                aria-expanded={!folded}
                title={`${words} (Ctrl B)`}
              >
                <Icon name="panel" />
              </button>
            )}
            <span style={{ flex: 1 }} />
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
          </header>
          {/* Another page starts at its top. */}
          <div className="k-scroll" key={pathname}>
            <main className="k-main">
              <ErrorBoundary>
                <Outlet />
              </ErrorBoundary>
            </main>
          </div>
        </div>
      </div>
      {phone && (
        <nav className="k-tabs-phone" aria-label="Main menu">
          {links}
        </nav>
      )}
    </>
  );
}
