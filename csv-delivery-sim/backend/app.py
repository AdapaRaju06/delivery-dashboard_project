
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os, csv, pandas as pd
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='../frontend/build', static_url_path='/')
DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///data/dev.db'
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
class Driver(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    current_shift_hours = db.Column(db.Float, default=0.0)
    past_7_days_hours = db.Column(db.Float, default=0.0)

class Route(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    route_name = db.Column(db.String, nullable=False)
    distance_km = db.Column(db.Float, nullable=False)
    traffic_level = db.Column(db.String, nullable=False)
    base_time_min = db.Column(db.Float, nullable=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_value_rs = db.Column(db.Float, nullable=False)
    assigned_route = db.Column(db.Integer, db.ForeignKey('route.id'), nullable=False)
    delivery_timestamp = db.Column(db.DateTime, nullable=True)
    delivered = db.Column(db.Boolean, default=False)

db_dir = os.path.join(os.path.dirname(__file__), 'data')
os.makedirs(db_dir, exist_ok=True)

@app.before_first_request
def init_db():
    db.create_all()
    # load CSVs if tables empty
    if Driver.query.first() is None:
        drv_csv = os.path.join(os.path.dirname(__file__), 'drivers.csv')
        if os.path.exists(drv_csv):
            df = pd.read_csv(drv_csv)
            for _, r in df.iterrows():
                d = Driver(id=int(r['id']), name=r['name'], current_shift_hours=float(r.get('current_shift_hours',0)), past_7_days_hours=float(r.get('past_7_days_hours',0)))
                db.session.merge(d)
            db.session.commit()
    if Route.query.first() is None:
        route_csv = os.path.join(os.path.dirname(__file__), 'routes.csv')
        if os.path.exists(route_csv):
            df = pd.read_csv(route_csv)
            for _, r in df.iterrows():
                rt = Route(id=int(r['id']), route_name=r.get('route_name','Route'), distance_km=float(r.get('distance_km',0)), traffic_level=r.get('traffic_level','Medium'), base_time_min=float(r.get('base_time_min',0)))
                db.session.merge(rt)
            db.session.commit()
    if Order.query.first() is None:
        ord_csv = os.path.join(os.path.dirname(__file__), 'orders.csv')
        if os.path.exists(ord_csv):
            df = pd.read_csv(ord_csv)
            for _, r in df.iterrows():
                ts = r.get('delivery_timestamp', None)
                dt = None
                if pd.notna(ts):
                    try:
                        dt = pd.to_datetime(ts).to_pydatetime()
                    except:
                        dt = None
                o = Order(id=int(r['id']), order_value_rs=float(r.get('order_value_rs',0)), assigned_route=int(r.get('assigned_route',1)), delivery_timestamp=dt)
                db.session.merge(o)
            db.session.commit()

# CRUD Endpoints
@app.route('/api/drivers', methods=['GET','POST'])
def drivers():
    if request.method=='GET':
        ds = Driver.query.all()
        return jsonify([{'id':d.id,'name':d.name,'current_shift_hours':d.current_shift_hours,'past_7_days_hours':d.past_7_days_hours} for d in ds])
    data = request.json
    if not data or not data.get('name'):
        return jsonify({'error':'name required'}), 400
    d = Driver(name=data['name'], current_shift_hours=float(data.get('current_shift_hours',0)), past_7_days_hours=float(data.get('past_7_days_hours',0)))
    db.session.add(d); db.session.commit()
    return jsonify({'id':d.id}), 201

@app.route('/api/drivers/<int:did>', methods=['GET','PUT','DELETE'])
def driver_ops(did):
    d = Driver.query.get_or_404(did)
    if request.method=='GET':
        return jsonify({'id':d.id,'name':d.name,'current_shift_hours':d.current_shift_hours,'past_7_days_hours':d.past_7_days_hours})
    if request.method=='DELETE':
        db.session.delete(d); db.session.commit()
        return '',204
    data = request.json
    d.name = data.get('name', d.name)
    d.current_shift_hours = float(data.get('current_shift_hours', d.current_shift_hours))
    d.past_7_days_hours = float(data.get('past_7_days_hours', d.past_7_days_hours))
    db.session.commit()
    return jsonify({'id':d.id})

@app.route('/api/routes', methods=['GET','POST'])
def routes():
    if request.method=='GET':
        rs = Route.query.all()
        return jsonify([{'id':r.id,'route_name':r.route_name,'distance_km':r.distance_km,'traffic_level':r.traffic_level,'base_time_min':r.base_time_min} for r in rs])
    data = request.json
    if not data or not data.get('route_name'):
        return jsonify({'error':'route_name required'}), 400
    r = Route(route_name=data['route_name'], distance_km=float(data.get('distance_km',0)), traffic_level=data.get('traffic_level','Medium'), base_time_min=float(data.get('base_time_min',0)))
    db.session.add(r); db.session.commit()
    return jsonify({'id':r.id}), 201

@app.route('/api/routes/<int:rid>', methods=['GET','PUT','DELETE'])
def route_ops(rid):
    r = Route.query.get_or_404(rid)
    if request.method=='GET':
        return jsonify({'id':r.id,'route_name':r.route_name,'distance_km':r.distance_km,'traffic_level':r.traffic_level,'base_time_min':r.base_time_min})
    if request.method=='DELETE':
        db.session.delete(r); db.session.commit()
        return '',204
    data = request.json
    r.route_name = data.get('route_name', r.route_name)
    r.distance_km = float(data.get('distance_km', r.distance_km))
    r.traffic_level = data.get('traffic_level', r.traffic_level)
    r.base_time_min = float(data.get('base_time_min', r.base_time_min))
    db.session.commit()
    return jsonify({'id':r.id})

@app.route('/api/orders', methods=['GET','POST'])
def orders():
    if request.method=='GET':
        os_ = Order.query.all()
        return jsonify([{'id':o.id,'order_value_rs':o.order_value_rs,'assigned_route':o.assigned_route,'delivery_timestamp':o.delivery_timestamp.isoformat() if o.delivery_timestamp else None,'delivered':o.delivered} for o in os_])
    data = request.json
    if not data or 'order_value_rs' not in data or 'assigned_route' not in data:
        return jsonify({'error':'order_value_rs and assigned_route required'}), 400
    ts = data.get('delivery_timestamp', None)
    dt = None
    if ts:
        try:
            dt = datetime.fromisoformat(ts)
        except:
            dt = None
    o = Order(order_value_rs=float(data['order_value_rs']), assigned_route=int(data['assigned_route']), delivery_timestamp=dt)
    db.session.add(o); db.session.commit()
    return jsonify({'id':o.id}), 201

@app.route('/api/orders/<int:oid>', methods=['GET','PUT','DELETE'])
def order_ops(oid):
    o = Order.query.get_or_404(oid)
    if request.method=='GET':
        return jsonify({'id':o.id,'order_value_rs':o.order_value_rs,'assigned_route':o.assigned_route,'delivery_timestamp':o.delivery_timestamp.isoformat() if o.delivery_timestamp else None,'delivered':o.delivered})
    if request.method=='DELETE':
        db.session.delete(o); db.session.commit()
        return '',204
    data = request.json
    o.order_value_rs = float(data.get('order_value_rs', o.order_value_rs))
    o.assigned_route = int(data.get('assigned_route', o.assigned_route))
    ts = data.get('delivery_timestamp', None)
    if ts:
        try:
            o.delivery_timestamp = datetime.fromisoformat(ts)
        except:
            pass
    o.delivered = bool(data.get('delivered', o.delivered))
    db.session.commit()
    return jsonify({'id':o.id})

# Simulation endpoint
@app.route('/api/simulate', methods=['POST'])
def simulate():
    data = request.json or {}
    try:
        drivers_count = int(data.get('available_drivers', 0))
        start_time = data.get('route_start_time', '09:00')
        max_hours = float(data.get('max_hours_per_driver', 8))
    except Exception as e:
        return jsonify({'error':'invalid parameters','details':str(e)}), 400
    if drivers_count <= 0:
        return jsonify({'error':'available_drivers must be >0'}), 400
    drivers = Driver.query.limit(drivers_count).all()
    routes = {r.id: r for r in Route.query.all()}
    orders = Order.query.all()
    if not orders:
        return jsonify({'error':'no orders to simulate'}), 400

    per_order = []
    ontime = 0
    total = 0
    total_profit = 0.0

    now = datetime.now()
    base_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    try:
        h,m = map(int, start_time.split(':'))
        start_dt = base_date + timedelta(hours=h, minutes=m)
    except:
        start_dt = base_date + timedelta(hours=9)

    driver_index = 0
    driver_ids = [d.id for d in drivers]

    for o in orders:
        total += 1
        rt = routes.get(o.assigned_route)
        if not rt:
            continue
        travel_min = rt.base_time_min
        if rt.traffic_level.lower() == 'high':
            travel_min *= 1.25
        elif rt.traffic_level.lower() == 'low':
            travel_min *= 0.9
        did = driver_ids[driver_index % len(driver_ids)]
        driver_index += 1
        drv = Driver.query.get(did)
        fatigue = (drv.past_7_days_hours/7.0) > 8.0
        if fatigue:
            travel_min *= 1.3
        arrival = start_dt + timedelta(minutes=travel_min)
        penalty = 0.0
        if travel_min > rt.base_time_min + 10:
            penalty = 50.0
        on_time = travel_min <= rt.base_time_min + 10
        bonus = 0.0
        if on_time and o.order_value_rs > 1000:
            bonus = 0.1 * o.order_value_rs
        fuel_per_km = 5.0
        if rt.traffic_level.lower() == 'high':
            fuel_per_km += 2.0
        fuel_cost = fuel_per_km * rt.distance_km
        profit = o.order_value_rs + bonus - penalty - fuel_cost
        total_profit += profit
        if on_time:
            ontime += 1
        per_order.append({
            'order_id': o.id,
            'driver_id': did,
            'route_id': rt.id,
            'travel_min': round(travel_min,2),
            'arrival_iso': arrival.isoformat(),
            'on_time': on_time,
            'penalty_rs': penalty,
            'bonus_rs': round(bonus,2),
            'fuel_cost_rs': round(fuel_cost,2),
            'order_profit_rs': round(profit,2)
        })

    efficiency = (ontime/total*100) if total>0 else 0.0

    result = {
        'total_profit_rs': round(total_profit,2),
        'efficiency_score': round(efficiency,2),
        'on_time_deliveries': ontime,
        'total_deliveries': total,
        'per_order': per_order
    }
    return jsonify(result)

# Serve frontend (if built)
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        index = os.path.join(app.static_folder, 'index.html')
        if os.path.exists(index):
            return send_from_directory(app.static_folder, 'index.html')
        return jsonify({'message':'Backend running. Frontend not built.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
