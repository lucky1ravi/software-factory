import { Component, type ReactNode } from "react";
import { Action, Empty } from "./kit/parts";

/** Shows plain words instead of an empty page when a screen breaks. */
export class ErrorBoundary extends Component<{ children: ReactNode }, { broken: boolean }> {
  state = { broken: false };

  static getDerivedStateFromError() {
    return { broken: true };
  }

  render() {
    if (!this.state.broken) {
      return this.props.children;
    }
    return (
      <div role="alert" className="k-app" style={{ height: "auto" }}>
        <Empty icon="warning" title="This page has a fault" text="Load it again. What was saved is still there.">
          <Action icon="again" onClick={() => window.location.reload()}>
            Load again
          </Action>
        </Empty>
      </div>
    );
  }
}
