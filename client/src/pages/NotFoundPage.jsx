import { Link } from "react-router-dom";
import { Button, Card } from "../components/ui";

export default function NotFoundPage() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-[#070b19] p-6">
      <Card className="max-w-md p-8 text-center">
        <p className="text-4xl font-extrabold text-indigo-400">404</p>
        <h1 className="mt-2 text-xl font-bold text-white">Page Not Found</h1>
        <p className="mt-2 text-sm text-slate-400">The requested SSP route does not exist.</p>
        <Link to="/" className="mt-5 inline-block">
          <Button>Return Home</Button>
        </Link>
      </Card>
    </div>
  );
}
