import { useMemo, useState } from "react";
import {
  Activity, ArrowRight, BriefcaseBusiness, CheckCircle2, ChevronDown,
  CircleHelp, ClipboardCheck, FileText, Info, LoaderCircle, RotateCcw,
  ShieldCheck, Sparkles, UserRound, XCircle
} from "lucide-react";

const emptyCandidate = {
  candidate_id: "C-1001",
  skills: "Python, FastAPI, SQL, Docker",
  experience_years: "4",
  education_level: "Bachelor",
  education_field: "Computer Science",
  preferred_locations: "Remote, Kolkata",
  notice_period_days: "30",
  work_authorization: "India"
};

const emptyJob = {
  job_id: "J-2001",
  mandatory_skills: "Python, FastAPI, SQL",
  minimum_experience_years: "3",
  location: "Remote",
  minimum_education_level: "Bachelor",
  required_work_authorization: "India",
  employment_restrictions: ""
};

function splitList(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

function buildPayload(candidate, job) {
  const experience = candidate.experience_years.trim();
  const notice = candidate.notice_period_days.trim();
  const minExperience = job.minimum_experience_years.trim();

  return {
    candidate: {
      candidate_id: candidate.candidate_id.trim(),
      skills: splitList(candidate.skills),
      experience_years: experience === "" ? null : Number(experience),
      education: candidate.education_level.trim()
        ? { level: candidate.education_level.trim(), field: candidate.education_field.trim() || null }
        : null,
      preferred_locations: splitList(candidate.preferred_locations),
      notice_period_days: notice === "" ? null : Number(notice),
      work_authorization: candidate.work_authorization.trim() || null
    },
    job: {
      job_id: job.job_id.trim(),
      mandatory_skills: splitList(job.mandatory_skills),
      minimum_experience_years: minExperience === "" ? null : Number(minExperience),
      location: job.location.trim() || null,
      minimum_education_level: job.minimum_education_level.trim() || null,
      required_work_authorization: job.required_work_authorization.trim() || null,
      employment_restrictions: splitList(job.employment_restrictions)
    }
  };
}

function Field({ label, value, onChange, placeholder, type = "text", hint, min, step }) {
  return (
    <label className="field">
      <span>{label}</span>
      <input
        type={type}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        min={min}
        step={step}
      />
      {hint && <small>{hint}</small>}
    </label>
  );
}

function TextAreaField({ label, value, onChange, placeholder, hint }) {
  return (
    <label className="field">
      <span>{label}</span>
      <textarea value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} rows="2" />
      {hint && <small>{hint}</small>}
    </label>
  );
}

function SectionHeader({ icon: Icon, title, description, number }) {
  return (
    <div className="section-heading">
      <div className="section-icon"><Icon size={18} /></div>
      <div className="section-title">
        <div className="eyebrow">SECTION {number}</div>
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
    </div>
  );
}

function ResultPanel({ result, onClear }) {
  if (!result) return (
    <div className="empty-result">
      <div className="empty-illustration"><ClipboardCheck size={30} /></div>
      <h3>Your decision will appear here</h3>
      <p>Enter a candidate profile and job requirements, then run the eligibility evaluation.</p>
      <div className="empty-note"><ShieldCheck size={15} /> Mandatory rules cannot be overridden by skill score.</div>
    </div>
  );

  const decision = result.decision || "NEEDS_REVIEW";
  const decisionClass = decision.toLowerCase();
  const confidence = Math.round((result.confidence_score || 0) * 100);
  const skill = Math.round((result.skill_match_score || 0) * 100);

  return (
    <div className="result-content">
      <div className={`decision-banner ${decisionClass}`}>
        <div className="decision-symbol">
          {decision === "ELIGIBLE" ? <CheckCircle2 size={23} /> :
           decision === "NOT_ELIGIBLE" ? <XCircle size={23} /> : <CircleHelp size={23} />}
        </div>
        <div>
          <div className="eyebrow">ELIGIBILITY DECISION</div>
          <h3>{decision.replaceAll("_", " ")}</h3>
          <p>{decision === "ELIGIBLE" ? "The candidate meets the evaluated requirements." :
              decision === "NOT_ELIGIBLE" ? "One or more mandatory requirements are not met." :
              "More information or human review is required."}</p>
        </div>
      </div>

      <div className="metrics-grid">
        <div className="metric-card">
          <div className="metric-top"><span>Confidence indicator</span><Info size={14} /></div>
          <strong>{confidence}%</strong>
          <div className="progress"><i style={{ width: `${confidence}%` }} /></div>
          <small>Completeness and consistency, not probability</small>
        </div>
        <div className="metric-card">
          <div className="metric-top"><span>Skill match</span><Sparkles size={14} /></div>
          <strong>{skill}%</strong>
          <div className="progress skill-progress"><i style={{ width: `${skill}%` }} /></div>
          <small>Matched mandatory skills</small>
        </div>
      </div>

      <div className="result-block">
        <h4><CheckCircle2 size={16} /> Supporting reasons</h4>
        {result.supporting_reasons?.length
          ? <ul className="reason-list">{result.supporting_reasons.map((x, i) => <li key={i}>{x}</li>)}</ul>
          : <p className="muted">No supporting reasons returned.</p>}
      </div>
      <div className="result-block">
        <h4><XCircle size={16} /> Missing qualifications</h4>
        {result.missing_qualifications?.length
          ? <ul className="reason-list issue-list">{result.missing_qualifications.map((x, i) => <li key={i}>{x}</li>)}</ul>
          : <p className="muted">No missing qualifications reported.</p>}
      </div>
      <div className="result-block">
        <h4><CircleHelp size={16} /> Unresolved information</h4>
        {result.unresolved_information?.length
          ? <ul className="reason-list review-list">{result.unresolved_information.map((x, i) => <li key={i}>{x}</li>)}</ul>
          : <p className="muted">No unresolved information.</p>}
      </div>
      {result.warnings?.length > 0 && (
        <div className="result-block">
          <h4><Info size={16} /> Warnings</h4>
          <ul className="reason-list review-list">{result.warnings.map((x, i) => <li key={i}>{x}</li>)}</ul>
        </div>
      )}
      <div className="verification-row">
        <span><ShieldCheck size={16} /> Decision verification</span>
        <strong className={result.verification_passed ? "verified" : "not-verified"}>
          {result.verification_passed ? "Passed" : "Needs attention"}
        </strong>
      </div>
      <details className="confidence-details">
        <summary>How confidence is calculated <ChevronDown size={15} /></summary>
        <p>{result.confidence_method}</p>
      </details>
      <button className="secondary-button full-button" onClick={onClear}><RotateCcw size={15} /> Clear result</button>
    </div>
  );
}

export default function App() {
  const [candidate, setCandidate] = useState(emptyCandidate);
  const [job, setJob] = useState(emptyJob);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [apiStatus, setApiStatus] = useState("checking");
  const [resumeUploading, setResumeUploading] = useState(false);
  const [resumeMessage, setResumeMessage] = useState("");

  const updateCandidate = (key) => (value) => setCandidate((prev) => ({ ...prev, [key]: value }));
  const updateJob = (key) => (value) => setJob((prev) => ({ ...prev, [key]: value }));

  useMemo(() => {
    let active = true;
    fetch("/health")
      .then((res) => { if (!res.ok) throw new Error(); return res.json(); })
      .then(() => { if (active) setApiStatus("online"); })
      .catch(() => { if (active) setApiStatus("offline"); });
    return () => { active = false; };
  }, []);

  async function evaluate(event) {
    event.preventDefault();
    setError("");
    setResult(null);
    setLoading(true);
    try {
      const payload = buildPayload(candidate, job);
      const response = await fetch("/api/v1/eligibility/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await response.json();
      if (!response.ok) {
        const detail = Array.isArray(data.detail)
          ? data.detail.map((item) => `${item.loc?.join(".")}: ${item.msg}`).join(" | ")
          : data.detail || "Unable to evaluate this profile.";
        throw new Error(detail);
      }
      setResult(data);
    } catch (err) {
      setError(err.message || "Could not connect to the CareerPilot API.");
    } finally {
      setLoading(false);
    }
  }


  async function uploadResume(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    setError("");
    setResumeMessage("");
    if (file.size > 5 * 1024 * 1024) {
      setError("Resume exceeds the 5 MB upload limit.");
      event.target.value = "";
      return;
    }
    const formData = new FormData();
    formData.append("file", file);
    setResumeUploading(true);
    try {
      const response = await fetch("/api/v1/candidates/parse-resume", {
        method: "POST",
        body: formData
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Resume parsing failed.");
      const extracted = data.candidate;
      setCandidate((prev) => ({
        ...prev,
        skills: extracted.skills?.length ? extracted.skills.join(", ") : prev.skills,
        experience_years: extracted.experience_years != null ? String(extracted.experience_years) : prev.experience_years,
        education_level: extracted.education?.level || prev.education_level,
        education_field: extracted.education?.field || prev.education_field
      }));
      setResumeMessage(`${data.filename} parsed. Review populated fields and manually complete missing details.`);
    } catch (err) {
      setError(err.message || "Could not upload resume.");
    } finally {
      setResumeUploading(false);
      event.target.value = "";
    }
  }

  function loadExample() {
    setCandidate(emptyCandidate);
    setJob(emptyJob);
    setResult(null);
    setError("");
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="/">
          <div className="brand-mark"><Activity size={20} /></div>
          <span>careerpilot<span className="brand-ai">.ai</span></span>
        </a>
        <div className="topbar-right">
          <div className={`api-indicator ${apiStatus}`}>
            <span className="status-dot" />
            API {apiStatus === "checking" ? "CHECKING" : apiStatus.toUpperCase()}
          </div>
          <a className="docs-link" href="/docs" target="_blank" rel="noreferrer">API docs <ArrowRight size={14} /></a>
        </div>
      </header>

      <main className="main-container">
        <section className="hero">
          <div className="hero-copy">
            <div className="hero-kicker"><Sparkles size={14} /> INTELLIGENT ELIGIBILITY WORKSPACE</div>
            <h1>Find the right fit.<br /><span>With explainable AI.</span></h1>
            <p>Evaluate candidate qualifications against job requirements with transparent, consistent eligibility decisions.</p>
          </div>
          <div className="hero-card">
            <div className="hero-card-icon"><ShieldCheck size={21} /></div>
            <div><strong>Rules-first evaluation</strong><span>Mandatory criteria always take priority over match scores.</span></div>
          </div>
        </section>

        <div className="workspace-heading">
          <div><div className="eyebrow">ASSESSMENT WORKSPACE</div><h2>Candidate evaluation</h2></div>
          <button className="text-button" onClick={loadExample}><RotateCcw size={14} /> Load sample data</button>
        </div>

        <div className="workspace-grid">
          <form className="form-column" onSubmit={evaluate}>
            <section className="form-card">
              <SectionHeader icon={UserRound} number="01" title="Candidate profile" description="Enter the candidate's qualifications and preferences." />
              <div className="resume-upload">
                <div className="resume-upload-copy">
                  <div className="resume-upload-icon"><FileText size={17} /></div>
                  <div><strong>Upload candidate CV</strong><small>PDF, DOCX or TXT · Maximum 5 MB</small></div>
                </div>
                <label className="upload-button">
                  {resumeUploading ? <><LoaderCircle className="spin" size={14} /> Parsing...</> : "Choose CV"}
                  <input type="file" accept=".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain" onChange={uploadResume} disabled={resumeUploading} />
                </label>
                {resumeMessage && <p className="resume-success">{resumeMessage}</p>}
                <p className="resume-disclaimer">Extraction is heuristic. Review every field before evaluation. Use synthetic CVs only for this assessment.</p>
              </div>
              <div className="form-grid">
                <Field label="Candidate ID" value={candidate.candidate_id} onChange={updateCandidate("candidate_id")} placeholder="C-1001" />
                <Field label="Experience (years)" value={candidate.experience_years} onChange={updateCandidate("experience_years")} type="number" min="0" step="0.1" placeholder="e.g. 3" />
                <div className="span-two"><TextAreaField label="Skills" value={candidate.skills} onChange={updateCandidate("skills")} placeholder="Python, FastAPI, SQL" hint="Separate skills with commas." /></div>
                <Field label="Education level" value={candidate.education_level} onChange={updateCandidate("education_level")} placeholder="Bachelor" />
                <Field label="Education field" value={candidate.education_field} onChange={updateCandidate("education_field")} placeholder="Computer Science" />
                <div className="span-two"><TextAreaField label="Preferred locations" value={candidate.preferred_locations} onChange={updateCandidate("preferred_locations")} placeholder="Remote, Kolkata" hint="Separate locations with commas." /></div>
                <Field label="Notice period (days)" value={candidate.notice_period_days} onChange={updateCandidate("notice_period_days")} type="number" min="0" placeholder="30" />
                <Field label="Work authorization" value={candidate.work_authorization} onChange={updateCandidate("work_authorization")} placeholder="India" />
              </div>
            </section>

            <section className="form-card">
              <SectionHeader icon={BriefcaseBusiness} number="02" title="Job requirements" description="Define the mandatory requirements for this role." />
              <div className="form-grid">
                <Field label="Job ID" value={job.job_id} onChange={updateJob("job_id")} placeholder="J-2001" />
                <Field label="Minimum experience (years)" value={job.minimum_experience_years} onChange={updateJob("minimum_experience_years")} type="number" min="0" step="0.1" placeholder="3" />
                <div className="span-two"><TextAreaField label="Mandatory skills" value={job.mandatory_skills} onChange={updateJob("mandatory_skills")} placeholder="Python, FastAPI, SQL" hint="Separate skills with commas." /></div>
                <Field label="Job location" value={job.location} onChange={updateJob("location")} placeholder="Remote" />
                <Field label="Minimum education" value={job.minimum_education_level} onChange={updateJob("minimum_education_level")} placeholder="Bachelor" />
                <Field label="Required work authorization" value={job.required_work_authorization} onChange={updateJob("required_work_authorization")} placeholder="India" />
                <div className="span-two"><TextAreaField label="Employment restrictions" value={job.employment_restrictions} onChange={updateJob("employment_restrictions")} placeholder="Additional restrictions, if any" hint="Separate entries with commas. Use structured fields above for core requirements." /></div>
              </div>
            </section>
            {error && <div className="error-alert"><Info size={17} /><span>{error}</span></div>}
            <button className="evaluate-button" type="submit" disabled={loading}>
              {loading ? <><LoaderCircle className="spin" size={18} /> Evaluating candidate...</> : <><Sparkles size={17} /> Evaluate eligibility <ArrowRight size={17} /></>}
            </button>
            <p className="privacy-note"><ShieldCheck size={13} /> Assessment workspace. Use synthetic candidate data only.</p>
          </form>

          <aside className="result-column">
            <div className="result-card">
              <div className="result-card-header">
                <div><div className="eyebrow">ANALYSIS OUTPUT</div><h3>Eligibility report</h3></div>
                <div className="report-icon"><FileText size={18} /></div>
              </div>
              <ResultPanel result={result} onClear={() => setResult(null)} />
            </div>
            <div className="side-note">
              <ShieldCheck size={17} />
              <div><strong>Fair and auditable decisions</strong><p>A strong skill score cannot override failed mandatory eligibility requirements.</p></div>
            </div>
          </aside>
        </div>
        <footer><span>© 2026 CareerPilot AI</span><span>Standalone assessment prototype <i /> Synthetic data only</span></footer>
      </main>
    </div>
  );
}
