import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { ArrowLeft, Building2, Edit3, KeyRound, Mail, Phone, ShieldCheck, User } from "lucide-react";
import { Badge, Button, Card } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

export default function AdminSettingsPage() {
  const { user, updateUserLocal } = useAuth();
  const [editing, setEditing] = useState(false);
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPw, setSavingPw] = useState(false);

  const [form, setForm] = useState({
    full_name: user?.full_name || "",
    phone: user?.phone || "",
    institute_name: user?.institute_name || "SSDP Central Campus",
    designation: user?.designation || "Platform Administrator",
    department: user?.department || "Academic Excellence",
  });

  const [pwForm, setPwForm] = useState({
    current_password: "",
    new_password: "",
    confirm_password: "",
  });

  useEffect(() => {
    setForm({
      full_name: user?.full_name || "",
      phone: user?.phone || "",
      institute_name: user?.institute_name || "SSDP Central Campus",
      designation: user?.designation || "Platform Administrator",
      department: user?.department || "Academic Excellence",
    });
  }, [user]);

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setSavingProfile(true);
    try {
      const res = await api.patch("/auth/profile", form);
      updateUserLocal(res.data.data.user);
      toast.success("Administrator profile updated!");
      setEditing(false);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSavingProfile(false);
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    if (pwForm.new_password.length < 8) {
      toast.error("New password must be at least 8 characters.");
      return;
    }
    if (pwForm.new_password !== pwForm.confirm_password) {
      toast.error("New password and Confirm Password do not match.");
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
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSavingPw(false);
    }
  };

  const inputCls =
    "w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-[#111827] placeholder:text-[#6B7280] focus:border-violet-500 focus:outline-none dark:border-slate-700 dark:bg-[#070b19] dark:text-white";

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <Link
          to="/admin"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-violet-700 hover:text-violet-900 dark:text-indigo-400 dark:hover:text-indigo-300"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Admin Overview
        </Link>
      </div>

      <div>
        <h2 className="text-2xl font-bold tracking-tight text-[#111827] dark:text-white">Administrator Settings</h2>
        <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
          Manage your administrator profile, personal information, and account password.
        </p>
      </div>

      {/* Admin Profile + Personal Information */}
      <Card className="p-6 sm:p-8 space-y-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-6 dark:border-slate-800">
          <div className="flex items-center gap-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-600 to-purple-600 text-2xl font-bold text-white shadow-md">
              {user?.full_name?.[0]?.toUpperCase() || "A"}
            </div>
            <div>
              <h3 className="text-xl font-bold text-[#111827] dark:text-white">{user?.full_name}</h3>
              <p className="text-sm text-[#4B5563] dark:text-slate-300">{user?.email}</p>
              <div className="mt-2 flex flex-wrap gap-2">
                <Badge tone="indigo">ADMIN</Badge>
                <Badge tone="emerald">{user?.designation || "Platform Administrator"}</Badge>
              </div>
            </div>
          </div>

          {!editing && (
            <Button size="sm" variant="secondary" onClick={() => setEditing(true)}>
              <Edit3 className="h-4 w-4" /> Edit Profile
            </Button>
          )}
        </div>

        {editing ? (
          <form onSubmit={handleSaveProfile} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Full Name</label>
                <input
                  required
                  value={form.full_name}
                  onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                  className={inputCls}
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Contact Number</label>
                <input
                  value={form.phone}
                  onChange={(e) => setForm({ ...form, phone: e.target.value })}
                  placeholder="+91 9876543210"
                  className={inputCls}
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">College / Institute Name</label>
                <input
                  value={form.institute_name}
                  onChange={(e) => setForm({ ...form, institute_name: e.target.value })}
                  className={inputCls}
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Designation</label>
                <input
                  value={form.designation}
                  onChange={(e) => setForm({ ...form, designation: e.target.value })}
                  className={inputCls}
                />
              </div>
            </div>
            <div className="flex gap-3 pt-2">
              <Button type="submit" loading={savingProfile}>Save Changes</Button>
              <Button type="button" variant="secondary" onClick={() => setEditing(false)}>Cancel</Button>
            </div>
          </form>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2">
            {[
              [User, "Full Name", user?.full_name || "—"],
              [Mail, "Email Address", user?.email || "—"],
              [Phone, "Contact Number", user?.phone || "Not provided"],
              [Building2, "College / Institute", user?.institute_name || "SSDP Central Campus"],
              [ShieldCheck, "Designation", user?.designation || "Platform Administrator"],
              [User, "Username / Role", `${user?.username || user?.email?.split("@")[0] || "admin"} (${user?.role?.toUpperCase()})`],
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

      {/* Change Password */}
      <Card className="p-6 sm:p-8 space-y-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-100 text-violet-700 dark:bg-indigo-500/20 dark:text-indigo-300">
            <KeyRound className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#111827] dark:text-white">Change Password</h3>
            <p className="text-xs text-[#4B5563] dark:text-slate-400">Update your administrator login password.</p>
          </div>
        </div>

        <form onSubmit={handleChangePassword} className="grid gap-4 sm:grid-cols-3">
          <input
            type="password"
            required
            placeholder="Current Password"
            value={pwForm.current_password}
            onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
            className={inputCls}
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="New Password (min 8 chars)"
            value={pwForm.new_password}
            onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
            className={inputCls}
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="Confirm Password"
            value={pwForm.confirm_password}
            onChange={(e) => setPwForm({ ...pwForm, confirm_password: e.target.value })}
            className={inputCls}
          />
          <div className="sm:col-span-3">
            <Button type="submit" loading={savingPw}>Update Password</Button>
          </div>
        </form>
      </Card>
    </div>
  );
}
