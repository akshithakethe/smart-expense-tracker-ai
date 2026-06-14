import React, { useState, useEffect } from 'react';
import Dashboard from './components/Dashboard';
import ExpenseForm from './components/ExpenseForm';
import ExpenseList from './components/ExpenseList';
import AdvancedFeatures from './components/AdvancedFeatures';
import { Toaster, toast } from 'react-hot-toast';
import './index.css';

function App() {
  const [userId, setUserId] = useState(null);
  const [username, setUsername] = useState('');
  const [isLogin, setIsLogin] = useState(true);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    const savedUserId = localStorage.getItem('userId');
    if (savedUserId) {
      setUserId(parseInt(savedUserId));
      setUsername(localStorage.getItem('username') || '');
    }
  }, []);

  const toggleDarkMode = () => {
    setDarkMode(!darkMode);
    document.body.classList.toggle('dark-mode');
  };

  const handleLogin = async (username, password) => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/auth/login?username=${username}&password=${password}`, { method: 'POST' });
      const data = await res.json();
      if (res.ok) {
        localStorage.setItem('userId', data.user_id);
        localStorage.setItem('username', data.username);
        setUserId(data.user_id);
        setUsername(data.username);
        toast.success('Login successful!');
      } else {
        toast.error('Login failed');
      }
    } catch {
      toast.error('Connection error');
    }
  };

  const handleRegister = async (username, email, password) => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/auth/register?username=${username}&email=${email}&password=${password}`, { method: 'POST' });
      const data = await res.json();
      if (res.ok) {
        toast.success('Registration successful! Please login.');
        setIsLogin(true);
      } else {
        toast.error('Registration failed');
      }
    } catch {
      toast.error('Connection error');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('userId');
    localStorage.removeItem('username');
    setUserId(null);
    setUsername('');
    toast.success('Logged out');
  };

  if (!userId) {
    return (
      <>
        <Toaster position="top-right" />
        <div className="auth-container">
          <div className="auth-box">
            <h1>💰 Smart Expense Tracker</h1>
            <h2>with AI Features</h2>
            {isLogin ? (
              <>
                <h3>Login</h3>
                <form onSubmit={(e) => { e.preventDefault(); handleLogin(e.target.username.value, e.target.password.value); }}>
                  <input type="text" name="username" placeholder="Username" required />
                  <input type="password" name="password" placeholder="Password" required />
                  <button type="submit">Login</button>
                </form>
                <p>Don't have an account? <button onClick={() => setIsLogin(false)}>Register</button></p>
              </>
            ) : (
              <>
                <h3>Register</h3>
                <form onSubmit={(e) => { e.preventDefault(); handleRegister(e.target.username.value, e.target.email.value, e.target.password.value); }}>
                  <input type="text" name="username" placeholder="Username" required />
                  <input type="email" name="email" placeholder="Email" required />
                  <input type="password" name="password" placeholder="Password" required />
                  <button type="submit">Register</button>
                </form>
                <p>Have an account? <button onClick={() => setIsLogin(true)}>Login</button></p>
              </>
            )}
          </div>
        </div>
      </>
    );
  }

  return (
    <>
      <Toaster position="top-right" />
      <div className="app">
        <nav className="navbar">
          <div className="nav-brand">💰 Smart Expense Tracker <span className="ai-badge">AI Powered</span></div>
          <div className="nav-user">
            <button onClick={toggleDarkMode} className="dark-mode-btn">{darkMode ? '☀️' : '🌙'}</button>
            <span>⌨️ Ctrl+A (Add) | Ctrl+D (Dash) | Ctrl+L (List)</span>
            Welcome, {username}!
            <button onClick={handleLogout} className="logout-btn">Logout</button>
          </div>
        </nav>
        <div className="main-container">
          <div className="sidebar">
            <button className={activeTab === 'dashboard' ? 'active' : ''} onClick={() => setActiveTab('dashboard')}>
              📊 Dashboard
            </button>
            <button className={activeTab === 'add' ? 'active' : ''} onClick={() => setActiveTab('add')}>
              ➕ Add Expense
            </button>
            <button className={activeTab === 'list' ? 'active' : ''} onClick={() => setActiveTab('list')}>
              📋 Expense List
            </button>
            <button className={activeTab === 'advanced' ? 'active' : ''} onClick={() => setActiveTab('advanced')}>
              🚀 AI Advanced
            </button>
          </div>
          <div className="content">
            {activeTab === 'dashboard' && <Dashboard userId={userId} />}
            {activeTab === 'add' && <ExpenseForm userId={userId} />}
            {activeTab === 'list' && <ExpenseList userId={userId} />}
            {activeTab === 'advanced' && <AdvancedFeatures userId={userId} />}
          </div>
        </div>
      </div>
    </>
  );
}

export default App;
