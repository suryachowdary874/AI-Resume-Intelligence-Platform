import { useEffect, useState } from "react";
import "./App.css";

const API_BASE_URL = "https://ai-resume-intelligence-platform-sbkv.onrender.com";

function navigate(path) {
  window.history.pushState({}, "", path);
  window.dispatchEvent(new PopStateEvent("popstate"));
}


/* =========================================================
   ROLE SELECTION
========================================================= */

function RoleSelection() {
  return (
    <div className="app-shell role-selection-page">
      <div className="background-glow glow-one" />
      <div className="background-glow glow-two" />

      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">AI</div>

          <div>
            <div className="brand-name">
              Resume Intelligence
            </div>

            <div className="brand-caption">
              AI-powered recruitment platform
            </div>
          </div>
        </div>

        <div className="topbar-status">
          <span className="status-dot" />
          Platform online
        </div>
      </header>

      <main className="role-main">
        <div className="role-intro">
          <div className="eyebrow">
            AI RESUME INTELLIGENCE PLATFORM
          </div>

          <h1>
            Recruitment,
            <span> reimagined.</span>
          </h1>

          <p>
            Choose your workspace and continue to the
            experience built for you.
          </p>
        </div>

        <div className="role-grid">
          <button
            className="role-card role-card-applicant"
            onClick={() => navigate("/applicant")}
          >
            <div className="role-card-top">
              <span className="role-number">01</span>
              <span className="role-arrow">↗</span>
            </div>

            <div className="role-icon">◇</div>

            <div className="role-card-content">
              <div className="role-label">
                FOR CANDIDATES
              </div>

              <h2>Applicant</h2>

              <p>
                Open your recruitment invitation and
                submit your resume securely.
              </p>
            </div>

            <div className="role-card-footer">
              <span>Candidate workspace</span>
              <span>Continue →</span>
            </div>
          </button>

          <button
            className="role-card role-card-recruiter"
            onClick={() => navigate("/company")}
          >
            <div className="role-card-top">
              <span className="role-number">02</span>
              <span className="role-arrow">↗</span>
            </div>

            <div className="role-icon recruiter-icon">
              ◈
            </div>

            <div className="role-card-content">
              <div className="role-label">
                FOR RECRUITERS
              </div>

              <h2>Recruiter</h2>

              <p>
                Create recruitment drives, share
                application links, and manage candidates.
              </p>
            </div>

            <div className="role-card-footer">
              <span>Recruiter workspace</span>
              <span>Continue →</span>
            </div>
          </button>
        </div>
      </main>

      <footer className="footer">
        <span>AI Resume Intelligence Platform</span>
        <span>Candidate & Recruiter Workspace</span>
      </footer>
    </div>
  );
}


/* =========================================================
   APPLICANT ENTRY
========================================================= */

function ApplicantEntry() {
  const [link, setLink] = useState("");
  const [error, setError] = useState("");

  const handleContinue = () => {
    setError("");

    const trimmed = link.trim();

    if (!trimmed) {
      setError(
        "Paste the recruitment application link you received."
      );
      return;
    }

    try {
      const url = new URL(trimmed);

      const parts = url.pathname
        .split("/")
        .filter(Boolean);

      if (parts[0] !== "apply" || !parts[1]) {
        throw new Error();
      }

      navigate(`/apply/${parts[1]}`);
    } catch {
      setError(
        "That doesn't look like a valid recruitment link."
      );
    }
  };

  return (
    <div className="app-shell entry-page">
      <div className="background-glow glow-one" />
      <div className="background-glow glow-two" />

      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">AI</div>

          <div>
            <div className="brand-name">
              Resume Intelligence
            </div>

            <div className="brand-caption">
              Applicant workspace
            </div>
          </div>
        </div>

        <button
          className="ghost-button"
          onClick={() => navigate("/")}
        >
          ← Back
        </button>
      </header>

      <main className="entry-main">
        <div className="entry-copy">
          <div className="eyebrow">
            APPLICANT PORTAL
          </div>

          <h1>
            Your next
            <span> opportunity starts here.</span>
          </h1>

          <p>
            Use the recruitment link provided by the company
            to open the position and submit your resume.
          </p>
        </div>

        <section className="entry-card">
          <div className="card-kicker">
            APPLICATION LINK
          </div>

          <h2>
            Enter your recruitment link
          </h2>

          <p className="entry-card-copy">
            Paste the link you received from the recruiter.
          </p>

          <input
            className="premium-input"
            type="url"
            value={link}
            onChange={(event) =>
              setLink(event.target.value)
            }
            placeholder="http://localhost:5173/apply/..."
            onKeyDown={(event) => {
              if (event.key === "Enter") {
                handleContinue();
              }
            }}
          />

          {error && (
            <div className="upload-error">
              {error}
            </div>
          )}

          <button
            className="primary-button"
            onClick={handleContinue}
          >
            <span>Open application</span>
            <span>→</span>
          </button>
        </section>
      </main>
    </div>
  );
}


/* =========================================================
   CANDIDATE APPLICATION
========================================================= */

function ApplicantDashboard() {
  const pathParts = window.location.pathname
    .split("/")
    .filter(Boolean);

  const driveId =
    pathParts[0] === "apply"
      ? pathParts[1]
      : null;

  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [applicationSubmitted, setApplicationSubmitted] =
    useState(false);
  const [uploadError, setUploadError] = useState("");

  const [drive, setDrive] = useState(null);
  const [driveLoading, setDriveLoading] = useState(true);
  const [driveError, setDriveError] = useState("");

  useEffect(() => {
    async function loadDrive() {
      try {
        const response = await fetch(
          `${API_BASE_URL}/application/drive/${driveId}`
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(
            data.detail ||
              "Unable to load recruitment drive."
          );
        }

        setDrive(data);
      } catch (error) {
        console.error("DRIVE LOAD ERROR:", error);

        setDriveError(
          error.message ||
            "Unable to load recruitment drive."
        );
      } finally {
        setDriveLoading(false);
      }
    }

    if (driveId) {
      loadDrive();
    } else {
      setDriveLoading(false);
      setDriveError("Invalid recruitment link.");
    }
  }, [driveId]);

  const handleResumeUpload = async () => {
    if (!file || !driveId) {
      return;
    }

    setUploading(true);
    setApplicationSubmitted(false);
    setUploadError("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/resume/apply/${encodeURIComponent(
          driveId
        )}`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Resume submission failed."
        );
      }

      console.log("APPLICATION SUBMITTED:", data);

      setApplicationSubmitted(true);
      setFile(null);
    } catch (error) {
      console.error("APPLICATION ERROR:", error);

      setUploadError(
        error.message ||
          "Something went wrong while submitting your resume."
      );
    } finally {
      setUploading(false);
    }
  };

  if (driveLoading) {
    return (
      <div className="app-shell">
        <div className="background-glow glow-one" />
        <div className="background-glow glow-two" />

        <div className="screen-message">
          Loading recruitment...
        </div>
      </div>
    );
  }

  if (driveError) {
    return (
      <div className="app-shell">
        <div className="background-glow glow-one" />
        <div className="background-glow glow-two" />

        <div className="screen-message screen-error">
          {driveError}
        </div>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <div className="background-glow glow-one" />
      <div className="background-glow glow-two" />

      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">AI</div>

          <div>
            <div className="brand-name">
              Resume Intelligence
            </div>

            <div className="brand-caption">
              Applicant workspace
            </div>
          </div>
        </div>

        <div className="topbar-status">
          <span className="status-dot" />
          Secure submission
        </div>
      </header>

      <main className="hero">
        <section className="hero-copy">
          <div className="eyebrow">
            RECRUITMENT OPPORTUNITY
          </div>

          <h1>
            Turn your resume into
            <span> opportunity.</span>
          </h1>

          <p className="job-description">
            {drive?.job_description}
          </p>

          <div className="job-meta">
            <span>{drive?.job_title}</span>
            <span>AI evaluation</span>
            <span>Secure submission</span>
          </div>
        </section>

        <section className="upload-card">
          <div className="card-header">
            <div>
              <div className="card-kicker">
                {drive?.job_title ||
                  "CANDIDATE PORTAL"}
              </div>

              <h2>
                {applicationSubmitted
                  ? "Application submitted"
                  : "Upload your resume"}
              </h2>
            </div>

            <div className="secure-badge">
              SECURE
            </div>
          </div>

          {applicationSubmitted ? (
            <div className="submission-success">
              <div className="success-icon">
                ✓
              </div>

              <div className="success-title">
                Resume submitted successfully
              </div>

              <div className="success-message">
                Please check your email for the result.
              </div>
            </div>
          ) : (
            <>
              <label
                className={`drop-zone ${
                  file ? "has-file" : ""
                }`}
                htmlFor="resume-upload"
              >
                <input
                  id="resume-upload"
                  type="file"
                  accept=".pdf,.docx"
                  onChange={(event) => {
                    const selectedFile =
                      event.target.files?.[0] ||
                      null;

                    setFile(selectedFile);
                    setApplicationSubmitted(false);
                    setUploadError("");
                  }}
                />

                <div className="upload-icon">
                  ↑
                </div>

                {file ? (
                  <>
                    <div className="file-name">
                      {file.name}
                    </div>

                    <div className="file-meta">
                      {(
                        file.size /
                        1024 /
                        1024
                      ).toFixed(2)}{" "}
                      MB · Ready to submit
                    </div>
                  </>
                ) : (
                  <>
                    <div className="drop-title">
                      Drop your resume here
                    </div>

                    <div className="drop-subtitle">
                      or click to browse your files
                    </div>
                  </>
                )}
              </label>

              <div className="requirements">
                <span>PDF or DOCX</span>
                <span>Max 10 MB</span>
                <span>Protected submission</span>
              </div>

              <button
                className="primary-button"
                disabled={!file || uploading}
                onClick={handleResumeUpload}
              >
                <span>
                  {uploading
                    ? "Analyzing your resume..."
                    : "Submit resume"}
                </span>

                <span>
                  {uploading ? "..." : "→"}
                </span>
              </button>

              {uploadError && (
                <div className="upload-error">
                  {uploadError}
                </div>
              )}
            </>
          )}
        </section>
      </main>

      <footer className="footer">
        <span>
          AI Resume Intelligence Platform
        </span>

        <span>
          Applicant workspace
        </span>
      </footer>
    </div>
  );
}


/* =========================================================
   RECRUITER ACCESS
========================================================= */

function RecruiterAccess() {
  const [mode, setMode] = useState("choice");

  // Register
  const [companyName, setCompanyName] = useState("");
  const [jobTitle, setJobTitle] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [criteria, setCriteria] = useState("70");

  // Login
  const [companyId, setCompanyId] = useState("");
  const [driveId, setDriveId] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [registeredDrive, setRegisteredDrive] =
    useState(null);

  const [copied, setCopied] = useState(false);

  /* ---------------------------------------------------------
     REGISTER
  --------------------------------------------------------- */

  const handleRegister = async () => {
    if (
      !companyName.trim() ||
      !jobTitle.trim() ||
      !jobDescription.trim() ||
      !criteria
    ) {
      setError(
        "Please complete all recruitment details."
      );
      return;
    }

    const criteriaNumber = Number(criteria);

    if (
      Number.isNaN(criteriaNumber) ||
      criteriaNumber < 0 ||
      criteriaNumber > 100
    ) {
      setError(
        "ATS criteria must be between 0 and 100."
      );
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/application/company/register`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            company_name: companyName.trim(),
            job_title: jobTitle.trim(),
            job_description: jobDescription.trim(),
            criteria: criteriaNumber,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Unable to create recruitment drive."
        );
      }

      console.log(
        "RECRUITMENT REGISTERED:",
        data
      );

      setRegisteredDrive(data.company);
    } catch (error) {
      console.error("REGISTER ERROR:", error);

      setError(
        error.message ||
          "Unable to create recruitment drive."
      );
    } finally {
      setLoading(false);
    }
  };

  /* ---------------------------------------------------------
     LOGIN
  --------------------------------------------------------- */

  const handleLogin = async () => {
    if (!companyId.trim() || !driveId.trim()) {
      setError(
        "Please enter both Company ID and Drive ID."
      );
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/application/company/login`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            company_id: companyId.trim(),
            drive_id: driveId.trim(),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Invalid company ID or drive ID."
        );
      }

      navigate(
        `/company/dashboard/${encodeURIComponent(
          data.company.company_id
        )}/${encodeURIComponent(
          data.company.drive_id
        )}`
      );
    } catch (error) {
      console.error("LOGIN ERROR:", error);

      setError(
        error.message ||
          "Unable to login."
      );
    } finally {
      setLoading(false);
    }
  };

  /* ---------------------------------------------------------
     COPY APPLICATION LINK
  --------------------------------------------------------- */

  const handleCopyLink = async () => {
    if (!registeredDrive?.application_link) {
      return;
    }

    try {
      await navigator.clipboard.writeText(
        registeredDrive.application_link
      );

      setCopied(true);

      setTimeout(() => {
        setCopied(false);
      }, 1800);
    } catch {
      setError(
        "Unable to copy the application link."
      );
    }
  };

  /* ---------------------------------------------------------
     REGISTRATION SUCCESS
  --------------------------------------------------------- */

  if (registeredDrive) {
    return (
      <div className="app-shell recruiter-page">
        <div className="background-glow glow-one" />
        <div className="background-glow glow-two" />

        <header className="topbar">
          <div className="brand">
            <div className="brand-mark">AI</div>

            <div>
              <div className="brand-name">
                Resume Intelligence
              </div>

              <div className="brand-caption">
                Recruiter workspace
              </div>
            </div>
          </div>

          <button
            className="ghost-button"
            onClick={() => navigate("/")}
          >
            ← Exit
          </button>
        </header>

        <main className="registration-success-main">
          <div className="eyebrow">
            RECRUITMENT DRIVE CREATED
          </div>

          <h1>
            Your hiring
            <span> space is ready.</span>
          </h1>

          <p>
            The recruitment drive has been created.
            Share the application link below with
            candidates.
          </p>

          <section className="success-drive-card">
            <div className="success-drive-icon">
              ✓
            </div>

            <div className="success-drive-title">
              {registeredDrive.job_title}
            </div>

            <div className="success-drive-meta">
              Recruitment drive created successfully
            </div>

            <div className="credential-grid">
              <div className="credential-item">
                <span>COMPANY ID</span>
                <strong>
                  {registeredDrive.company_id}
                </strong>
              </div>

              <div className="credential-item">
                <span>DRIVE ID</span>
                <strong>
                  {registeredDrive.drive_id}
                </strong>
              </div>
            </div>

            <div className="application-link-box">
              <div className="application-link-label">
                CANDIDATE APPLICATION LINK
              </div>

              <div className="application-link-value">
                {registeredDrive.application_link}
              </div>
            </div>

            <div className="success-actions">
              <button
                className="primary-button"
                onClick={handleCopyLink}
              >
                <span>
                  {copied
                    ? "Link copied"
                    : "Copy application link"}
                </span>

                <span>
                  {copied ? "✓" : "↗"}
                </span>
              </button>

              <button
                className="secondary-button"
                onClick={() =>
                  navigate(
                    `/company/dashboard/${registeredDrive.company_id}/${registeredDrive.drive_id}`
                  )
                }
              >
                Open dashboard →
              </button>
            </div>
          </section>
        </main>
      </div>
    );
  }

  /* ---------------------------------------------------------
     LOGIN / REGISTER CHOICE
  --------------------------------------------------------- */

  if (mode === "choice") {
    return (
      <div className="app-shell recruiter-page">
        <div className="background-glow glow-one" />
        <div className="background-glow glow-two" />

        <header className="topbar">
          <div className="brand">
            <div className="brand-mark">AI</div>

            <div>
              <div className="brand-name">
                Resume Intelligence
              </div>

              <div className="brand-caption">
                Recruiter workspace
              </div>
            </div>
          </div>

          <button
            className="ghost-button"
            onClick={() => navigate("/")}
          >
            ← Back
          </button>
        </header>

        <main className="recruiter-choice-main">
          <div className="recruiter-access-copy">
            <div className="eyebrow">
              RECRUITER PORTAL
            </div>

            <h1>
              Welcome to your
              <span> hiring command center.</span>
            </h1>

            <p>
              Sign in to an existing recruitment drive
              or create a new one.
            </p>
          </div>

          <div className="recruiter-choice-grid">
            <button
              className="recruiter-choice-card"
              onClick={() => {
                setMode("login");
                setError("");
              }}
            >
              <div className="choice-number">
                01
              </div>

              <div className="choice-symbol">
                →
              </div>

              <div className="choice-content">
                <div className="role-label">
                  EXISTING RECRUITER
                </div>

                <h2>Login</h2>

                <p>
                  Open an existing recruitment drive
                  and manage your candidates.
                </p>
              </div>

              <div className="choice-footer">
                Continue →
              </div>
            </button>

            <button
              className="recruiter-choice-card recruiter-register-card"
              onClick={() => {
                setMode("register");
                setError("");
              }}
            >
              <div className="choice-number">
                02
              </div>

              <div className="choice-symbol">
                +
              </div>

              <div className="choice-content">
                <div className="role-label">
                  NEW RECRUITER
                </div>

                <h2>Register</h2>

                <p>
                  Create a recruitment drive and
                  generate a candidate application link.
                </p>
              </div>

              <div className="choice-footer">
                Create drive →
              </div>
            </button>
          </div>
        </main>
      </div>
    );
  }

  /* ---------------------------------------------------------
     LOGIN
  --------------------------------------------------------- */

  if (mode === "login") {
    return (
      <div className="app-shell recruiter-page">
        <div className="background-glow glow-one" />
        <div className="background-glow glow-two" />

        <header className="topbar">
          <div className="brand">
            <div className="brand-mark">AI</div>

            <div>
              <div className="brand-name">
                Resume Intelligence
              </div>

              <div className="brand-caption">
                Recruiter login
              </div>
            </div>
          </div>

          <button
            className="ghost-button"
            onClick={() => {
              setMode("choice");
              setError("");
            }}
          >
            ← Back
          </button>
        </header>

        <main className="access-main">
          <div className="recruiter-access-copy">
            <div className="eyebrow">
              RECRUITER LOGIN
            </div>

            <h1>
              Continue where
              <span> you left off.</span>
            </h1>

            <p>
              Enter the Company ID and Drive ID
              generated when your recruitment drive
              was created.
            </p>
          </div>

          <section className="access-card">
            <div className="card-kicker">
              EXISTING DRIVE
            </div>

            <h2>Sign in</h2>

            <div className="form-stack">
              <div className="form-field">
                <label>Company ID</label>

                <input
                  className="premium-input"
                  value={companyId}
                  onChange={(event) =>
                    setCompanyId(
                      event.target.value
                    )
                  }
                  placeholder="Company UUID"
                />
              </div>

              <div className="form-field">
                <label>Drive ID</label>

                <input
                  className="premium-input"
                  value={driveId}
                  onChange={(event) =>
                    setDriveId(
                      event.target.value
                    )
                  }
                  placeholder="Recruitment drive UUID"
                />
              </div>
            </div>

            {error && (
              <div className="upload-error">
                {error}
              </div>
            )}

            <button
              className="primary-button"
              disabled={loading}
              onClick={handleLogin}
            >
              <span>
                {loading
                  ? "Signing in..."
                  : "Open dashboard"}
              </span>

              <span>
                {loading ? "..." : "→"}
              </span>
            </button>

            <div className="form-switch">
              New recruiter?

              <button
                type="button"
                onClick={() => {
                  setMode("register");
                  setError("");
                }}
              >
                Create a drive
              </button>
            </div>
          </section>
        </main>
      </div>
    );
  }

  /* ---------------------------------------------------------
     REGISTER
  --------------------------------------------------------- */

  return (
    <div className="app-shell recruiter-page">
      <div className="background-glow glow-one" />
      <div className="background-glow glow-two" />

      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">AI</div>

          <div>
            <div className="brand-name">
              Resume Intelligence
            </div>

            <div className="brand-caption">
              Create recruitment drive
            </div>
          </div>
        </div>

        <button
          className="ghost-button"
          onClick={() => {
            setMode("choice");
            setError("");
          }}
        >
          ← Back
        </button>
      </header>

      <main className="access-main register-main">
        <div className="recruiter-access-copy">
          <div className="eyebrow">
            NEW RECRUITMENT DRIVE
          </div>

          <h1>
            Build your
            <span> hiring workspace.</span>
          </h1>

          <p>
            Add the recruitment details once.
            The platform will generate the company
            and drive IDs automatically.
          </p>
        </div>

        <section className="access-card register-card">
          <div className="card-kicker">
            CREATE DRIVE
          </div>

          <h2>
            Recruitment details
          </h2>

          <div className="form-stack">
            <div className="form-field">
              <label>Company name</label>

              <input
                className="premium-input"
                value={companyName}
                onChange={(event) =>
                  setCompanyName(
                    event.target.value
                  )
                }
                placeholder="e.g. Acme Technologies"
              />
            </div>

            <div className="form-field">
              <label>Job title</label>

              <input
                className="premium-input"
                value={jobTitle}
                onChange={(event) =>
                  setJobTitle(
                    event.target.value
                  )
                }
                placeholder="e.g. Data Analyst Intern"
              />
            </div>

            <div className="form-field">
              <label>Job description</label>

              <textarea
                className="premium-input premium-textarea"
                value={jobDescription}
                onChange={(event) =>
                  setJobDescription(
                    event.target.value
                  )
                }
                placeholder="Describe the role, requirements and responsibilities..."
              />
            </div>

            <div className="form-field">
              <label>ATS criteria</label>

              <input
                className="premium-input"
                type="number"
                min="0"
                max="100"
                value={criteria}
                onChange={(event) =>
                  setCriteria(
                    event.target.value
                  )
                }
              />
            </div>
          </div>

          {error && (
            <div className="upload-error">
              {error}
            </div>
          )}

          <button
            className="primary-button"
            disabled={loading}
            onClick={handleRegister}
          >
            <span>
              {loading
                ? "Creating recruitment drive..."
                : "Create recruitment drive"}
            </span>

            <span>
              {loading ? "..." : "→"}
            </span>
          </button>

          <div className="form-switch">
            Already registered?

            <button
              type="button"
              onClick={() => {
                setMode("login");
                setError("");
              }}
            >
              Login instead
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}


/* =========================================================
   RECRUITER DASHBOARD
========================================================= */

function RecruiterDashboard() {
  const pathParts = window.location.pathname
    .split("/")
    .filter(Boolean);

  const companyId =
    pathParts[2] || null;

  const driveId =
    pathParts[3] || null;

  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionLoading, setActionLoading] = useState("");
  const [copied, setCopied] = useState(false);

  const loadDashboard = async () => {
    if (!companyId || !driveId) {
      setError(
        "Invalid recruiter dashboard link."
      );
      setLoading(false);
      return;
    }

    try {
      const response = await fetch(
        `${API_BASE_URL}/application/company/${companyId}/drive/${driveId}/dashboard`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Unable to load recruiter dashboard."
        );
      }

      setDashboard(data);
      setError("");
    } catch (error) {
      console.error(
        "DASHBOARD ERROR:",
        error
      );

      setError(
        error.message ||
          "Unable to load recruiter dashboard."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, [companyId, driveId]);

  const handleCandidateAction = async (
    candidateId,
    action
  ) => {
    const key =
      `${action}-${candidateId}`;

    setActionLoading(key);

    try {
      const response = await fetch(
        `${API_BASE_URL}/application/company/${companyId}/drive/${driveId}/candidate/${candidateId}/${action}`,
        {
          method: "POST",
        }
      );

      const data =
        await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            `Unable to ${action} candidate.`
        );
      }

      await loadDashboard();
    } catch (error) {
      console.error(error);

      alert(
        error.message ||
          "Candidate action failed."
      );
    } finally {
      setActionLoading("");
    }
  };

  const handleCopyLink = async () => {
    const applicationLink =
      `${window.location.origin}/apply/${driveId}`;

    try {
      await navigator.clipboard.writeText(
        applicationLink
      );

      setCopied(true);

      setTimeout(() => {
        setCopied(false);
      }, 1600);
    } catch {
      alert(
        "Unable to copy application link."
      );
    }
  };

  const handleExport = () => {
    window.open(
      `${API_BASE_URL}/application/company/${companyId}/drive/${driveId}/export/csv`,
      "_blank"
    );
  };

  if (loading) {
    return (
      <div className="app-shell">
        <div className="background-glow glow-one" />
        <div className="background-glow glow-two" />

        <div className="screen-message">
          Loading recruiter dashboard...
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="app-shell">
        <div className="background-glow glow-one" />
        <div className="background-glow glow-two" />

        <div className="screen-message screen-error">
          {error}
        </div>
      </div>
    );
  }

  const summary =
    dashboard?.summary || {};

  const selected =
    dashboard?.selected_candidates || [];

  const internship =
    dashboard?.internship_candidates || [];

  const shortlisted =
    dashboard?.shortlisted_candidates || [];

  const candidates = [
    ...selected,
    ...shortlisted,
    ...internship,
  ];

  return (
    <div className="app-shell recruiter-dashboard-page">
      <div className="background-glow glow-one" />
      <div className="background-glow glow-two" />

      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">AI</div>

          <div>
            <div className="brand-name">
              Resume Intelligence
            </div>

            <div className="brand-caption">
              Recruiter workspace
            </div>
          </div>
        </div>

        <div className="topbar-status">
          <span className="status-dot" />
          Live recruitment
        </div>
      </header>

      <main className="dashboard-main">
        <div className="dashboard-heading">
          <div>
            <div className="eyebrow">
              RECRUITMENT DASHBOARD
            </div>

            <h1>
              {dashboard?.drive?.job_title}
            </h1>

            <p>
              Monitor candidates and manage
              your recruitment pipeline.
            </p>
          </div>

          <button
            className="secondary-button"
            onClick={() => navigate("/company")}
          >
            Switch drive
          </button>
        </div>

        <section className="link-panel">
          <div>
            <div className="card-kicker">
              CANDIDATE APPLICATION LINK
            </div>

            <div className="application-link">
              {window.location.origin}/apply/
              {driveId}
            </div>
          </div>

          <button
            className="primary-button compact-button"
            onClick={handleCopyLink}
          >
            <span>
              {copied
                ? "Copied"
                : "Copy application link"}
            </span>

            <span>
              {copied ? "✓" : "↗"}
            </span>
          </button>
        </section>

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-label">
              APPLIED
            </div>

            <div className="stat-value">
              {summary.students_applied || 0}
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-label">
              SELECTED
            </div>

            <div className="stat-value">
              {summary.students_selected || 0}
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-label">
              SHORTLISTED
            </div>

            <div className="stat-value">
              {summary.students_shortlisted || 0}
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-label">
              REJECTED
            </div>

            <div className="stat-value">
              {summary.students_rejected || 0}
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-label">
              INTERNSHIP
            </div>

            <div className="stat-value">
              {summary.students_considered_for_internship || 0}
            </div>
          </div>
        </section>

        <section className="candidate-panel">
          <div className="candidate-panel-header">
            <div>
              <div className="card-kicker">
                CANDIDATE PIPELINE
              </div>

              <h2>Applicants</h2>
            </div>

            <button
              className="secondary-button"
              onClick={handleExport}
            >
              Download CSV
            </button>
          </div>

          {candidates.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">
                ◇
              </div>

              <div className="empty-title">
                No candidates yet
              </div>

              <div className="empty-copy">
                Share the application link above
                to start receiving resumes.
              </div>
            </div>
          ) : (
            <div className="candidate-table">
              <div className="candidate-table-head">
                <span>Candidate</span>
                <span>Email</span>
                <span>ATS</span>
                <span>Status</span>
                <span>Actions</span>
              </div>

              {candidates.map((candidate, index) => {
                const candidateKey =
                  candidate.id ||
                  `${candidate.email}-${index}`;

                return (
                  <div
                    className="candidate-row"
                    key={candidateKey}
                  >
                    <div className="candidate-name">
                      {candidate.name ||
                        "Unnamed candidate"}
                    </div>

                    <div className="candidate-email">
                      {candidate.email}
                    </div>

                    <div className="candidate-score">
                      {candidate.ats_score ?? "—"}
                    </div>

                    <div>
                      <span
                        className={`status-pill status-${(
                          candidate.application_status ||
                          "pending"
                        )
                          .toLowerCase()
                          .replace(/\s+/g, "-")}`}
                      >
                        {candidate.application_status ||
                          "Pending"}
                      </span>
                    </div>

                    <div className="candidate-actions">
                      {candidate.application_status !==
                        "Shortlisted" &&
                        candidate.application_status !==
                          "Rejected" && (
                          <>
                            <button
                              className="action-button shortlist-action"
                              disabled={
                                actionLoading ===
                                `shortlist-${candidate.id}`
                              }
                              onClick={() =>
                                handleCandidateAction(
                                  candidate.id,
                                  "shortlist"
                                )
                              }
                            >
                              {actionLoading ===
                              `shortlist-${candidate.id}`
                                ? "..."
                                : "Shortlist"}
                            </button>

                            <button
                              className="action-button reject-action"
                              disabled={
                                actionLoading ===
                                `reject-${candidate.id}`
                              }
                              onClick={() =>
                                handleCandidateAction(
                                  candidate.id,
                                  "reject"
                                )
                              }
                            >
                              {actionLoading ===
                              `reject-${candidate.id}`
                                ? "..."
                                : "Reject"}
                            </button>
                          </>
                        )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}


/* =========================================================
   ROUTER
========================================================= */

function App() {
  const [, forceRender] = useState(0);

  useEffect(() => {
    const handlePopState = () => {
      forceRender((value) => value + 1);
    };

    window.addEventListener(
      "popstate",
      handlePopState
    );

    return () => {
      window.removeEventListener(
        "popstate",
        handlePopState
      );
    };
  }, []);

  const path = window.location.pathname;

  if (path === "/") {
    return <RoleSelection />;
  }

  if (path === "/applicant") {
    return <ApplicantEntry />;
  }

  if (path.startsWith("/apply/")) {
    return <ApplicantDashboard />;
  }

  if (path === "/company") {
    return <RecruiterAccess />;
  }

  if (path.startsWith("/company/dashboard/")) {
    return <RecruiterDashboard />;
  }

  return <RoleSelection />;
}

export default App;