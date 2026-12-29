import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import toast from "react-hot-toast";
import {
  Building2,
  Calendar,
  Edit3,
  GraduationCap,
  Hash,
  KeyRound,
  Mail,
  Phone,
  ShieldCheck,
  User,
  X,
} from "lucide-react";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { Badge, Button, Card } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

const COURSE_OPTIONS = ["B.E", "B.Tech", "B.Com", "B.Sc"];

export default function StudentProfilePage() {
  const { user, updateUserLocal } = useAuth();
  const [params, setParams] = useSearchParams();
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);

  const [passwordModalOpen, setPasswordModalOpen] = useState(params.get("password") === "1");
  const [pwForm, setPwForm] = useState({ current_password: "", new_password: "", confirm_password: "" });
  const [savingPw, setSavingPw] = useState(false);

  const [form, setForm] = useState({
    full_name: user?.full_name || "",
    phone: user?.phone || "",
    course: user?.course || "B.E",
    institute_name: user?.institute_name || "",
  });

  useEffect(() => {
    setForm({
      full_name: user?.full_name || "",
      phone: user?.phone || "",
      course: user?.course || "B.E",
      institute_name: user?.institute_name || "",
    });
  }, [user]);

  useEffect(() => {
    if (params.get("password") === "1") {
      setPasswordModalOpen(true);
    }
  }, [params]);

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await api.patch("/auth/profile", {
        full_name: form.full_name,
        phone: form.phone,
        course: form.course,
        institute_name: form.institute_name,
      });
      updateUserLocal(res.data.data.user);
      toast.success("Profile updated successfully!");
      setEditing(false);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    if (pwForm.new_password.length < 8) {
      toast.error("New password must be at least 8 characters.");
      return;
    }
    if (pwForm.new_password !== pwForm.confirm_password) {
      toast.error("New passwords do not match.");
      return;
    }
    setSavingPw(true);
    try {
      await api.post("/auth/change-password", {
        current_password: pwForm.current_password,
        new_password: pwForm.new_password,
      });
      toast.success("Password updated successfully!");
      setPwForm({ current_password: "", new_password: "", confirm_password: "" });
      closePasswordModal();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSavingPw(false);
    }
  };

  const closePasswordModal = () => {
    setPasswordModalOpen(false);
    if (params.get("password")) {
      params.delete("password");
      setParams(params, { replace: true });
    }
  };

  const createdDate = user?.created_at ? new Date(user.created_at).toLocaleDateString() : "—";

  return (
    <div className="space-y-6 max-w-4xl">
      <PageBreadcrumb items={[{ label: "My Profile" }]} />

      <div>
        <h2 className="text-2xl font-bold tracking-tight text-[#111827] dark:text-white">My Profile</h2>
        <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
          View your verified student account details and manage your profile settings.
        </p>
      </div>

      {/* Main My Profile Card — Edit Profile lives strictly inside this section */}
      <Card className="p-6 sm:p-8">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-6 dark:border-slate-800">
          <div className="flex items-center gap-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-600 to-purple-600 text-2xl font-bold text-white shadow-md">
              {user?.full_name?.[0]?.toUpperCase() || "S"}
            </div>
            <div>
              <h3 className="text-xl font-bold text-[#111827] dark:text-white">{user?.full_name}</h3>
              <p className="text-sm text-[#4B5563] dark:text-slate-300">{user?.email}</p>
              <div className="mt-2 flex flex-wrap gap-2">
                <Badge tone="indigo">{user?.role ? user.role.toUpperCase() : "STUDENT"}</Badge>
                <Badge tone="emerald">Active Account</Badge>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {!editing && (
              <Button size="sm" variant="secondary" onClick={() => setEditing(true)}>
                <Edit3 className="h-4 w-4" /> Edit Profile
              </Button>
            )}
            <Button size="sm" variant="secondary" onClick={() => setPasswordModalOpen(true)}>
              <KeyRound className="h-4 w-4" /> Change Password
            </Button>
          </div>
        </div>

        {editing ? (
          <form onSubmit={handleSaveProfile} className="mt-6 space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Full Name</label>
                <input
                  required
                  value={form.full_name}
                  onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Course</label>
                <select
                  value={form.course}
                  onChange={(e) => setForm({ ...form, course: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                >
                  {COURSE_OPTIONS.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Institute / College Name</label>
                <input
                  value={form.institute_name}
                  onChange={(e) => setForm({ ...form, institute_name: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Phone Number</label>
                <input
                  value={form.phone}
                  onChange={(e) => setForm({ ...form, phone: e.target.value })}
                  placeholder="Optional"
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#4B5563] dark:text-slate-400">
                  University Seat Number (Read-only)
                </label>
                <input
                  disabled
                  value={user?.usn || "—"}
                  className="w-full cursor-not-allowed rounded-xl border border-slate-200 bg-slate-100 px-3 py-2 text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900/50 dark:text-slate-400"
                />
              </div>
            </div>
            <div className="flex gap-3 pt-2">
              <Button type="submit" loading={saving}>Save Changes</Button>
              <Button type="button" variant="secondary" onClick={() => setEditing(false)}>Cancel</Button>
            </div>
          </form>
        ) : (
          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            {[
              [User, "Full Name", user?.full_name || "—"],
              [Mail, "Email ID", user?.email || "—"],
              [Hash, "University Seat Number (USN)", user?.usn || "—"],
              [GraduationCap, "Course", user?.course || "B.E"],
              [Building2, "Institute / College Name", user?.institute_name || "—"],
              [Phone, "Phone Number", user?.phone || "Not provided"],
              [ShieldCheck, "Account Role", user?.role ? user.role.toUpperCase() : "STUDENT"],
              [Calendar, "Account Created", createdDate],
            ].map(([Icon, lbl, val]) => (
              <div key={lbl} className="flex items-start gap-3 rounded-xl border border-slate-200 bg-slate-50/80 p-4 dark:border-slate-800 dark:bg-[#070b19]/70">
                <Icon className="mt-0.5 h-4 w-4 text-violet-600 dark:text-indigo-400" />
                <div>
                  <p className="text-xs font-medium text-[#4B5563] dark:text-slate-400">{lbl}</p>
                  <p className="mt-0.5 text-sm font-semibold text-[#111827] dark:text-white">{val}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      {/* Dedicated Change Password Modal */}
      {passwordModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <Card className="w-full max-w-md p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <KeyRound className="h-5 w-5 text-violet-600 dark:text-indigo-400" />
                <h3 className="text-lg font-bold text-[#111827] dark:text-white">Change Password</h3>
              </div>
              <button
                type="button"
                onClick={closePasswordModal}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <form onSubmit={handleChangePassword} className="space-y-3">
              <input
                type="password"
                required
                placeholder="Current Password"
                value={pwForm.current_password}
                onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
                className="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
              <input
                type="password"
                required
                minLength={8}
                placeholder="New Password (min 8 chars)"
                value={pwForm.new_password}
                onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
                className="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
              <input
                type="password"
                required
                minLength={8}
                placeholder="Confirm New Password"
                value={pwForm.confirm_password}
                onChange={(e) => setPwForm({ ...pwForm, confirm_password: e.target.value })}
                className="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
              <div className="flex justify-end gap-2 pt-2">
                <Button type="button" variant="secondary" onClick={closePasswordModal}>
                  Cancel
                </Button>
                <Button type="submit" loading={savingPw}>
                  Update Password
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  );
}
