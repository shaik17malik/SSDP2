import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { ArrowLeft, Plus, Search } from "lucide-react";
import { Badge, Button, Card, Modal, Spinner } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

export default function UserDirectoryPage() {
  const { user: currentUser } = useAuth();
  const [users, setUsers] = useState([]);
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [open, setOpen] = useState(false);
  const [confirmUser, setConfirmUser] = useState(null);
  const [form, setForm] = useState({ full_name: "", email: "", password: "", department: "Career & Soft Skills" });
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const loadUsers = async () => {
    setLoading(true);
    try {
      const res = await api.get("/admin/users", {
        params: { role: roleFilter || undefined, search: search.trim() || undefined },
      });
      setUsers(res.data.data.users || []);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, [roleFilter]);

  const handleToggleClick = (u) => {
    if (u.id === currentUser?.id && u.is_active) {
      toast.error("You cannot deactivate your own active administrator account.");
      return;
    }
    if (u.is_active) {
      setConfirmUser(u);
    } else {
      performToggleStatus(u);
    }
  };

  const performToggleStatus = async (u) => {
    try {
      await api.patch(`/admin/users/${u.id}/status`, { is_active: !u.is_active });
      toast.success(`User ${u.is_active ? "deactivated" : "activated"} successfully.`);
      setConfirmUser(null);
      loadUsers();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleCreateFaculty = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await api.post("/admin/faculty", form);
      toast.success("Faculty account provisioned.");
      setOpen(false);
      setForm({ full_name: "", email: "", password: "", department: "Career & Soft Skills" });
      loadUsers();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <Link
          to="/admin"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-violet-700 hover:text-violet-900 dark:text-indigo-400 dark:hover:text-indigo-300"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Admin Overview
        </Link>
      </div>

      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight text-[#111827] dark:text-white">User Directory</h2>
          <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
            Manage registered student, faculty, and administrator accounts across SSDP.
          </p>
        </div>
        <Button size="sm" onClick={() => setOpen(true)}>
          <Plus className="h-4 w-4" /> Provision Faculty
        </Button>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {[
            ["", "All"],
            ["student", "Student"],
            ["faculty", "Faculty"],
            ["admin", "Admin"],
          ].map(([val, label]) => (
            <button
              key={val || "all"}
              type="button"
              onClick={() => setRoleFilter(val)}
              className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
                roleFilter === val
                  ? "bg-violet-600 text-white shadow-sm"
                  : "border border-slate-300 bg-white text-[#374151] hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800"
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            loadUsers();
          }}
          className="flex flex-wrap gap-2"
        >
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-[#4B5563] dark:text-slate-400" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search name, email, USN..."
              className="w-64 rounded-xl border border-slate-300 bg-white py-2 pl-9 pr-3 text-sm text-[#111827] placeholder:text-[#6B7280] focus:border-violet-500 focus:outline-none dark:border-slate-700 dark:bg-[#0c1326] dark:text-white dark:placeholder:text-slate-400"
            />
          </div>
          <Button type="submit" size="sm">Filter</Button>
        </form>
      </div>

      {loading ? (
        <Spinner label="Loading users..." />
      ) : (
        <Card className="overflow-x-auto p-6">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 text-xs font-bold uppercase tracking-wider text-[#374151] dark:border-slate-800 dark:text-slate-300">
              <tr>
                <th className="py-3 pr-4">Name / Email</th>
                <th className="py-3 px-4">Role</th>
                <th className="py-3 px-4">USN / Department</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 pl-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800/70">
              {users.length === 0 ? (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-sm text-[#4B5563] dark:text-slate-400">
                    No matching accounts found.
                  </td>
                </tr>
              ) : (
                users.map((u) => {
                  const isSelf = u.id === currentUser?.id;
                  return (
                    <tr key={u.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-900/40">
                      <td className="py-3.5 pr-4">
                        <p className="font-semibold text-[#111827] dark:text-white">{u.full_name}</p>
                        <p className="text-xs text-[#4B5563] dark:text-slate-400">{u.email}</p>
                      </td>
                      <td className="py-3.5 px-4">
                        <Badge tone="indigo">{u.role?.toUpperCase()}</Badge>
                      </td>
                      <td className="py-3.5 px-4 text-xs font-medium text-[#374151] dark:text-slate-300">
                        {u.usn || u.department || u.branch || "—"}
                      </td>
                      <td className="py-3.5 px-4">
                        <Badge tone={u.is_active ? "emerald" : "amber"}>
                          {u.is_active ? "Active" : "Inactive"}
                        </Badge>
                      </td>
                      <td className="py-3.5 pl-4 text-right">
                        <Button
                          size="sm"
                          variant="secondary"
                          disabled={isSelf && u.is_active}
                          onClick={() => handleToggleClick(u)}
                        >
                          {isSelf && u.is_active ? "Current Admin" : u.is_active ? "Deactivate" : "Activate"}
                        </Button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </Card>
      )}

      {/* Provision Faculty Modal */}
      <Modal open={open} onClose={() => setOpen(false)} title="Provision Faculty Account">
        <form onSubmit={handleCreateFaculty} className="space-y-4">
          <div>
            <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Full Name</label>
            <input
              required
              placeholder="e.g. Dr. Meera Nair"
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Faculty Email</label>
            <input
              required
              type="email"
              placeholder="faculty@ssdp.edu"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Department</label>
            <input
              required
              placeholder="Department"
              value={form.department}
              onChange={(e) => setForm({ ...form, department: e.target.value })}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Temporary Password</label>
            <input
              required
              minLength={8}
              type="password"
              placeholder="Minimum 8 characters"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
          </div>
          <Button type="submit" loading={submitting} className="w-full">
            Create Faculty Record
          </Button>
        </form>
      </Modal>

      {/* Deactivate Confirmation Modal */}
      <Modal
        open={Boolean(confirmUser)}
        onClose={() => setConfirmUser(null)}
        title="Confirm Account Deactivation"
      >
        <div className="space-y-4">
          <p className="text-sm text-[#374151] dark:text-slate-300">
            Are you sure you want to deactivate <strong>{confirmUser?.full_name}</strong> ({confirmUser?.email})? They will not be able to sign in until reactivated.
          </p>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setConfirmUser(null)}>
              Cancel
            </Button>
            <Button variant="danger" onClick={() => performToggleStatus(confirmUser)}>
              Confirm Deactivate
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
