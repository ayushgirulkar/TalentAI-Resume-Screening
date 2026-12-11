
import { useState, useEffect, useCallback } from "react";
import "./App.css";

import ScreenResumes from "./pages/ScreenResumes";
import Login from "./pages/Login";
import Signup from "./pages/Signup";

import {
  getMyProfile,
  logoutHR,
  getCandidates
} from "./services/api";


// ==========================================
// MAIN APPLICATION
// ==========================================

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [screeningResult, setScreeningResult] = useState(null);

  // Authentication states
  const [hrUser, setHrUser] = useState(null);
  const [authPage, setAuthPage] = useState("Login");

  const [isCheckingAuth, setIsCheckingAuth] = useState(
    Boolean(localStorage.getItem("access_token"))
  );

  // Persistent candidate states
  const [candidates, setCandidates] = useState([]);
  const [isLoadingCandidates, setIsLoadingCandidates] = useState(false);
  const [candidatesError, setCandidatesError] = useState("");

  // ==========================================
  // RESTORE LOGIN SESSION AFTER REFRESH
  // ==========================================

  useEffect(() => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      setIsCheckingAuth(false);
      return;
    }

    getMyProfile()
      .then((user) => {
        setHrUser(user);
      })
      .catch((error) => {
        console.error("Session restoration failed:", error);

        logoutHR();
        setHrUser(null);
      })
      .finally(() => {
        setIsCheckingAuth(false);
      });

  }, []);

  // ==========================================
  // FETCH CANDIDATES FROM MYSQL
  // ==========================================

  const loadCandidates = useCallback(async () => {
    try {
      setIsLoadingCandidates(true);
      setCandidatesError("");

      const result = await getCandidates();

      setCandidates(result.candidates || []);

    } catch (error) {
      console.error("Failed to load candidates:", error);

      setCandidatesError(
        error.message || "Unable to load candidates. Please try again."
      );

    } finally {
      setIsLoadingCandidates(false);
    }
  }, []);

  // ==========================================
  // LOAD SAVED DATA AFTER LOGIN / REFRESH
  // ==========================================

  useEffect(() => {
    if (hrUser) {
      loadCandidates();
    } else {
      setCandidates([]);
    }
  }, [hrUser, loadCandidates]);

  // ==========================================
  // LOGIN / SIGNUP SUCCESS
  // ==========================================

  function handleAuthSuccess(user) {
    setHrUser(user);
    setActivePage("Dashboard");
    setScreeningResult(null);
  }

  // ==========================================
  // LOGOUT
  // ==========================================

  function handleLogout() {
    logoutHR();

    setHrUser(null);
    setScreeningResult(null);
    setCandidates([]);
    setCandidatesError("");

    setActivePage("Dashboard");
    setAuthPage("Login");
  }

  // ==========================================
  // AUTHENTICATION LOADING
  // ==========================================

  if (isCheckingAuth) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <h2>TalentAI</h2>
          <p>Checking your login session...</p>
        </div>
      </div>
    );
  }

  // ==========================================
  // SHOW LOGIN / SIGNUP
  // ==========================================

  if (!hrUser) {
    return authPage === "Login" ? (
      <Login
        onLoginSuccess={handleAuthSuccess}
        onSwitchToSignup={() => setAuthPage("Signup")}
      />
    ) : (
      <Signup
        onSignupSuccess={handleAuthSuccess}
        onSwitchToLogin={() => setAuthPage("Login")}
      />
    );
  }

  // ==========================================
  // SIDEBAR MENU
  // ==========================================

  const menuItems = [
    { name: "Dashboard", icon: "⌂" },
    { name: "Screen Resumes", icon: "▤" },
    { name: "Candidates", icon: "♙" }
  ];

  // ==========================================
  // MAIN AUTHENTICATED APPLICATION LAYOUT
  // ==========================================

  return (
    <div className="app-container">

      {/* SIDEBAR */}

      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">AI</div>
          <h2>TalentAI</h2>
        </div>

        <p className="menu-heading">WORKSPACE</p>

        <nav>
          {menuItems.map((item) => (
            <button
              key={item.name}
              className={`menu-item ${
                activePage === item.name ? "active" : ""
              }`}
              onClick={() => setActivePage(item.name)}
            >
              <span>{item.icon}</span>
              {item.name}
            </button>
          ))}
        </nav>

        {/* LOGGED-IN HR PROFILE */}

        <div className="sidebar-bottom">

          <div className="profile-avatar">
            {hrUser.full_name?.charAt(0).toUpperCase() || "H"}
          </div>

          <div className="sidebar-user-info">
            <h4>{hrUser.full_name}</h4>
            <p>{hrUser.email}</p>
          </div>

          <button
            className="logout-button"
            onClick={handleLogout}
            title="Logout"
          >
            ↪
          </button>

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="main-content">

        {/* TOPBAR */}

        <header className="topbar">

          <div>
            <p className="breadcrumb">
              Workspace / {activePage}
            </p>

            <h1>{activePage}</h1>
          </div>

          <div className="topbar-right">

            <span className="status-dot"></span>
            <span>System Online</span>

            <div className="top-avatar">
              {hrUser.full_name?.charAt(0).toUpperCase() || "H"}
            </div>

          </div>

        </header>


        {/* DASHBOARD PAGE */}

        {activePage === "Dashboard" && (
          <Dashboard
            hrUser={hrUser}
            onNewScreening={() => setActivePage("Screen Resumes")}
            screeningResult={screeningResult}
            candidates={candidates}
            isLoading={isLoadingCandidates}
            error={candidatesError}
          />
        )}


        {/* SCREEN RESUMES PAGE */}

        {activePage === "Screen Resumes" && (
          <ScreenResumes
            onScreeningComplete={async (result) => {
              setScreeningResult(result);

              // Fetch newly saved records from MySQL
              await loadCandidates();

              setActivePage("Candidates");
            }}
          />
        )}


        {/* CANDIDATES PAGE */}

        {activePage === "Candidates" && (
          <Candidates
            candidates={candidates}
            isLoading={isLoadingCandidates}
            error={candidatesError}
            onRefresh={loadCandidates}
          />
        )}

      </main>

    </div>
  );
}


// ==========================================
// DASHBOARD PAGE
// ==========================================

function Dashboard({
  hrUser,
  onNewScreening,
  screeningResult,
  candidates,
  isLoading,
  error
}) {

  // Calculate statistics using persistent database records

  const totalCandidates = candidates.length;

  const averageScore =
    totalCandidates > 0
      ? (
          candidates.reduce(
            (total, candidate) =>
              total + Number(candidate.score || 0),
            0
          ) / totalCandidates
        ).toFixed(1)
      : "0";

  const topCandidates = candidates.filter(
    (candidate) => Number(candidate.score) >= 70
  ).length;

  return (
    <section className="page-content">

      {/* WELCOME SECTION */}

      <div className="welcome-section">

        <div>
          <h2>
            Welcome to TalentAI, {hrUser?.full_name || "HR"} 👋
          </h2>

          <p>
            Manage recruitment and discover the best candidates.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={onNewScreening}
        >
          + New Screening
        </button>

      </div>


      {/* STATISTICS */}

      <div className="stats-grid">

        <StatCard
          title="Total Candidates"
          value={isLoading ? "..." : totalCandidates}
          subtitle="Resumes saved in your account"
          icon="♙"
        />

        <StatCard
          title="Average Match Score"
          value={isLoading ? "..." : `${averageScore}%`}
          subtitle="Across all saved candidates"
          icon="◎"
        />

        <StatCard
          title="Top Candidates"
          value={isLoading ? "..." : topCandidates}
          subtitle="Candidates scoring 70% or above"
          icon="✦"
        />

        <StatCard
          title="Jobs Analyzed"
          value={screeningResult ? "1" : "—"}
          subtitle="Current session only"
          icon="▤"
        />

      </div>


      {/* RECENT ACTIVITY */}

      <div className="content-card">

        <h3>Recent Activity</h3>

        {isLoading ? (

          <div className="empty-state">
            <h3>Loading dashboard data...</h3>
          </div>

        ) : error ? (

          <div className="empty-state">
            <h3>Unable to load dashboard data</h3>
            <p>{error}</p>
          </div>

        ) : candidates.length === 0 ? (

          <div className="empty-state">

            <div className="empty-icon">▤</div>

            <h3>No screening activity yet</h3>

            <p>
              Upload resumes and analyze candidates to get started.
            </p>

            <button
              className="primary-button"
              onClick={onNewScreening}
            >
              Start Screening
            </button>

          </div>

        ) : (

          <div className="recent-activity">

            <h3>Saved Candidate Records</h3>

            <p>
              Total candidates available: {totalCandidates}
            </p>

            <p>
              Average match score: {averageScore}%
            </p>

            <p>
              Strong candidates: {topCandidates}
            </p>

            <button
              className="view-button"
              onClick={() => {
                // Dashboard parent changes page through sidebar.
                // This button can be used to navigate via the sidebar.
                window.dispatchEvent(
                  new CustomEvent("open-candidates")
                );
              }}
            >
              View Candidates
            </button>

          </div>

        )}

      </div>

    </section>
  );
}


// ==========================================
// REUSABLE STATISTICS CARD
// ==========================================

function StatCard({
  title,
  value,
  subtitle,
  icon
}) {

  return (

    <div className="stat-card">

      <div className="stat-top">

        <span>{title}</span>

        <span className="stat-icon">
          {icon}
        </span>

      </div>

      <h2>{value}</h2>

      <p>{subtitle}</p>

    </div>

  );
}


// ==========================================
// CANDIDATES PAGE
// ==========================================

function Candidates({
  candidates,
  isLoading,
  error,
  onRefresh
}) {

  const [selectedCandidate, setSelectedCandidate] = useState(null);

  // ==========================================
  // OPEN CANDIDATE PROFILE
  // ==========================================

  if (selectedCandidate) {

    return (

      <CandidateProfile
        candidate={selectedCandidate}
        onBack={() => setSelectedCandidate(null)}
      />

    );

  }


  return (

    <section className="page-content">

      <div className="content-card">

        <div className="welcome-section">

          <div>
            <h2>Candidate Management</h2>

            <p>
              View and compare screened candidates.
            </p>
          </div>

          <button
            className="view-button"
            onClick={onRefresh}
            disabled={isLoading}
          >
            {isLoading ? "Refreshing..." : "↻ Refresh"}
          </button>

        </div>


        {/* LOADING STATE */}

        {isLoading ? (

          <div className="placeholder">
            Loading candidates from database...
          </div>

        ) : error ? (

          <div className="placeholder">

            <p>{error}</p>

            <button
              className="view-button"
              onClick={onRefresh}
            >
              Try Again
            </button>

          </div>

        ) : candidates.length === 0 ? (

          <div className="placeholder">

            No candidates available. Start a new screening first.

          </div>

        ) : (

          <>

            <h3>
              Total Candidates: {candidates.length}
            </h3>


            <div style={{ overflowX: "auto" }}>

              <table className="candidate-table">

                <thead>

                  <tr>
                    <th>Rank</th>
                    <th>Candidate</th>
                    <th>Resume</th>
                    <th>Match Score</th>
                    <th>Verdict</th>
                    <th>Action</th>
                  </tr>

                </thead>


                <tbody>

                  {candidates.map((candidate, index) => (

                    <tr key={candidate.id || `${candidate.filename}-${index}`}>

                      <td>
                        #{index + 1}
                      </td>


                      <td>
                        {candidate.resume?.name || "Unknown"}
                      </td>


                      <td>
                        {candidate.filename || "N/A"}
                      </td>


                      <td>
                        <strong>
                          {candidate.score}%
                        </strong>
                      </td>


                      <td>
                        {candidate.details?.final_verdict ||
                          "Evaluation completed"}
                      </td>


                      <td>

                        <button
                          className="view-button"
                          onClick={() => setSelectedCandidate(candidate)}
                        >
                          View Profile
                        </button>

                      </td>

                    </tr>

                  ))}

                </tbody>

              </table>

            </div>

          </>

        )}

      </div>

    </section>

  );

}


// ==========================================
// CANDIDATE PROFILE DETAILS PAGE
// ==========================================

function CandidateProfile({
  candidate,
  onBack
}) {

  const resume = candidate.resume || {};
  const details = candidate.details || {};

  const matchingSkills = details.matching_skills || [];
  const missingSkills = details.missing_important_skills || [];


  return (

    <section className="page-content">


      {/* BACK BUTTON */}

      <button
        className="back-button"
        onClick={onBack}
      >
        ← Back to Candidates
      </button>


      <div className="content-card profile-card">


        {/* PROFILE HEADER */}

        <div className="profile-header">

          <div className="large-avatar">

            {(resume.name || "U").charAt(0).toUpperCase()}

          </div>


          <div>

            <h2>
              {resume.name || "Unknown Candidate"}
            </h2>

            <p>
              {resume.email || "Email not available"}
            </p>

            <p>
              {resume.phone || "Phone not available"}
            </p>

          </div>


          <div className="profile-score">

            <span>AI Match Score</span>

            <h1>
              {candidate.score}%
            </h1>

          </div>

        </div>


        {/* AI EVALUATION */}

        <div className="profile-section">

          <h3>AI Evaluation</h3>

          <p>
            {details.final_verdict || "No verdict available."}
          </p>

        </div>


        {/* PERSONAL INFORMATION */}

        <div className="profile-grid">

          <div className="profile-section">

            <h3>Personal Information</h3>

            <p>
              <strong>Name:</strong>{" "}
              {resume.name || "N/A"}
            </p>

            <p>
              <strong>Email:</strong>{" "}
              {resume.email || "N/A"}
            </p>

            <p>
              <strong>Phone:</strong>{" "}
              {resume.phone || "N/A"}
            </p>

            <p>
              <strong>Experience:</strong>{" "}
              {resume.total_experience_years ?? "N/A"} years
            </p>

          </div>


          <div className="profile-section">

            <h3>Experience Requirement</h3>

            <span
              className={
                details.experience_requirement_met
                  ? "skill-match"
                  : details.experience_requirement_met === false
                  ? "skill-missing"
                  : ""
              }
            >

              {details.experience_requirement_met === true
                ? "Requirement Met"
                : details.experience_requirement_met === false
                ? "Requirement Not Met"
                : "Not Specified"}

            </span>

          </div>

        </div>


        {/* TECHNICAL SKILLS */}

        <div className="profile-section">

          <h3>Technical Skills</h3>

          <div className="skill-list">

            {resume.skills?.length > 0 ? (

              resume.skills.map((skill, index) => (

                <span
                  className="skill-tag"
                  key={index}
                >
                  {skill}
                </span>

              ))

            ) : (

              <p>No skills found.</p>

            )}

          </div>

        </div>


        {/* MATCHING AND MISSING SKILLS */}

        <div className="profile-grid">


          <div className="profile-section">

            <h3>Matching Skills</h3>

            <div className="skill-list">

              {matchingSkills.length > 0 ? (

                matchingSkills.map((skill, index) => (

                  <span
                    className="skill-match"
                    key={index}
                  >
                    ✓ {skill}
                  </span>

                ))

              ) : (

                <p>No matching skills listed.</p>

              )}

            </div>

          </div>


          <div className="profile-section">

            <h3>Missing Important Skills</h3>

            <div className="skill-list">

              {missingSkills.length > 0 ? (

                missingSkills.map((skill, index) => (

                  <span
                    className="skill-missing"
                    key={index}
                  >
                    ✕ {skill}
                  </span>

                ))

              ) : (

                <p>No missing skills listed.</p>

              )}

            </div>

          </div>

        </div>


        {/* WORK EXPERIENCE */}

        <div className="profile-section">

          <h3>Work Experience</h3>

          {(resume.experiences || []).length > 0 ? (

            resume.experiences.map((experience, index) => (

              <div
                className="experience-item"
                key={index}
              >

                <h4>
                  {experience.role || "Role not specified"}
                </h4>

                <p>
                  {experience.company_name || "Company not specified"}
                </p>

                <p>
                  {experience.duration || "Duration not specified"}
                </p>

                <p>
                  {experience.description || ""}
                </p>

              </div>

            ))

          ) : (

            <p>No work experience found.</p>

          )}

        </div>


        {/* EDUCATION */}

        <div className="profile-section">

          <h3>Education</h3>

          {(resume.education || []).length > 0 ? (

            resume.education.map((education, index) => (

              <p key={index}>
                🎓 {education}
              </p>

            ))

          ) : (

            <p>No education details found.</p>

          )}

        </div>


        {/* PROJECTS */}

        <div className="profile-section">

          <h3>Projects</h3>

          {(resume.projects || []).length > 0 ? (

            resume.projects.map((project, index) => (

              <p key={index}>
                ▤ {project}
              </p>

            ))

          ) : (

            <p>No projects found.</p>

          )}

        </div>


        {/* CERTIFICATIONS */}

        <div className="profile-section">

          <h3>Certifications</h3>

          {(resume.certifications || []).length > 0 ? (

            resume.certifications.map((certification, index) => (

              <p key={index}>
                🏅 {certification}
              </p>

            ))

          ) : (

            <p>No certifications found.</p>

          )}

        </div>


      </div>

    </section>

  );

}


// ==========================================
// EXPORT APP
// ==========================================

export default App;
