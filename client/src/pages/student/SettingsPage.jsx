import { useEffect, useState } from "react";
import toast from "react-hot-toast";
import {
  Bell,
  Download,
  FileSpreadsheet,
  FileText,
  Laptop,
  LogOut,
  ShieldCheck,
  Smartphone,
} from "lucide-react";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { Badge, Button, Card, Spinner } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

function ToggleSwitch({ checked, onChange, label, description }) {
  return (
    <div className="flex items-start justify-between gap-4 rounded-xl border border-slate-200 bg-slate-50/70 p-4 dark:border-slate-800 dark:bg-[#070b19]/70">
      <div>
        <p className="text-sm font-semibold text-slate-900 dark:text-white">{label}</p>
        <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">{description}</p>
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer items-center rounded-full transition-colors ${
          checked ? "bg-violet-600" : "bg-slate-300 dark:bg-slate-700"
        }`}
      >
        <span
          className={`inline-block h-4 w-4 transform rounded-full bg-white shadow transition-transform ${
            checked ? "translate-x-6" : "translate-x-1"
          }`}
        />
      </button>
    </div>
  );
}

export default function SettingsPage() {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [prefs, setPrefs] = useState({
    weekly_assessment_reminders: true,
    class_module_alerts: true,
    streak_progress_notifications: true,
  });
  const [savingPrefs, setSavingPrefs] = useState(false);

  const [sessions, setSessions] = useState([]);
  const [confirmLogoutOthers, setConfirmLogoutOthers] = useState(false);
  const [revokingSessions, setRevokingSessions] = useState(false);

  const [exportingPdf, setExportingPdf] = useState(false);
  const [exportingCsv, setExportingCsv] = useState(false);

  const loadSettingsData = async () => {
    try {
      const [prefRes, sessRes] = await Promise.all([
        api.get("/auth/preferences"),
        api.get("/auth/sessions"),
      ]);
      if (prefRes.data?.data?.preferences) {
        setPrefs(prefRes.data.data.preferences);
      }
      setSessions(sessRes.data?.data?.sessions || []);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSettingsData();
  }, []);

  const handleSavePrefs = async () => {
    setSavingPrefs(true);
    try {
      const res = await api.put("/auth/preferences", prefs);
      if (res.data?.data?.preferences) {
        setPrefs(res.data.data.preferences);
      }
      toast.success("Notification preferences saved!");
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSavingPrefs(false);
    }
  };

  const handleLogoutOtherSessions = async () => {
    setRevokingSessions(true);
    try {
      const res = await api.post("/auth/logout-other-sessions");
      toast.success(res.data?.message || "Signed out of all other sessions.");
      setConfirmLogoutOthers(false);
      await loadSettingsData();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setRevokingSessions(false);
    }
  };

  const handleExportPdf = async () => {
    setExportingPdf(true);
    try {
      const res = await api.get("/progress/report.pdf", { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = `SSDP_Learning_Report_${user?.usn || "student"}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      toast.success("PDF learning report downloaded!");
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setExportingPdf(false);
    }
  };

  const handleExportCsv = async () => {
    setExportingCsv(true);
    try {
      const res = await api.get("/progress/export.csv", { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: "text/csv" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = `SSDP_Learning_Data_${user?.usn || "student"}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      toast.success("CSV learning data exported!");
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setExportingCsv(false);
    }
  };

  if (loading) return <Spinner label="Loading settings..." />;

  return (
    <div className="space-y-6 max-w-4xl">
      <PageBreadcrumb items={[{ label: "Settings" }]} />

      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Settings</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Manage your preferences, notifications, and account security.
        </p>
      </div>

      {/* 1. Notification Preferences */}
      <Card className="p-6 space-y-5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-100 text-violet-600 dark:bg-violet-500/15 dark:text-violet-300">
            <Bell className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">Notification Preferences</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Choose which reminders and alerts you receive across SSDP.
            </p>
          </div>
        </div>

        <div className="space-y-3">
          <ToggleSwitch
            label="Weekly Assessment Reminders"
            description="Email notifications and in-app notifications before weekly assessment deadlines."
            checked={prefs.weekly_assessment_reminders}
            onChange={(val) => setPrefs((p) => ({ ...p, weekly_assessment_reminders: val }))}
          />
          <ToggleSwitch
            label="Class & Module Update Alerts"
            description="Notify you when faculty publish new learning content or announce new assessments."
            checked={prefs.class_module_alerts}
            onChange={(val) => setPrefs((p) => ({ ...p, class_module_alerts: val }))}
          />
          <ToggleSwitch
            label="Learning Streak & Progress Notifications"
            description="Daily practice reminders, learning streak alerts, and progress milestone updates."
            checked={prefs.streak_progress_notifications}
            onChange={(val) => setPrefs((p) => ({ ...p, streak_progress_notifications: val }))}
          />
        </div>

        <div className="flex justify-end pt-1">
          <Button onClick={handleSavePrefs} loading={savingPrefs}>
            Save Preferences
          </Button>
        </div>
      </Card>

      {/* 2. Activity Log – Account Security */}
      <Card className="p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-100 text-indigo-600 dark:bg-indigo-500/15 dark:text-indigo-300">
              <ShieldCheck className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">Activity Log</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Review recent account login activity and protect your account.
              </p>
            </div>
          </div>
          <Button
            size="sm"
            variant="secondary"
            onClick={() => setConfirmLogoutOthers(true)}
            disabled={sessions.length <= 1}
          >
            <LogOut className="h-3.5 w-3.5" /> Log out of all other sessions
          </Button>
        </div>

        <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 dark:bg-[#070b19] dark:text-slate-400">
              <tr>
                <th className="px-4 py-3 font-semibold">Device / Browser</th>
                <th className="px-4 py-3 font-semibold">Location</th>
                <th className="px-4 py-3 font-semibold">IP Address</th>
                <th className="px-4 py-3 font-semibold">Date & Time</th>
                <th className="px-4 py-3 font-semibold">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {sessions.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-4 text-center text-slate-500">
                    No recent login sessions recorded yet.
                  </td>
                </tr>
              ) : (
                sessions.map((s) => {
                  const isMobile = /android|iphone|mobile/i.test(s.device || "");
                  return (
                    <tr key={s.id} className="bg-white dark:bg-[#0c1326]">
                      <td className="px-4 py-3 font-medium text-slate-900 dark:text-white">
                        <span className="inline-flex items-center gap-2">
                          {isMobile ? (
                            <Smartphone className="h-3.5 w-3.5 text-slate-400" />
                          ) : (
                            <Laptop className="h-3.5 w-3.5 text-slate-400" />
                          )}
                          {s.device}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{s.location}</td>
                      <td className="px-4 py-3 font-mono text-slate-500 dark:text-slate-400">{s.ip_address}</td>
                      <td className="px-4 py-3 text-slate-500 dark:text-slate-400">
                        {s.created_at ? new Date(s.created_at).toLocaleString() : "—"}
                      </td>
                      <td className="px-4 py-3">
                        <Badge tone={s.status === "Active Now" ? "emerald" : "slate"}>{s.status}</Badge>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* 3. Export Learning Data */}
      <Card className="p-6 space-y-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-100 text-emerald-600 dark:bg-emerald-500/15 dark:text-emerald-300">
            <Download className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">Export Learning Data</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Download your learning progress, assessment scores, completed modules, and skill development information for your personal portfolio.
            </p>
          </div>
        </div>

        <div className="flex flex-wrap gap-3 pt-1">
          <Button onClick={handleExportPdf} loading={exportingPdf}>
            <FileText className="h-4 w-4" /> Export as PDF
          </Button>
          <Button variant="secondary" onClick={handleExportCsv} loading={exportingCsv}>
            <FileSpreadsheet className="h-4 w-4" /> Export as CSV
          </Button>
        </div>
      </Card>

      {/* Confirmation Modal */}
      {confirmLogoutOthers && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <Card className="w-full max-w-md p-6 space-y-4">
            <h4 className="text-lg font-bold text-slate-900 dark:text-white">Log out of all other sessions?</h4>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              This will invalidate all other active sessions on your account while keeping your current session signed in.
            </p>
            <div className="flex justify-end gap-3">
              <Button variant="secondary" onClick={() => setConfirmLogoutOthers(false)}>
                Cancel
              </Button>
              <Button variant="danger" loading={revokingSessions} onClick={handleLogoutOtherSessions}>
                Confirm Log Out
              </Button>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
