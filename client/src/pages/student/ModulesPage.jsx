import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  ArrowLeft,
  BookOpen,
  Calculator,
  CheckCircle2,
  Clock,
  Lightbulb,
  Search,
} from "lucide-react";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { Badge, Button, Card, EmptyState, Spinner } from "../../components/ui";
import api from "../../services/api";

const SECTION_ICONS = {
  "Quantitative Aptitude": Calculator,
  "Logical Reasoning": Lightbulb,
  "Verbal Ability": BookOpen,
};

export default function ModulesPage() {
  const [searchParams] = useSearchParams();
  const [sections, setSections] = useState([]);
  const [modules, setModules] = useState([]);
  const [selectedSection, setSelectedSection] = useState(searchParams.get("section") || "");
  const [difficulty, setDifficulty] = useState("");
  const [search, setSearch] = useState(searchParams.get("search") || "");
  const [loading, setLoading] = useState(true);

  const loadSections = async () => {
    setLoading(true);
    try {
      const res = await api.get("/modules/sections");
      setSections(res.data.data.sections || []);
    } finally {
      setLoading(false);
    }
  };

  const loadModules = async (secName) => {
    setLoading(true);
    try {
      const res = await api.get("/modules", {
        params: {
          section: secName || undefined,
          difficulty: difficulty || undefined,
          search: search || undefined,
        },
      });
      setModules(res.data.data.modules || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSections();
  }, []);

  useEffect(() => {
    const qSection = searchParams.get("section") || "";
    const qSearch = searchParams.get("search") || "";
    if (qSection) setSelectedSection(qSection);
    if (qSearch) {
      setSearch(qSearch);
      loadModules(qSection);
    }
  }, [searchParams]);

  useEffect(() => {
    if (selectedSection) {
      loadModules(selectedSection);
    }
  }, [selectedSection, difficulty]);

  if (loading && !selectedSection && sections.length === 0) {
    return <Spinner label="Loading SSDP Soft Skills Modules..." />;
  }

  return (
    <div className="space-y-6">
      <PageBreadcrumb
        items={
          selectedSection
            ? [{ label: "Soft Skills Modules", to: "/student/modules" }, { label: selectedSection }]
            : [{ label: "Soft Skills Modules" }]
        }
        backTo={selectedSection ? "/student/modules" : "/student"}
        backLabel={selectedSection ? "All 3 Sections" : "Back to Dashboard"}
      />
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Soft Skills Modules</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Learn concepts, formulas, solved examples, interactive practice MCQs, and homework across three core sections.
          </p>
        </div>
        {selectedSection && (
          <Button
            variant="secondary"
            size="sm"
            onClick={() => {
              setSelectedSection("");
              setSearch("");
              setDifficulty("");
              loadSections();
            }}
          >
            <ArrowLeft className="h-4 w-4" /> All 3 Sections
          </Button>
        )}
      </div>

      {!selectedSection ? (
        <div className="grid gap-6 lg:grid-cols-3">
          {sections.map((sec) => {
            const Icon = SECTION_ICONS[sec.name] || BookOpen;
            return (
              <Card key={sec.id} className="flex flex-col justify-between p-6 space-y-5">
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-violet-100 text-violet-600 border border-violet-200 dark:bg-indigo-500/20 dark:text-indigo-300 dark:border-indigo-500/30">
                      <Icon className="h-5 w-5" />
                    </div>
                    <Badge tone="indigo">{sec.total_modules} Modules</Badge>
                  </div>
                  <h3 className="text-lg font-bold text-slate-900 dark:text-white">{sec.name}</h3>
                  <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-400">{sec.description}</p>
                </div>

                <div className="space-y-3 border-t border-slate-200/80 pt-4 dark:border-slate-800/80">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500 dark:text-slate-400">
                      Completed: <strong className="text-slate-900 dark:text-white">{sec.completed_modules} / {sec.total_modules}</strong>
                    </span>
                    <span className="font-semibold text-violet-600 dark:text-cyan-300">{sec.progress_percent}%</span>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-violet-100 dark:bg-slate-800">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-violet-600 to-purple-500 transition-all"
                      style={{ width: `${sec.progress_percent || 0}%` }}
                    />
                  </div>
                  <Button className="w-full" onClick={() => setSelectedSection(sec.name)}>
                    View Modules
                  </Button>
                </div>
              </Card>
            );
          })}
        </div>
      ) : (
        <div className="space-y-5">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="indigo">{selectedSection}</Badge>
              {["", "Beginner", "Intermediate", "Advanced"].map((d) => (
                <button
                  key={d || "all"}
                  onClick={() => setDifficulty(d)}
                  className={`rounded-lg px-2.5 py-1 text-xs font-medium ${
                    difficulty === d
                      ? "bg-violet-600 text-white"
                      : "text-slate-600 hover:bg-violet-50 dark:text-slate-400 dark:hover:text-white"
                  }`}
                >
                  {d || "All Levels"}
                </button>
              ))}
            </div>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                loadModules(selectedSection);
              }}
              className="flex gap-2"
            >
              <div className="relative">
                <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search module topic..."
                  className="rounded-xl border border-slate-200 bg-white py-2 pl-9 pr-3 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-slate-700/80 dark:bg-[#0c1326] dark:text-white"
                />
              </div>
              <Button type="submit" size="sm">Filter</Button>
            </form>
          </div>

          {loading ? (
            <Spinner label={`Loading ${selectedSection} modules...`} />
          ) : modules.length === 0 ? (
            <EmptyState
              icon={BookOpen}
              title="No modules found"
              description="No published modules match this filter in this section yet."
            />
          ) : (
            <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
              {modules.map((m) => (
                <Card key={m.id} className="flex flex-col justify-between p-5">
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <Badge tone="indigo">{m.section}</Badge>
                      <Badge tone={m.difficulty === "Advanced" ? "rose" : m.difficulty === "Intermediate" ? "amber" : "emerald"}>
                        {m.difficulty}
                      </Badge>
                    </div>
                    <h3 className="mt-3 text-base font-bold text-slate-900 dark:text-white">{m.title}</h3>
                    <p className="mt-1.5 text-xs leading-relaxed text-slate-600 dark:text-slate-400">{m.description}</p>
                    <p className="mt-3 text-[11px] text-slate-500 dark:text-slate-400">
                      {m.concepts_count} concepts • {m.examples_count} solved examples • {m.practice_count} practice MCQs
                    </p>
                  </div>

                  <div className="mt-4 space-y-3 border-t border-slate-200/80 pt-4 dark:border-slate-800/80">
                    <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
                      <span className="flex items-center gap-1">
                        <Clock className="h-3.5 w-3.5" /> {m.estimated_minutes} mins
                      </span>
                      {m.is_completed ? (
                        <span className="flex items-center gap-1 font-medium text-emerald-600 dark:text-emerald-400">
                          <CheckCircle2 className="h-3.5 w-3.5" /> Completed
                        </span>
                      ) : (
                        <span>{m.completion_percent}% done</span>
                      )}
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-violet-100 dark:bg-slate-800">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-violet-600 to-purple-500"
                        style={{ width: `${m.completion_percent || 0}%` }}
                      />
                    </div>
                    <Link to={`/student/modules/${m.id}`} className="block">
                      <Button variant={m.is_completed ? "secondary" : "primary"} size="sm" className="w-full">
                        {m.is_completed ? "Review Module" : "Open Learning Page"}
                      </Button>
                    </Link>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
