import React from 'react';
import './LoadingSpinner.css';

function LoadingSpinner() {
  return (
    <div className="loading-container">
      <div className="spinner-wrapper">
        <div className="spinner"></div>
        <h2>6 Agents Working...</h2>
        <div className="agent-steps">
          <div className="step">
            <div className="step-icon">1️⃣</div>
            <p>Resume Analyzer</p>
          </div>
          <div className="step">
            <div className="step-icon">2️⃣</div>
            <p>Job Matcher</p>
          </div>
          <div className="step">
            <div className="step-icon">3️⃣</div>
            <p>Skill Gap (RAG)</p>
          </div>
          <div className="step">
            <div className="step-icon">4️⃣</div>
            <p>Resume Rewriter</p>
          </div>
          <div className="step">
            <div className="step-icon">5️⃣</div>
            <p>Interview Prep (RAG)</p>
          </div>
        </div>
        <p className="loading-tip">
          ⏱️ This may take 30-60 seconds depending on API rate limits...
        </p>
      </div>
    </div>
  );
}

export default LoadingSpinner;
