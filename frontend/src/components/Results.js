import React, { useState } from 'react';
import './Results.css';

function Results({ results, onReset }) {
  const [activeTab, setActiveTab] = useState('overview');

  const sections = [
    {
      id: 'resume_analysis',
      title: '📄 Resume Analysis',
      description: 'Extracted skills and experience'
    },
    {
      id: 'job_match',
      title: '🎯 Job Match Score',
      description: 'How well you fit the target role'
    },
    {
      id: 'skill_gaps',
      title: '🔍 Skill Gaps',
      description: 'Missing skills for the role (RAG)'
    },
    {
      id: 'rewritten_resume',
      title: '✏️ Rewritten Resume',
      description: 'Optimized for your target role'
    },
    {
      id: 'interview_questions',
      title: '🎤 Interview Prep',
      description: 'Mock interview questions (RAG)'
    }
  ];

  const getContentPreview = (text) => {
    if (text === undefined || text === null) return 'No data available';
    const content = typeof text === 'string' ? text : JSON.stringify(text, null, 2);
    const preview = content.substring(0, 200);
    return preview.length < content.length ? preview + '...' : preview;
  };

  return (
    <div className="results-container">
      <div className="results-header">
        <h2>✅ Analysis Complete!</h2>
        <p>Processing time: {results.processing_time?.toFixed(2)}s</p>
      </div>

      <div className="tabs">
        <button
          className={`tab-btn ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          📋 Overview
        </button>
        {sections.map((section) => (
          <button
            key={section.id}
            className={`tab-btn ${activeTab === section.id ? 'active' : ''}`}
            onClick={() => setActiveTab(section.id)}
          >
            {section.title.split(' ')[0]}
          </button>
        ))}
      </div>

      <div className="results-content">
        {activeTab === 'overview' && (
          <div className="overview">
            <div className="overview-grid">
              {sections.map((section) => (
                <div
                  key={section.id}
                  className="overview-card"
                  onClick={() => setActiveTab(section.id)}
                >
                  <h3>{section.title}</h3>
                  <p className="description">{section.description}</p>
                  <div className="preview">
                    {getContentPreview(results[section.id])}
                  </div>
                  <button className="view-btn">View Full →</button>
                </div>
              ))}
            </div>
          </div>
        )}

        {sections.map((section) => (
          activeTab === section.id && (
            <div key={section.id} className="section-detail">
              <div className="detail-header">
                <h3>{section.title}</h3>
                <p>{section.description}</p>
              </div>
              <div className="detail-content">
                <div className="json-viewer">
                  <pre>{results[section.id]}</pre>
                </div>
                <button
                  className="copy-btn"
                  onClick={() => {
                    navigator.clipboard.writeText(results[section.id]);
                    alert('Copied to clipboard!');
                  }}
                >
                  📋 Copy to Clipboard
                </button>
              </div>
            </div>
          )
        ))}
      </div>

      <div className="actions">
        <button className="btn-primary" onClick={onReset}>
          ← Start Over
        </button>
      </div>
    </div>
  );
}

export default Results;
