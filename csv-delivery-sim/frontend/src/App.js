import React, {useState} from 'react';
import Dashboard from './pages/Dashboard';
import Simulation from './pages/Simulation';
import Management from './pages/Management';
export default function App(){
  const [view,setView]=useState('dashboard');
  return (
    <div style={{fontFamily:'Arial, sans-serif',padding:20}}>
      <h1>CSV Delivery — Simulation & KPI Dashboard</h1>
      <nav style={{marginBottom:12}}>
        <button onClick={()=>setView('dashboard')}>Dashboard</button>{' '}
        <button onClick={()=>setView('simulation')}>Simulation</button>{' '}
        <button onClick={()=>setView('management')}>Management</button>
      </nav>
      {view==='dashboard' && <Dashboard/>}
      {view==='simulation' && <Simulation/>}
      {view==='management' && <Management/>}
    </div>
  );
}
