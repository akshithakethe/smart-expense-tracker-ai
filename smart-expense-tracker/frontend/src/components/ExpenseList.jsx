import React, { useState, useEffect } from 'react';

function ExpenseList({ userId }) {
  const [expenses, setExpenses] = useState([]);
  const [filter, setFilter] = useState('');

  useEffect(() => {
    fetchExpenses();
  }, []);

  const fetchExpenses = async () => {
    const url = `http://127.0.0.1:8000/api/expenses/${userId}?limit=100`;
    const response = await fetch(url);
    const data = await response.json();
    setExpenses(data);
  };

  const deleteExpense = async (id) => {
    if (window.confirm('Delete this expense?')) {
      await fetch(`http://127.0.0.1:8000/api/expenses/${id}`, { method: 'DELETE' });
      fetchExpenses();
    }
  };

  const filteredExpenses = filter 
    ? expenses.filter(e => e.category === filter)
    : expenses;

  const categories = [...new Set(expenses.map(e => e.category))];
  const total = filteredExpenses.reduce((sum, e) => sum + e.amount, 0);

  return (
    <div className="expense-list">
      <h2>📋 Expense History</h2>
      
      <div className="filters" style={{margin: '20px 0'}}>
        <label>Filter by category: </label>
        <select onChange={(e) => setFilter(e.target.value)} value={filter} style={{padding: '8px', marginLeft: '10px', borderRadius: '8px'}}>
          <option value="">All Categories</option>
          {categories.map(cat => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>
      </div>
      
      <div className="total" style={{fontSize: '20px', margin: '20px 0', padding: '15px', background: '#f8f9fa', borderRadius: '10px'}}>
        <strong>Total: ₹{total}</strong>
      </div>
      
      {filteredExpenses.length > 0 ? (
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Description</th>
              <th>Merchant</th>
              <th>Category</th>
              <th>Amount</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {filteredExpenses.map((expense) => (
              <tr key={expense.id}>
                <td>{expense.date}</td>
                <td>{expense.description}</td>
                <td>{expense.merchant}</td>
                <td>{expense.category}</td>
                <td>₹{expense.amount}</td>
                <td>
                  <button className="delete-btn" onClick={() => deleteExpense(expense.id)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p>No expenses found. Add your first expense!</p>
      )}
    </div>
  );
}

export default ExpenseList;
