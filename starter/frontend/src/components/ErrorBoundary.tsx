import { Component, type ReactNode } from "react";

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
      <p role="alert" className="p-6">
        This screen has a fault. Load the page again.
      </p>
    );
  }
}
