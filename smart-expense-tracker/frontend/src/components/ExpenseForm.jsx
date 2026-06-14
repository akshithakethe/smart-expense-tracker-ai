import React, { useState } from 'react';

function ExpenseForm({ userId }) {
  const [amount, setAmount] = useState('');
  const [description, setDescription] = useState('');
  const [merchant, setMerchant] = useState('');
  const [message, setMessage] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      const url = `http://127.0.0.1:8000/api/expenses/add?user_id=${userId}&amount=${amount}&description=${description}&merchant=${merchant}`;
      const response = await fetch(url, {
        method: 'POST'
      });
      
      const data = await response.json();
      
      if (response.ok) {
        setMessage(`? Expense added! Categorized as: ${data.category}`);
        setAmount('');
        setDescription('');
        setMerchant('');
        setTimeout(() => setMessage(''), 3000);
      } else {
        setMessage('? Error adding expense');
      }
    } catch (error) {
      setMessage('? Connection error');
    }
  };

  const handleVoiceInput = () => {
    if ('webkitSpeechRecognition' in window) {
      const recognition = new window.webkitSpeechRecognition();
      recognition.lang = 'en-US';
      recognition.onresult = async (event) => {
        const voiceText = event.results[0][0].transcript;
        const response = await fetch(`http://127.0.0.1:8000/api/expenses/voice?user_id=${userId}&voice_text=${voiceText}`, {
          method: 'POST'
        });
        const data = await response.json();
        if (data.success) {
          setMessage(`? Voice expense added: ?${data.amount} for ${data.description}`);
          setTimeout(() => window.location.reload(), 1500);
        } else {
          setMessage('? Could not understand voice command');
        }
      };
      recognition.start();
    } else {
      alert('Voice recognition not supported in this browser');
    }
  };

  return (
    <div className="expense-form">
      <h2>? Add New Expense</h2>
      
      <button onClick={handleVoiceInput} className="voice-btn">
        ?? Add by Voice Command
      </button>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Amount (?):</label>
          <input
            type="number"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            required
          />
        </div>
        
        <div className="form-group">
          <label>Description:</label>
          <input
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
            placeholder="e.g., Lunch, Groceries, Movie"
          />
        </div>
        
        <div className="form-group">
          <label>Merchant/Store:</label>
          <input
            type="text"
            value={merchant}
            onChange={(e) => setMerchant(e.target.value)}
            required
            placeholder="e.g., Swiggy, Amazon, Uber"
          />
        </div>
        
        <button type="submit">Add Expense</button>
      </form>
      
      {message && <div className="message">{message}</div>}
      
      <div className="ai-note">
        <strong>?? AI Feature:</strong> Expenses are automatically categorized! Try "Swiggy" ? Food, "Uber" ? Transport, "Amazon" ? Shopping
      </div>
    </div>
  );
}

export default ExpenseForm;
