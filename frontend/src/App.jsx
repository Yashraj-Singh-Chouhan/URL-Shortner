import { useState } from 'react';
import { shortenUrl } from './api';
import './App.css';

function App() {
  const [targetUrl, setTargetUrl] = useState('');
  const [shortUrl, setShortUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [copied, setCopied] = useState(false);

  const handleShorten = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setCopied(false);
    
    try {
      const result = await shortenUrl(targetUrl);
      setShortUrl(result.short_url);
    } catch (err) {
      setError('Failed to shorten URL. Please check the URL and try again.');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(shortUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const createNew = () => {
    setShortUrl('');
    setTargetUrl('');
  };

  return (
    <div className="page-container">
      <div className="container">
        <div className="header">
          <h1>URL Shortener</h1>
          <p>Make your links shorter and shareable</p>
        </div>

        <div className={`card ${shortUrl ? 'expanded' : ''}`}>
          {!shortUrl ? (
            <>
              <h2>Shorten Your URL</h2>
              <form onSubmit={handleShorten}>
                <div className="input-group">
                  <input
                    type="url"
                    placeholder="Enter your long URL here"
                    value={targetUrl}
                    onChange={(e) => setTargetUrl(e.target.value)}
                    required
                  />
                  <button type="submit" disabled={loading} className="btn-primary">
                    {loading ? 'Shortening...' : 'Shorten'}
                  </button>
                </div>
              </form>
            </>
          ) : (
            <div className="result-section">
              <div className="success-icon">✓</div>
              <h2>Your Short URL is Ready!</h2>
              
              <div className="result-display">
                <input 
                  type="text" 
                  value={shortUrl} 
                  readOnly 
                  className="result-input"
                />
                <button 
                  type="button" 
                  onClick={copyToClipboard}
                  className={`btn-copy ${copied ? 'copied' : ''}`}
                >
                  {copied ? 'Copied!' : 'Copy'}
                </button>
              </div>

              <p className="result-info">Click the link to visit your destination</p>

              <button 
                type="button" 
                onClick={createNew}
                className="btn-secondary"
              >
                Shorten Another URL
              </button>
            </div>
          )}

          {error && <p className="error">{error}</p>}
        </div>

        <div className="footer">
          <p>Privacy focused • No tracking • Fast & Simple</p>
        </div>
      </div>
    </div>
  );
}

export default App;
