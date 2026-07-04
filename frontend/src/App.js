import React, { useState } from 'react';
import axios from 'axios';
import ResumeForm from './components/ResumeForm';
import Results from './components/Results';
import LoadingSpinner from './components/LoadingSpinner';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [useMock, setUseMock] = useState(false);

  // load mock mode status
  React.useEffect(() => {
    axios.get(`${API_URL}/api/admin/mock`).then(res => {
      setUseMock(res.data?.use_mock || false);
    }).catch(() => {});
  }, []);

  const handleSubmit = async (formData) => {
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      let response;
      if (formData.file) {
        const fd = new FormData();
        fd.append('resume_file', formData.file);
        fd.append('target_role', formData.targetRole);

        response = await axios.post(`${API_URL}/api/pipeline`, fd, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
      } else {
        response = await axios.post(`${API_URL}/api/pipeline`, {
          resume_text: formData.resume,
          target_role: formData.targetRole
        });
      }

      setResults(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        'An error occurred. Check if API server is running.'
      );
      console.error('API Error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="container">
          <h1>🚀 AI Career Co-Pilot</h1>
          <p>6 AI Agents Working Together for Your Dream Job</p>
        </div>
      </header>

      <main className="main">
        <div className="container">
          <div style={{display: 'flex', justifyContent: 'flex-end', marginBottom: 12}}>
            <label style={{marginRight:8}}>Mock Mode</label>
            <input type="checkbox" checked={useMock} onChange={async (e)=>{
              const v = e.target.checked;
              setUseMock(v);
              try{ await axios.post(`${API_URL}/api/admin/mock`, {use_mock: v}); }catch(e){}
            }} />
          </div>

          {!results && !loading ? (
            <ResumeForm onSubmit={handleSubmit} />
          ) : null}

          {loading && <LoadingSpinner />}

          {error && (
            <div className="error-box">
              <h3>❌ Error</h3>
              <pre className="error-pre">{error}</pre>
              <button className="btn-primary" onClick={() => setError(null)}>
                Try Again
              </button>
            </div>
          )}

          {results && !loading && (
            <Results
              results={results}
              onReset={() => {
                setResults(null);
                setError(null);
              }}
            />
          )}
        </div>
      </main>

      <footer className="footer">
        <p>Powered by Google Gemini API • Streamlined with FastAPI & React</p>
      </footer>
    </div>
  );
}

export default App;
