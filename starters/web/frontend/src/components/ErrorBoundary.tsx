import { Component, type ReactNode } from "react";
import { Action, Empty } from "../kit/parts";

interface State {
  failed: boolean;
}

/**
 * A fault in one screen must not blank the whole app. React offers this only to class
 * components, so this is the one class.
 */
export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  render() {
    if (!this.state.failed) {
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
