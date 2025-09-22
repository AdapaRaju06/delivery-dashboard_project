import React, {useEffect, useState} from 'react';
export default function Dashboard(){
  const [kpi,setKpi]=useState(null);
  useEffect(()=>{
    fetch('/api/simulate', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({available_drivers:2, route_start_time:'09:00', max_hours_per_driver:8})})
      .then(r=>r.json()).then(setKpi).catch(()=>{});
  },[]);
  if(!kpi) return <div>Loading KPIs...</div>;
  return (
    <div>
      <h2>Dashboard</h2>
      <p><strong>Total Profit:</strong> ₹{kpi.total_profit_rs}</p>
      <p><strong>Efficiency Score:</strong> {kpi.efficiency_score}%</p>
      <p><strong>On-time / Total:</strong> {kpi.on_time_deliveries} / {kpi.total_deliveries}</p>
      <h3>Per-order sample</h3>
      <table border="1" cellPadding="6">
        <thead><tr><th>Order</th><th>Driver</th><th>Profit (₹)</th><th>On-time</th></tr></thead>
        <tbody>
          {kpi.per_order.slice(0,10).map(o=>(
            <tr key={o.order_id}><td>{o.order_id}</td><td>{o.driver_id}</td><td>{o.order_profit_rs}</td><td>{o.on_time? 'Yes':'No'}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
