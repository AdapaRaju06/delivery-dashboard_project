import React, {useState} from 'react';
export default function Simulation(){
  const [drivers,setDrivers]=useState(2);
  const [start,setStart]=useState('09:00');
  const [maxH,setMaxH]=useState(8);
  const [result,setResult]=useState(null);
  const run = async ()=> {
    setResult(null);
    const res = await fetch('/api/simulate', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({available_drivers:drivers, route_start_time:start, max_hours_per_driver:maxH})});
    const j = await res.json();
    setResult(j);
  };
  return (
    <div>
      <h2>Simulation</h2>
      <label>Available drivers: <input type="number" value={drivers} onChange={e=>setDrivers(Number(e.target.value))}/></label><br/>
      <label>Route start time (HH:MM): <input value={start} onChange={e=>setStart(e.target.value)}/></label><br/>
      <label>Max hours per driver: <input type="number" value={maxH} onChange={e=>setMaxH(Number(e.target.value))}/></label><br/>
      <button onClick={run}>Run Simulation</button>
      {result && (
        <div style={{marginTop:12}}>
          <p><strong>Total Profit:</strong> ₹{result.total_profit_rs}</p>
          <p><strong>Efficiency:</strong> {result.efficiency_score}%</p>
          <h4>Orders</h4>
          <table border="1" cellPadding="6">
            <thead><tr><th>Order</th><th>Route</th><th>Driver</th><th>Profit</th><th>On-time</th></tr></thead>
            <tbody>
              {result.per_order.map(o=>(
                <tr key={o.order_id}><td>{o.order_id}</td><td>{o.route_id}</td><td>{o.driver_id}</td><td>{o.order_profit_rs}</td><td>{o.on_time? 'Yes':'No'}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
