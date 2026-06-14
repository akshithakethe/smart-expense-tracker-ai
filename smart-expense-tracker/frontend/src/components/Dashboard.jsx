import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts';

function Dashboard({ userId }) {
  const [dashboardData, setDashboardData] = useState(null);
  const [healthScore, setHealthScore] = useState(null);
  const [monthlyData, setMonthlyData] = useState(null);
  const [habits, setHabits] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAll();
  }, [userId]);

  const fetchAll = async () => {
    await Promise.all([
      fetchDashboard(),
      fetchHealthScore(),
      fetchMonthlyAnalytics(),
      fetchHabits()
    ]);
    setLoading(false);
  };

  const fetchDashboard = async () => {
    const res = await fetch(`http://localhost:8000/api/dashboard/${userId}`);
    const data = await res.json();
    setDashboardData(data);
  };

  const fetchHealthScore = async () => {
    const res = await fetch(`http://localhost:8000/api/ai/financial-health/${userId}`);
    const data = await res.json();
    setHealthScore(data);
  };

  const fetchMonthlyAnalytics = async () => {
    const res = await fetch(`http://localhost:8000/api/analytics/monthly/${userId}`);
    const data = await res.json();
    setMonthlyData(data);
  };

  const fetchHabits = async () => {
    const res = await fetch(`http://localhost:8000/api/analytics/habits/${userId}`);
    const data = await res.json();
    setHabits(data);
  };

  const updateIncome = async () => {
    const income = prompt('Enter monthly income (₹):');
    if (income) {
      await fetch(`http://localhost:8000/api/user/income/${userId}?monthly_income=${income}`, { method: 'PUT' });
      fetchDashboard();
    }
  };

  if (loading) return <div className="dashboard" style={{textAlign: 'center', padding: '50px'}}>📊 Loading your financial dashboard...</div>;
  if (!dashboardData) return <div>No data</div>;

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];
  const pieData = dashboardData.categories ? Object.entries(dashboardData.categories).map(([name, value]) => ({ name, value })) : [];

  return (
    <div className="dashboard">
      <h2>📊 Financial Dashboard</h2>
      
      {/* Income Card */}
      <div style={{background: 'linear-gradient(135deg, #667eea, #764ba2)', color: 'white', padding: 25, borderRadius: 20, marginBottom: 25, display: 'flex', justifyContent: 'space-between', alignItems: 'center', boxShadow: '0 10px 30px rgba(0,0,0,0.1)'}}>
        <div>
          <h3 style={{margin: 0, opacity: 0.9}}>Monthly Income</h3>
          <div style={{fontSize: 32, fontWeight: 'bold', marginTop: 5}}>₹{dashboardData.monthly_income}</div>
        </div>
        <button onClick={updateIncome} style={{padding: '12px 24px', borderRadius: 10, border: 'none', cursor: 'pointer', fontWeight: 'bold', fontSize: 14}}>Update Income</button>
      </div>
      
      {/* Health Score Card */}
      {healthScore && (
        <div style={{background: 'linear-gradient(135deg, #28a745, #20c997)', color: 'white', padding: 25, borderRadius: 20, marginBottom: 25, textAlign: 'center', boxShadow: '0 10px 30px rgba(0,0,0,0.1)'}}>
          <h3 style={{margin: 0}}>🏥 Financial Health Score</h3>
          <div style={{fontSize: 56, fontWeight: 'bold', margin: '10px 0'}}>{healthScore.score}/100</div>
          <div style={{fontSize: 20}}>{healthScore.status}</div>
          <div>Savings Rate: {healthScore.savings_rate}%</div>
        </div>
      )}
      
      {/* Stats Cards */}
      <div className="stats-grid" style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 20, marginBottom: 30}}>
        <div className="stat-card" style={{background: 'white', padding: 20, borderRadius: 15, boxShadow: '0 5px 15px rgba(0,0,0,0.08)', textAlign: 'center'}}>
          <h3>Total Expenses</h3>
          <div className="amount" style={{fontSize: 28, fontWeight: 'bold', color: '#667eea'}}>₹{dashboardData.total_expenses}</div>
        </div>
        <div className="stat-card" style={{background: 'white', padding: 20, borderRadius: 15, boxShadow: '0 5px 15px rgba(0,0,0,0.08)', textAlign: 'center'}}>
          <h3>Savings</h3>
          <div className="amount" style={{fontSize: 28, fontWeight: 'bold', color: '#28a745'}}>₹{dashboardData.savings}</div>
        </div>
        <div className="stat-card" style={{background: 'white', padding: 20, borderRadius: 15, boxShadow: '0 5px 15px rgba(0,0,0,0.08)', textAlign: 'center'}}>
          <h3>Savings Rate</h3>
          <div className="amount" style={{fontSize: 28, fontWeight: 'bold', color: '#ffc107'}}>
            {dashboardData.monthly_income > 0 ? ((dashboardData.savings / dashboardData.monthly_income) * 100).toFixed(1) : 0}%
          </div>
        </div>
      </div>
      
      {/* Pie Chart - Category Breakdown */}
      {pieData.length > 0 && (
        <div style={{background: 'white', padding: 20, borderRadius: 20, marginBottom: 25, boxShadow: '0 5px 15px rgba(0,0,0,0.08)'}}>
          <h3>📊 Expense Breakdown by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={pieData} cx="50%" cy="50%" labelLine={true} label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`} outerRadius={100} dataKey="value">
                {pieData.map((entry, index) => (<Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}
      
      {/* Monthly Spending Line Chart */}
      {monthlyData && monthlyData.monthly_spending && monthlyData.monthly_spending.length > 0 && (
        <div style={{background: 'white', padding: 20, borderRadius: 20, marginBottom: 25, boxShadow: '0 5px 15px rgba(0,0,0,0.08)'}}>
          <h3>📈 Monthly Spending Trend</h3>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={monthlyData.monthly_spending}>
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <CartesianGrid stroke="#ccc" />
              <Line type="monotone" dataKey="amount" stroke="#667eea" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
      
      {/* Spending Habits Insights */}
      {habits && !habits.error && (
        <div style={{background: 'linear-gradient(135deg, #f8f9fa, #e9ecef)', padding: 20, borderRadius: 20, marginBottom: 25}}>
          <h3>💡 Spending Insights</h3>
          <div style={{display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 15}}>
            <div><strong>Weekend Spending:</strong> ₹{habits.weekend_spending}</div>
            <div><strong>Weekday Spending:</strong> ₹{habits.weekday_spending}</div>
            <div><strong>Peak Month:</strong> Month {habits.peak_spending_month}</div>
            <div><strong>Avg Transaction:</strong> ₹{habits.avg_transaction}</div>
          </div>
          <p style={{marginTop: 15, padding: 10, background: '#fff', borderRadius: 10}}>🔍 {habits.insight}</p>
        </div>
      )}
      
      {/* Budget Progress Bars */}
      {dashboardData.categories && (
        <div style={{background: 'white', padding: 20, borderRadius: 20, marginBottom: 25, boxShadow: '0 5px 15px rgba(0,0,0,0.08)'}}>
          <h3>💰 Budget Progress</h3>
          {Object.entries(dashboardData.categories).map(([cat, amt]) => {
            const budgetLimit = dashboardData.monthly_income * 0.2;
            const percent = Math.min(100, (amt / budgetLimit) * 100);
            const color = percent > 90 ? '#dc3545' : percent > 70 ? '#ffc107' : '#28a745';
            return (
              <div key={cat} style={{marginBottom: 15}}>
                <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: 5}}>
                  <span>{cat}</span>
                  <span>₹{amt} / ₹{Math.round(budgetLimit)}</span>
                </div>
                <div style={{backgroundColor: '#e0e0e0', borderRadius: 10, overflow: 'hidden'}}>
                  <div style={{width: `${percent}%`, backgroundColor: color, height: 30, transition: 'width 0.5s', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white'}}>
                    {percent > 30 && `${Math.round(percent)}%`}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
      
      {/* Recent Expenses */}
      <div style={{background: 'white', padding: 20, borderRadius: 20, boxShadow: '0 5px 15px rgba(0,0,0,0.08)'}}>
        <h3>📋 Recent Expenses</h3>
        {dashboardData.recent_expenses?.length > 0 ? (
          <table style={{width: '100%', borderCollapse: 'collapse'}}>
            <thead>
              <tr style={{background: '#f8f9fa'}}>
                <th style={{padding: 12, textAlign: 'left'}}>Date</th>
                <th style={{padding: 12, textAlign: 'left'}}>Description</th>
                <th style={{padding: 12, textAlign: 'left'}}>Category</th>
                <th style={{padding: 12, textAlign: 'left'}}>Amount</th>
              </tr>
            </thead>
            <tbody>
              {dashboardData.recent_expenses.map((e, i) => (
                <tr key={i} style={{borderBottom: '1px solid #ddd'}}>
                  <td style={{padding: 12}}>{e.date}</td>
                  <td style={{padding: 12}}>{e.description}</td>
                  <td style={{padding: 12}}><span style={{background: '#e8f4f8', padding: '4px 8px', borderRadius: 12}}>{e.category}</span></td>
                  <td style={{padding: 12, color: '#28a745', fontWeight: 'bold'}}>₹{e.amount}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : <p>No expenses yet. Add your first expense!</p>}
      </div>
    </div>
  );
}

export default Dashboard;
