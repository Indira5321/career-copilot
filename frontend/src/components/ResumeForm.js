import React, { useState } from 'react';
import './ResumeForm.css';

function ResumeForm({ onSubmit }) {
  const [resume, setResume] = useState('');
  const [targetRole, setTargetRole] = useState('');
  const [file, setFile] = useState(null);
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    setError('');

    if ((!resume || !resume.trim()) && !file) {
      setError('Please provide resume text or upload a file');
      return;
    }
    if (!targetRole.trim()) {
      setError('Please provide a target role');
      return;
    }

    onSubmit({ resume, targetRole, file });
  };

  const suggestedRoles = [
    'Data Analyst',
    'Frontend Developer',
    'Data Scientist',
    'Backend Developer',
    'DevOps Engineer',
    'Product Manager'
  ];

  return (
    <div className="form-container">
      <div className="form-card">
        <h2>📝 Let's Get Started!</h2>
        <p className="subtitle">Paste your resume and tell us your dream role</p>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="resume">Your Resume</label>
            <textarea
              id="resume"
              value={resume}
              onChange={(e) => setResume(e.target.value)}
              placeholder="Paste your resume here... (skills, experience, education)"
              rows="8"
              className="resume-input"
            />
            <div className="file-upload">
              <label className="file-label">Or upload a resume file (PDF or TXT)</label>
              <input
                type="file"
                accept=".pdf,text/plain"
                onChange={(e) => setFile(e.target.files[0] || null)}
              />
              {file && <div className="file-info">Selected file: {file.name}</div>}
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="targetRole">Target Job Role</label>
            <input
              id="targetRole"
              type="text"
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              placeholder="e.g., Data Analyst, Frontend Developer"
              className="role-input"
            />
            <div className="suggested-roles">
              <span className="label">Suggested:</span>
              {suggestedRoles.map((role) => (
                <button
                  key={role}
                  type="button"
                  className="role-tag"
                  onClick={() => setTargetRole(role)}
                >
                  {role}
                </button>
              ))}
            </div>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" className="submit-btn">
            🚀 Run Career Co-Pilot
          </button>
        </form>

        <div className="info-box">
          <h4>⚠️ Important Note</h4>
          <p>
            This app uses Google Gemini API free tier (5 requests/minute limit).
            If you hit the limit, wait 60 seconds and try again.
          </p>
          <p>
            <strong>Upgrade to paid plan</strong> for unlimited usage:
            <a href="https://ai.google.dev/pricing" target="_blank" rel="noreferrer">
              {' '}ai.google.dev/pricing
            </a>
          </p>
          <div className="quota-error">
            <h5>⚠️ API Quota Errors</h5>
            <p className="muted">
              If you see a 429 quota error, the Gemini free tier limit was reached. Wait 60 seconds or upgrade your plan.
            </p>
              <details>
                <summary>Example quota error (click to expand)</summary>
                <pre className="quota-sample">#### ⚠️ Important Note
This app uses Google Gemini API free tier (5 requests/minute limit). If you hit the limit, wait 60 seconds and try again.

**Upgrade to paid plan** for unlimited usage:https://ai.google.dev/pricing

### ❌ Error
Pipeline execution failed: 429 You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit.
* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash
Please retry in 55.017643659s.
</pre>
              </details>
            </div>
        </div>
      </div>
    </div>
  );
}

export default ResumeForm;
