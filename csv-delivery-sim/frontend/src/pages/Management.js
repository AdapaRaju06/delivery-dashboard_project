import React, {useEffect, useState} from 'react';
export default function Management(){
  const [drivers,setDrivers]=useState([]);
  const [routes,setRoutes]=useState([]);
  useEffect(()=>{ fetch('/api/drivers').then(r=>r.json()).then(setDrivers); fetch('/api/routes').then(r=>r.json()).then(setRoutes); },[]);
  return (
    <div>
      <h2>Management</h2>
      <h3>Drivers</h3>
      <ul>{drivers.map(d=><li key={d.id}>{d.name} — shift hrs: {d.current_shift_hours}</li>)}</ul>
      <h3>Routes</h3>
      <ul>{routes.map(r=><li key={r.id}>{r.route_name} — {r.distance_km} km — {r.traffic_level}</li>)}</ul>
      <p>CRUD interfaces available via API endpoints (use Postman / frontend extension to manage).</p>
    </div>
  );
}
