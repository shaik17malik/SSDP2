import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import {
  BookOpen,
  Building2,
  CheckCircle2,
  ChevronDown,
  Eye,
  EyeOff,
  GraduationCap,
  Hash,
  Loader2,
  Lock,
  Mail,
  Plus,
  Search,
  User,
  XCircle,
} from "lucide-react";
import { Button, Card } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

const COURSE_OPTIONS = ["B.E", "B.Tech", "B.Com", "B.Sc"];

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function RegisterPage({ embedded = false }) {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [usn, setUsn] = useState("");
  const [course, setCourse] = useState("");
  const [email, setEmail] = useState("");
  const [selectedInstitute, setSelectedInstitute] = useState(null);
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const [errors, setErrors] = useState({});
  const [usnStatus, setUsnStatus] = useState("idle");
  const [emailStatus, setEmailStatus] = useState("idle");
  const [submitting, setSubmitting] = useState(false);

  const [branchQuery, setBranchQuery] = useState("");
  const [branchOpen, setBranchOpen] = useState(false);
  const [branchHighlight, setBranchHighlight] = useState(0);
  const branchContainerRef = useRef(null);

  const [instituteQuery, setInstituteQuery] = useState("");
  const [instituteOpen, setInstituteOpen] = useState(false);
  const [instituteResults, setInstituteResults] = useState([]);
  const [instituteLoading, setInstituteLoading] = useState(false);
  const [instituteHighlight, setInstituteHighlight] = useState(0);
  const [customMode, setCustomMode] = useState(false);
  const [customInstituteName, setCustomInstituteName] = useState("");
  const [customInstituteCity, setCustomInstituteCity] = useState("");
  const [addingCustom, setAddingCustom] = useState(false);
  const instituteContainerRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (instituteContainerRef.current && !instituteContainerRef.current.contains(e.target)) {
        setInstituteOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("touchstart", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("touchstart", handleClickOutside);
    };
  }, []);

  useEffect(() => {
    const trimmed = usn.trim().toUpperCase();
    if (trimmed.length < 4) {
      setUsnStatus("idle");
      return;
    }
    setUsnStatus("checking");
    const timer = setTimeout(async () => {
      try {
        const res = await api.get("/auth/check-availability", { params: { usn: trimmed } });
        const avail = res.data.data.usn_available;
        setUsnStatus(avail ? "available" : "taken");
        setErrors((prev) => ({
          ...prev,
          usn: avail ? undefined : "This USN is already registered.",
        }));
      } catch {
        setUsnStatus("idle");
      }
    }, 350);
    return () => clearTimeout(timer);
  }, [usn]);

  useEffect(() => {
    const trimmed = email.trim().toLowerCase();
    if (!trimmed || !EMAIL_RE.test(trimmed)) {
      setEmailStatus("idle");
      return;
    }
    setEmailStatus("checking");
    const timer = setTimeout(async () => {
      try {
        const res = await api.get("/auth/check-availability", { params: { email: trimmed } });
        const avail = res.data.data.email_available;
        setEmailStatus(avail ? "available" : "taken");
        setErrors((prev) => ({
          ...prev,
          email: avail ? undefined : "This email address is already registered.",
        }));
      } catch {
        setEmailStatus("idle");
      }
    }, 350);
    return () => clearTimeout(timer);
  }, [email]);

  useEffect(() => {
    if (!instituteOpen && !instituteQuery.trim()) return;
    let active = true;
    setInstituteLoading(true);
    const timer = setTimeout(async () => {
      try {
        const q = selectedInstitute && instituteQuery === selectedInstitute.name ? "" : instituteQuery.trim();
        const res = await api.get("/institutes", { params: { q, limit: 15 } });
        if (!active) return;
        setInstituteResults(res.data.data.institutes || []);
        setInstituteHighlight(0);
      } catch {
        if (active) setInstituteResults([]);
      } finally {
        if (active) setInstituteLoading(false);
      }
    }, 200);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [instituteQuery, instituteOpen, selectedInstitute]);

  const selectBranch = (value) => {
    setBranch(value);
    setBranchQuery(value);
    setBranchOpen(false);
    setErrors((prev) => ({ ...prev, branch: undefined }));
  };

  const handleBranchKeyDown = (e) => {
    if (!branchOpen && (e.key === "ArrowDown" || e.key === "Enter")) {
      e.preventDefault();
      setBranchOpen(true);
      return;
    }
    if (!branchOpen) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setBranchHighlight((i) => Math.min(i + 1, Math.max(filteredBranches.length - 1, 0)));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setBranchHighlight((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (filteredBranches[branchHighlight]) {
        selectBranch(filteredBranches[branchHighlight]);
      }
    } else if (e.key === "Escape") {
      setBranchOpen(false);
    }
  };

  const selectInstitute = (inst) => {
    setSelectedInstitute(inst);
    setInstituteQuery(inst.name);
    setInstituteOpen(false);
    setCustomMode(false);
    setErrors((prev) => ({ ...prev, institute: undefined }));
  };

  const handleInstituteKeyDown = (e) => {
    if (!instituteOpen && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
      e.preventDefault();
      setInstituteOpen(true);
      return;
    }
    if (!instituteOpen) return;
    const totalOptions = instituteResults.length + 1;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setInstituteHighlight((i) => Math.min(i + 1, totalOptions - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setInstituteHighlight((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (instituteHighlight < instituteResults.length) {
        selectInstitute(instituteResults[instituteHighlight]);
      } else {
        setCustomMode(true);
        setCustomInstituteName(instituteQuery.trim());
        setInstituteOpen(false);
      }
    } else if (e.key === "Escape") {
      setInstituteOpen(false);
    }
  };

  const handleAddCustomInstitute = async () => {
    const clean = customInstituteName.trim();
    if (clean.length < 3) {
      setErrors((prev) => ({ ...prev, institute: "Please enter at least 3 characters for your institute name." }));
      return;
    }
    setAddingCustom(true);
    try {
      const res = await api.post("/institutes", {
        name: clean,
        city: customInstituteCity.trim(),
      });
      const created = res.data.data.institute;
      selectInstitute(created);
      toast.success(`Selected institute: ${created.name}`);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to add institute."));
    } finally {
      setAddingCustom(false);
    }
  };

  const validateAll = () => {
    const next = {};
    if (fullName.trim().length < 2) next.fullName = "Please enter your full name (at least 2 characters).";
    if (usn.trim().length < 4) {
      next.usn = "Please enter a valid University Seat Number (min. 4 chars).";
    } else if (usnStatus === "taken") {
      next.usn = "This USN is already registered.";
    }
    if (!course || !COURSE_OPTIONS.includes(course)) {
      next.course = "Please select your course.";
    }
    if (!EMAIL_RE.test(email.trim())) {
      next.email = "Please enter a valid email address.";
    } else if (emailStatus === "taken") {
      next.email = "This email address is already registered.";
    }
    const effectiveInstituteName = selectedInstitute?.name || "";
    if (!effectiveInstituteName) {
      next.institute = "Please select your Institute / College or add one via 'Other / Add Institute'.";
    }
    if (password.length < 8) {
      next.password = "Password must be at least 8 characters long.";
    }
    if (!confirmPassword) {
      next.confirmPassword = "Please confirm your password.";
    } else if (password !== confirmPassword) {
      next.confirmPassword = "Passwords do not match.";
    }
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;
    if (!validateAll()) {
      toast.error("Please fix the highlighted registration fields.");
      return;
    }

    setSubmitting(true);
    try {
      await register(
        {
          full_name: fullName.trim(),
          usn: usn.trim().toUpperCase(),
          course,
          email: email.trim().toLowerCase(),
          institute_id: selectedInstitute?.id || null,
          institute_name: selectedInstitute.name,
          password,
        },
        { autoLogin: false }
      );
      toast.success("Registration successful! Please sign in with your new account.");
      navigate("/login", { replace: true });
    } catch (err) {
      const msg = extractErrorMessage(err, "Registration failed.");
      const code = err?.response?.data?.error?.code;
      if (code === "USN_EXISTS") setErrors((p) => ({ ...p, usn: msg }));
      if (code === "EMAIL_EXISTS") setErrors((p) => ({ ...p, email: msg }));
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  const inputCls = (hasError) =>
    `w-full rounded-xl border bg-white py-2.5 pl-10 pr-3 text-sm text-slate-900 placeholder-slate-400 transition focus:outline-none focus:ring-2 dark:bg-[#070b19] dark:text-white dark:placeholder-slate-500 ${
      hasError
        ? "border-rose-500 focus:border-rose-500 focus:ring-rose-500/20"
        : "border-violet-200 hover:border-violet-300 focus:border-violet-600 focus:ring-violet-500/20 dark:border-slate-700/80 dark:hover:border-slate-600 dark:focus:border-indigo-500"
    }`;

  const labelCls = "mb-1.5 block text-xs font-semibold text-slate-900 dark:text-slate-200";

  return (
    <div className={embedded ? "w-full" : "flex min-h-screen items-center justify-center bg-gradient-to-br from-[#f5f3ff] via-[#faf9ff] to-[#ede9fe] px-4 py-8 sm:px-6 dark:from-[#070b19] dark:via-[#0b1024] dark:to-[#111633]"}>
      <div className={embedded ? "w-full space-y-5" : "w-full max-w-3xl space-y-6"}>
        <div className="text-center">
          {!embedded && (
            <Link to="/" className="inline-flex items-center justify-center" aria-label="SSDP Home">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-600 to-purple-600 text-white shadow-lg shadow-violet-500/25">
                <GraduationCap className="h-6 w-6" />
              </div>
            </Link>
          )}
          <h1 className={`${embedded ? "text-left text-xl sm:text-2xl" : "mt-4 text-2xl sm:text-3xl"} font-extrabold tracking-tight text-[#1e1b4b] dark:text-white`}>
            Student Registration
          </h1>
          <p className={`mt-1.5 text-sm text-slate-600 dark:text-slate-400 ${embedded ? "text-left" : ""}`}>
            Create your student account and start developing your skills.
          </p>
        </div>

        <Card className="p-6 sm:p-8 shadow-xl shadow-violet-950/5">
          <form onSubmit={handleSubmit} noValidate className="space-y-5">
            {/* Row 1: Full Name (full width) */}
            <div>
              <label htmlFor="reg-fullname" className={labelCls}>
                Full Name <span className="text-rose-500">*</span>
              </label>
              <div className="relative">
                <User className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-violet-600/80 dark:text-slate-400" />
                <input
                  id="reg-fullname"
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => {
                    setFullName(e.target.value);
                    if (errors.fullName) setErrors((p) => ({ ...p, fullName: undefined }));
                  }}
                  placeholder="Enter your full name"
                  className={inputCls(errors.fullName)}
                />
              </div>
              {errors.fullName ? (
                <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">{errors.fullName}</p>
              ) : (
                <p className="mt-1 text-[11px] text-slate-600 dark:text-slate-400">Example: Sanjana</p>
              )}
            </div>

            {/* Row 2: USN | Course */}
            <div className="grid gap-5 md:grid-cols-2">
              <div>
                <label htmlFor="reg-usn" className={labelCls}>
                  University Seat Number (USN) <span className="text-rose-500">*</span>
                </label>
                <div className="relative">
                  <Hash className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-violet-600/80 dark:text-slate-400" />
                  <input
                    id="reg-usn"
                    type="text"
                    required
                    value={usn}
                    onChange={(e) => {
                      setUsn(e.target.value.toUpperCase());
                      if (errors.usn) setErrors((p) => ({ ...p, usn: undefined }));
                    }}
                    placeholder="Enter your University Seat Number"
                    className={`${inputCls(errors.usn || usnStatus === "taken")} pr-9 uppercase`}
                  />
                  <div className="pointer-events-none absolute right-3 top-3">
                    {usnStatus === "checking" && <Loader2 className="h-4 w-4 animate-spin text-violet-600" />}
                    {usnStatus === "available" && <CheckCircle2 className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />}
                    {usnStatus === "taken" && <XCircle className="h-4 w-4 text-rose-600 dark:text-rose-400" />}
                  </div>
                </div>
                {errors.usn && <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">{errors.usn}</p>}
              </div>

              <div>
                <label htmlFor="reg-course" className={labelCls}>
                  Course <span className="text-rose-500">*</span>
                </label>
                <div className="relative">
                  <GraduationCap className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-violet-600/80 dark:text-slate-400" />
                  <select
                    id="reg-course"
                    required
                    value={course}
                    onChange={(e) => {
                      setCourse(e.target.value);
                      if (errors.course) setErrors((p) => ({ ...p, course: undefined }));
                    }}
                    className={`w-full appearance-none rounded-xl border bg-white py-2.5 pl-10 pr-10 text-sm transition focus:outline-none focus:ring-2 dark:bg-[#070b19] ${
                      course ? "text-slate-900 dark:text-white" : "text-slate-400 dark:text-slate-500"
                    } ${
                      errors.course
                        ? "border-rose-500 focus:border-rose-500 focus:ring-rose-500/20"
                        : "border-violet-200 hover:border-violet-300 focus:border-violet-600 focus:ring-violet-500/20 dark:border-slate-700/80 dark:focus:border-indigo-500"
                    }`}
                  >
                    <option value="" disabled className="bg-white text-slate-400 dark:bg-[#0c1326]">
                      Select your course
                    </option>
                    {COURSE_OPTIONS.map((opt) => (
                      <option key={opt} value={opt} className="bg-white text-slate-900 dark:bg-[#0c1326] dark:text-white">
                        {opt}
                      </option>
                    ))}
                  </select>
                  <ChevronDown className="pointer-events-none absolute right-3 top-3 h-4 w-4 text-slate-500 dark:text-slate-400" />
                </div>
                {errors.course && <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">{errors.course}</p>}
              </div>
            </div>

            {/* Row 3: Email Address */}
            <div className="grid gap-5">

              <div>
                <label htmlFor="reg-email" className={labelCls}>
                  Email Address <span className="text-rose-500">*</span>
                </label>
                <div className="relative">
                  <Mail className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-violet-600/80 dark:text-slate-400" />
                  <input
                    id="reg-email"
                    type="email"
                    required
                    autoComplete="email"
                    value={email}
                    onChange={(e) => {
                      setEmail(e.target.value);
                      if (errors.email) setErrors((p) => ({ ...p, email: undefined }));
                    }}
                    placeholder="Enter your college or personal email address"
                    className={`${inputCls(errors.email || emailStatus === "taken")} pr-9`}
                  />
                  <div className="pointer-events-none absolute right-3 top-3">
                    {emailStatus === "checking" && <Loader2 className="h-4 w-4 animate-spin text-violet-600" />}
                    {emailStatus === "available" && <CheckCircle2 className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />}
                    {emailStatus === "taken" && <XCircle className="h-4 w-4 text-rose-600 dark:text-rose-400" />}
                  </div>
                </div>
                {errors.email && <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">{errors.email}</p>}
              </div>
            </div>

            {/* Row 4: Institute / College (full width) */}
            <div ref={instituteContainerRef} className="relative">
              <label htmlFor="reg-institute" className={labelCls}>
                Institute / College <span className="text-rose-500">*</span>
              </label>
              <div className="relative">
                <Building2 className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-violet-600/80 dark:text-slate-400" />
                <input
                  id="reg-institute"
                  type="text"
                  role="combobox"
                  aria-expanded={instituteOpen}
                  aria-controls="institute-listbox"
                  aria-autocomplete="list"
                  value={instituteQuery}
                  onFocus={() => setInstituteOpen(true)}
                  onChange={(e) => {
                    const val = e.target.value;
                    setInstituteQuery(val);
                    setInstituteOpen(true);
                    if (selectedInstitute && val !== selectedInstitute.name) {
                      setSelectedInstitute(null);
                    }
                    if (errors.institute) setErrors((p) => ({ ...p, institute: undefined }));
                  }}
                  onKeyDown={handleInstituteKeyDown}
                  placeholder="Type to search your institute or college (e.g., PES, RVCE, BMS)"
                  className={`${inputCls(errors.institute)} pr-16`}
                />
                <div className="absolute right-2.5 top-2 flex items-center gap-1">
                  {instituteLoading && <Loader2 className="h-4 w-4 animate-spin text-violet-600" />}
                  <button
                    type="button"
                    aria-label="Toggle institute suggestions"
                    onClick={() => setInstituteOpen((o) => !o)}
                    className="rounded-lg p-1 text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
                  >
                    <ChevronDown className={`h-4 w-4 transition-transform ${instituteOpen ? "rotate-180" : ""}`} />
                  </button>
                </div>
              </div>

              {selectedInstitute && (
                <p className="mt-1.5 flex items-center gap-1.5 text-xs text-emerald-700 dark:text-emerald-400">
                  <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
                  <span>
                    Selected: <span className="font-semibold">{selectedInstitute.name}</span>
                  </span>
                </p>
              )}

              {instituteOpen && (
                <ul
                  id="institute-listbox"
                  role="listbox"
                  className="absolute z-40 mt-1.5 max-h-64 w-full overflow-y-auto rounded-xl border border-violet-200 bg-white py-1 shadow-2xl dark:border-slate-700 dark:bg-[#0c1326]"
                >
                  {instituteLoading ? (
                    <li className="flex items-center gap-2 px-4 py-3 text-xs text-slate-500 dark:text-slate-400">
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-violet-600" />
                      Searching institutes...
                    </li>
                  ) : instituteResults.length === 0 ? (
                    <li className="px-4 py-3 text-xs text-slate-500 dark:text-slate-400">
                      <Search className="mr-1.5 inline h-3.5 w-3.5 text-slate-400" />
                      No institutes found
                    </li>
                  ) : (
                    instituteResults.map((inst, idx) => (
                      <li
                        key={inst.id}
                        role="option"
                        aria-selected={selectedInstitute?.id === inst.id}
                        onMouseDown={(e) => {
                          e.preventDefault();
                          selectInstitute(inst);
                        }}
                        className={`cursor-pointer px-4 py-2.5 transition ${
                          idx === instituteHighlight
                            ? "bg-violet-100 text-violet-950 dark:bg-indigo-600/30 dark:text-white"
                            : "text-slate-800 hover:bg-violet-50 dark:text-slate-200 dark:hover:bg-slate-800/80"
                        }`}
                      >
                        <p className="text-xs font-semibold">{inst.name}</p>
                        {(inst.city || inst.state) && (
                          <p className="text-[11px] text-slate-500 dark:text-slate-400">
                            {[inst.city, inst.state].filter(Boolean).join(", ")}
                          </p>
                        )}
                      </li>
                    ))
                  )}

                  <li
                    role="option"
                    aria-selected={false}
                    onMouseDown={(e) => {
                      e.preventDefault();
                      setCustomMode(true);
                      setCustomInstituteName(instituteQuery.trim());
                      setInstituteOpen(false);
                    }}
                    className={`cursor-pointer border-t border-slate-200 px-4 py-2.5 text-xs font-semibold text-violet-700 transition dark:border-slate-800 dark:text-cyan-300 ${
                      instituteHighlight === instituteResults.length
                        ? "bg-violet-100 dark:bg-cyan-500/20"
                        : "hover:bg-violet-50 dark:hover:bg-slate-800/80"
                    }`}
                  >
                    <Plus className="mr-1.5 inline h-3.5 w-3.5" />
                    Other / Add Institute
                  </li>
                </ul>
              )}

              {customMode && (
                <div className="mt-3 rounded-xl border border-violet-200 bg-violet-50/70 p-4 space-y-3 dark:border-cyan-500/30 dark:bg-[#070b19]/90">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-semibold text-violet-800 dark:text-cyan-300">Add Your Institute / College</p>
                    <button
                      type="button"
                      onClick={() => setCustomMode(false)}
                      className="text-xs text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
                    >
                      Cancel
                    </button>
                  </div>
                  <div className="grid gap-3 sm:grid-cols-3">
                    <input
                      type="text"
                      value={customInstituteName}
                      onChange={(e) => setCustomInstituteName(e.target.value)}
                      placeholder="Full institute / college name"
                      className="sm:col-span-2 rounded-xl border border-violet-200 bg-white px-3 py-2 text-xs text-slate-900 placeholder-slate-400 focus:border-violet-600 focus:outline-none dark:border-slate-700 dark:bg-[#0c1326] dark:text-white"
                    />
                    <input
                      type="text"
                      value={customInstituteCity}
                      onChange={(e) => setCustomInstituteCity(e.target.value)}
                      placeholder="City (optional)"
                      className="rounded-xl border border-violet-200 bg-white px-3 py-2 text-xs text-slate-900 placeholder-slate-400 focus:border-violet-600 focus:outline-none dark:border-slate-700 dark:bg-[#0c1326] dark:text-white"
                    />
                  </div>
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    loading={addingCustom}
                    onClick={handleAddCustomInstitute}
                  >
                    <Plus className="h-3.5 w-3.5" /> Save & Select Institute
                  </Button>
                </div>
              )}

              {errors.institute && <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">{errors.institute}</p>}
            </div>

            {/* Row 5: Password | Confirm Password */}
            <div className="grid gap-5 md:grid-cols-2">
              <div>
                <label htmlFor="reg-password" className={labelCls}>
                  Password <span className="text-rose-500">*</span>
                </label>
                <div className="relative">
                  <Lock className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-violet-600/80 dark:text-slate-400" />
                  <input
                    id="reg-password"
                    type={showPassword ? "text" : "password"}
                    minLength={8}
                    required
                    autoComplete="new-password"
                    value={password}
                    onChange={(e) => {
                      setPassword(e.target.value);
                      if (errors.password) setErrors((p) => ({ ...p, password: undefined }));
                    }}
                    placeholder="Create a password (min. 8 characters)"
                    className={`${inputCls(errors.password)} pr-10`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((prev) => !prev)}
                    aria-label={showPassword ? "Hide password" : "Show password"}
                    className="absolute right-2.5 top-2 rounded-lg p-1 text-slate-500 transition hover:bg-violet-50 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-200 focus:outline-none"
                  >
                    {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
                {errors.password ? (
                  <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">{errors.password}</p>
                ) : (
                  <p className="mt-1 text-[11px] text-slate-600 dark:text-slate-400">Minimum 8 characters</p>
                )}
              </div>

              <div>
                <label htmlFor="reg-confirm-password" className={labelCls}>
                  Confirm Password <span className="text-rose-500">*</span>
                </label>
                <div className="relative">
                  <Lock className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-violet-600/80 dark:text-slate-400" />
                  <input
                    id="reg-confirm-password"
                    type={showConfirmPassword ? "text" : "password"}
                    required
                    autoComplete="new-password"
                    value={confirmPassword}
                    onChange={(e) => {
                      setConfirmPassword(e.target.value);
                      if (errors.confirmPassword) setErrors((p) => ({ ...p, confirmPassword: undefined }));
                    }}
                    placeholder="Re-enter your password"
                    className={`${inputCls(
                      errors.confirmPassword || (confirmPassword && confirmPassword !== password)
                    )} pr-10`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword((prev) => !prev)}
                    aria-label={showConfirmPassword ? "Hide confirm password" : "Show confirm password"}
                    className="absolute right-2.5 top-2 rounded-lg p-1 text-slate-500 transition hover:bg-violet-50 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-200 focus:outline-none"
                  >
                    {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
                {errors.confirmPassword ? (
                  <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">{errors.confirmPassword}</p>
                ) : confirmPassword && confirmPassword !== password ? (
                  <p className="mt-1 text-xs text-rose-600 dark:text-rose-400">Passwords do not match.</p>
                ) : confirmPassword && confirmPassword === password ? (
                  <p className="mt-1 text-xs text-emerald-700 dark:text-emerald-400">Passwords match</p>
                ) : null}
              </div>
            </div>

            <Button type="submit" loading={submitting} disabled={submitting} className="w-full" size="lg">
              Create Student Account
            </Button>
          </form>

          <p className="mt-5 text-center text-xs text-slate-600 dark:text-slate-400">
            Already registered?{" "}
            <Link to="/login" className="font-semibold text-violet-600 hover:text-violet-500 dark:text-indigo-400">
              Sign in
            </Link>
          </p>
        </Card>
      </div>
    </div>
  );
}
