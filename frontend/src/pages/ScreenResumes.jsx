
import { useState } from "react";
import { screenResumes } from "../services/api";

function ScreenResumes({ onScreeningComplete }) {
  const [jobDescription, setJobDescription] = useState("");
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  
const handleFileChange = (event) => {
  const selectedFiles = Array.from(event.target.files || []);

  const validFiles = selectedFiles.filter((file) =>
    /\.(pdf|docx)$/i.test(file.name)
  );

  setFiles((previousFiles) => {
    const combinedFiles = [...previousFiles, ...validFiles];

    // Prevent duplicate files with the same name and size
    return combinedFiles.filter(
      (file, index, self) =>
        index === self.findIndex(
          (item) =>
            item.name === file.name &&
            item.size === file.size
        )
    );
  });

  if (validFiles.length !== selectedFiles.length) {
    setError("Only PDF and DOCX files are supported.");
  } else {
    setError("");
  }

  // Allow selecting the same file again if needed
  event.target.value = "";
};


  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");

    if (!jobDescription.trim()) {
      setError("Please enter a job description.");
      return;
    }

    if (files.length === 0) {
      setError("Please upload at least one resume.");
      return;
    }

    try {
      setLoading(true);

      const result = await screenResumes(jobDescription, files);

      onScreeningComplete(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="page-content">
      <div className="content-card">
        <h2>AI Resume Screening</h2>
        <p>Enter job requirements and upload candidate resumes.</p>

        <form onSubmit={handleSubmit}>
          <label className="field-label">Job Description</label>

          <textarea
            className="job-textarea"
            rows="9"
            placeholder="Enter job title, skills, experience, education and responsibilities..."
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
          />

          <label className="field-label">Upload Resumes</label>

          <div className="upload-box">
            <input
              type="file"
              accept=".pdf,.docx"
              multiple
              onChange={handleFileChange}
            />
            <p>Choose PDF or DOCX files</p>
            <small>You can select multiple resumes.</small>
          </div>

          {files.length > 0 && (
            <div className="selected-files">
              <strong>{files.length} files selected</strong>
              {files.map((file, index) => (
                <p key={`${file.name}-${index}`}>📄 {file.name}</p>
              ))}
            </div>
          )}

          {error && <p className="error-message">{error}</p>}

          <button
            type="submit"
            className="primary-button"
            disabled={loading}
          >
            {loading ? "AI is screening resumes..." : "Start AI Screening"}
          </button>
        </form>
      </div>
    </section>
  );
}

export default ScreenResumes;
