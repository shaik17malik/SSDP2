import { Component } from "react";
import { Button, Card } from "./ui";

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-[#070b19] flex items-center justify-center p-6">
          <Card className="max-w-md p-8 text-center">
            <h2 className="text-xl font-bold text-white">Unexpected Interface Error</h2>
            <p className="mt-2 text-sm text-slate-400">
              {this.state.error?.message || "An error occurred while rendering this view."}
            </p>
            <Button className="mt-5" onClick={() => window.location.reload()}>
              Reload Platform
            </Button>
          </Card>
        </div>
      );
    }
    return this.props.children;
  }
}
