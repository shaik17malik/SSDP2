import { Link } from "react-router-dom";
import { ArrowLeft, ChevronRight, Home } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function PageBreadcrumb({ items = [], backTo, backLabel }) {
  const { user } = useAuth();
  const dashboardRoute =
    user?.role === "admin" ? "/admin" : user?.role === "faculty" ? "/faculty" : "/student";

  const resolvedBackTo = backTo || dashboardRoute;
  const resolvedBackLabel = backLabel || "Back to Dashboard";

  return (
    <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
      <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400">
        <Link
          to={dashboardRoute}
          className="inline-flex items-center gap-1 font-medium text-violet-600 hover:underline dark:text-indigo-400"
        >
          <Home className="h-3.5 w-3.5" /> Dashboard
        </Link>
        {items.map((item, idx) => (
          <span key={idx} className="inline-flex items-center gap-1.5">
            <ChevronRight className="h-3.5 w-3.5 text-slate-400" />
            {item.to ? (
              <Link to={item.to} className="font-medium hover:text-violet-600 dark:hover:text-white">
                {item.label}
              </Link>
            ) : (
              <span className="font-semibold text-slate-800 dark:text-slate-200">{item.label}</span>
            )}
          </span>
        ))}
      </nav>

      <div className="flex items-center gap-2">
        {backTo && backTo !== dashboardRoute && (
          <Link
            to={resolvedBackTo}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:border-violet-300 hover:text-violet-700 dark:border-slate-700 dark:bg-[#0c1326] dark:text-slate-200"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> {resolvedBackLabel}
          </Link>
        )}
        <Link
          to={dashboardRoute}
          className="inline-flex items-center gap-1.5 rounded-lg border border-violet-200 bg-violet-50 px-2.5 py-1.5 text-xs font-semibold text-violet-700 hover:bg-violet-100 dark:border-indigo-500/30 dark:bg-indigo-500/10 dark:text-indigo-300"
        >
          <Home className="h-3.5 w-3.5" /> Dashboard
        </Link>
      </div>
    </div>
  );
}
