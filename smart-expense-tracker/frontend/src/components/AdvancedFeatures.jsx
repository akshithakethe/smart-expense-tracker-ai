import React, { useState, useEffect } from 'react';

function AdvancedFeatures({ userId }) {
  const [forecast, setForecast] = useState(null);
  const [splitResult, setSplitResult] = useState(null);
  const [splitAmount, setSplitAmount] = useState('');
  const [splitMembers, setSplitMembers] = useState('');
  const [priceResult, setPriceResult] = useState(null);
  const [priceProduct, setPriceProduct] = useState('');
  const [priceCurrent, setPriceCurrent] = useState('');
  const [priceDesired, setPriceDesired] = useState('');
  const [subscriptions, setSubscriptions] = useState(null);
  const [sentiment, setSentiment] = useState(null);
  const [goalResult, setGoalResult] = useState(null);
  const [goalTarget, setGoalTarget] = useState('');
  const [goalCurrent, setGoalCurrent] = useState('');
  const [goalMonthly, setGoalMonthly] = useState('');
  const [peerData, setPeerData] = useState(null);
  const [seasonal, setSeasonal] = useState(null);
  const [emergency, setEmergency] = useState(null);

  useEffect(() => {
    fetchForecast();
    fetchSubscriptions();
    fetchSentiment();
    fetchPeer();
    fetchSeasonal();
    fetchEmergency();
  }, []);

  const fetchForecast = async () => {
    const res = await fetch(`http://localhost:8000/api/forecast/${userId}?months=3`);
    const data = await res.json();
    setForecast(data);
  };
  const fetchSubscriptions = async () => {
    const res = await fetch(`http://localhost:8000/api/subscriptions/${userId}`);
    const data = await res.json();
    setSubscriptions(data);
  };
  const fetchSentiment = async () => {
    const res = await fetch(`http://localhost:8000/api/sentiment/${userId}`);
    const data = await res.json();
    setSentiment(data);
  };
  const fetchPeer = async () => {
    const res = await fetch(`http://localhost:8000/api/peer/${userId}`);
    const data = await res.json();
    setPeerData(data);
  };
  const fetchSeasonal = async () => {
    const res = await fetch(`http://localhost:8000/api/seasonal/${userId}`);
    const data = await res.json();
    setSeasonal(data);
  };
  const fetchEmergency = async () => {
    const res = await fetch(`http://localhost:8000/api/emergency-fund?monthly_expenses=6000&months=6`);
    const data = await res.json();
    setEmergency(data);
  };
  const handleBillSplit = async () => {
    const res = await fetch(`http://localhost:8000/api/split-bill?amount=${splitAmount}&members=${splitMembers}`);
    const data = await res.json();
    setSplitResult(data);
  };
  const handlePriceAlert = async () => {
    const res = await fetch(`http://localhost:8000/api/price-alert?product=${priceProduct}&current=${priceCurrent}&desired=${priceDesired}`);
    const data = await res.json();
    setPriceResult(data);
  };
  const handleGoal = async () => {
    const res = await fetch(`http://localhost:8000/api/goal-predictor?target=${goalTarget}&current=${goalCurrent}&monthly=${goalMonthly}`);
    const data = await res.json();
    setGoalResult(data);
  };

  return (
    <div className="dashboard">
      <h2>🤖 AI Advanced Features (9-in-1)</h2>

      {forecast && forecast.forecasts && (
        <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
          <h3>📈 1. Budget Forecasting</h3>
          <p>Month 1: ₹{forecast.forecasts[0]?.predicted}</p>
          <p>Month 2: ₹{forecast.forecasts[1]?.predicted}</p>
          <p>Month 3: ₹{forecast.forecasts[2]?.predicted}</p>
          <p><strong>Total: ₹{forecast.total_forecast}</strong></p>
        </div>
      )}

      <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
        <h3>💰 2. Smart Bill Splitter</h3>
        <input type="number" placeholder="Amount" value={splitAmount} onChange={e=>setSplitAmount(e.target.value)} style={{marginRight:10,padding:5}}/>
        <input type="number" placeholder="Members" value={splitMembers} onChange={e=>setSplitMembers(e.target.value)} style={{marginRight:10,padding:5}}/>
        <button onClick={handleBillSplit} style={{padding:5,background:'#667eea',color:'white',border:'none',borderRadius:5}}>Split</button>
        {splitResult && <p>✅ Each pays: ₹{splitResult.per_person}</p>}
      </div>

      {subscriptions && (
        <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
          <h3>📋 3. Subscription Tracker</h3>
          {subscriptions.subscriptions?.length > 0 ? (
            subscriptions.subscriptions.map((s,i) => <p key={i}>🔁 {s.merchant} ({s.count}x)</p>)
          ) : <p>No subscriptions found</p>}
        </div>
      )}

      <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
        <h3>🏷️ 4. Price Drop Alert</h3>
        <input type="text" placeholder="Product" value={priceProduct} onChange={e=>setPriceProduct(e.target.value)} style={{marginRight:10,padding:5}}/>
        <input type="number" placeholder="Current" value={priceCurrent} onChange={e=>setPriceCurrent(e.target.value)} style={{marginRight:10,padding:5}}/>
        <input type="number" placeholder="Desired" value={priceDesired} onChange={e=>setPriceDesired(e.target.value)} style={{marginRight:10,padding:5}}/>
        <button onClick={handlePriceAlert} style={{padding:5,background:'#667eea',color:'white',border:'none',borderRadius:5}}>Check</button>
        {priceResult && <p>📢 {priceResult.recommendation}</p>}
      </div>

      {sentiment && (
        <div style={{marginBottom:20,padding:20,background:'linear-gradient(135deg,#667eea,#764ba2)',color:'white',borderRadius:10}}>
          <h3>😊 5. Spending Sentiment</h3>
          <p>Top category: <strong>{sentiment.top_category}</strong></p>
          <p>💡 {sentiment.advice}</p>
        </div>
      )}

      <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
        <h3>🎯 6. Goal Predictor</h3>
        <input type="number" placeholder="Target" value={goalTarget} onChange={e=>setGoalTarget(e.target.value)} style={{marginRight:10,padding:5}}/>
        <input type="number" placeholder="Current" value={goalCurrent} onChange={e=>setGoalCurrent(e.target.value)} style={{marginRight:10,padding:5}}/>
        <input type="number" placeholder="Monthly" value={goalMonthly} onChange={e=>setGoalMonthly(e.target.value)} style={{marginRight:10,padding:5}}/>
        <button onClick={handleGoal} style={{padding:5,background:'#667eea',color:'white',border:'none',borderRadius:5}}>Predict</button>
        {goalResult && <p>📅 Time: {goalResult.months_needed} months</p>}
      </div>

      {peerData && (
        <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
          <h3>👥 7. Peer Comparison</h3>
          <p>You: ₹{peerData.your_spending} | Peer: ₹{peerData.peer_average}</p>
          <p><strong>{peerData.advice}</strong></p>
        </div>
      )}

      {seasonal && (
        <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
          <h3>📅 8. Seasonal Trends</h3>
          <p>Peak month: {seasonal.peak_month} | Amount: ₹{seasonal.peak_amount}</p>
        </div>
      )}

      {emergency && (
        <div style={{marginBottom:20,padding:20,background:'#f0f0f0',borderRadius:10}}>
          <h3>🛡️ 9. Emergency Fund</h3>
          <p>Recommended: ₹{emergency.recommended_fund}</p>
          <p>{emergency.advice}</p>
        </div>
      )}
    </div>
  );
}

export default AdvancedFeatures;
