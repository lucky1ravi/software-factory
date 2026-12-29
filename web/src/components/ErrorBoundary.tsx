import { Component, type ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  failed: boolean;
}

export default class ErrorBoundary extends Component<Props, State> {
  state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <p role="alert" className="p-6">
        This screen broke. <a href="#/" onClick={() => window.location.reload()} className="underline">Load it again</a>.
        After an update, close the factory app first and start it again.
      </p>
    );
  }
}
