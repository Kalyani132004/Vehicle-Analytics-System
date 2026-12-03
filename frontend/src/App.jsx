
import React, { useEffect, useState } from 'react';

import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  Camera,
  CarFront,
  Database,
  LayoutDashboard,
  RadioTower,
  RefreshCw,
  Search,
  ShieldCheck,
  Truck,
  Wifi,
} from 'lucide-react';

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

const API = 'http://127.0.0.1:5000';

const palette = [
  '#43d9c8',
  '#668cff',
  '#a78bfa',
  '#f2b85d',
  '#e8799b',
];

export default function App() {
  const [stats, S] = useState(null);
  const [events, E] = useState([]);
  const [health, H] = useState(null);
  const [stream, T] = useState(null);

  const [err, Err] = useState('');
  const [q, Q] = useState('');
  const [filter, F] = useState('All');

  const [now, N] = useState(new Date());
  const [busy, B] = useState(false);

  // Fetch dashboard data
  async function refresh() {
    B(true);

    try {
      const paths = [
        '/api/stats',
        '/api/events',
        '/api/health',
        '/api/stream/status',
      ];

      const results = await Promise.all(
        paths.map(async (path) => {
          const response = await fetch(API + path);

          if (!response.ok) {
            throw new Error(
              `${path} failed: ${response.status}`
            );
          }

          return response.json();
        })
      );

      const [s, e, h, t] = results;

      S(s);
      E(e);
      H(h);
      T(t);

      Err('');
    } catch (error) {
      console.error('Dashboard API error:', error);
      Err(error.message);
    } finally {
      B(false);
    }
  }

  // Auto refresh
  useEffect(() => {
    refresh();

    const a = setInterval(refresh, 5000);
    const b = setInterval(() => N(new Date()), 1000);

    return () => {
      clearInterval(a);
      clearInterval(b);
    };
  }, []);

  // Filter vehicle events
  const filtered = events.filter(
    (x) =>
      `${x.vehicle_id} ${x.vehicle_type} ${x.vehicle_color}`
        .toLowerCase()
        .includes(q.toLowerCase()) &&
      (filter === 'All' || x.direction === filter)
  );

  const live = !!stream?.running;

  // Recent vehicle activity
  const activity = events
    .slice(0, 12)
    .reverse()
    .map((x) => ({
      time: new Date(x.event_timestamp).toLocaleTimeString(
        [],
        {
          hour: '2-digit',
          minute: '2-digit',
        }
      ),
      count: 1,
    }));

  return (
    <div className="shell">

      {/* Sidebar */}
      <aside className="side">

        <div className="brand">
          <div className="logo">
            <RadioTower />
          </div>

          <div>
            <b>VANTA<span>.</span></b>
            <small>TRAFFIC INTELLIGENCE</small>
          </div>
        </div>

        <div className="zone">
          <i />
          <div>
            <b>City Operations</b>
            <small>Primary monitoring zone</small>
          </div>
        </div>

        <label>WORKSPACE</label>

        <div className="nav active">
          <LayoutDashboard /> Overview
        </div>

        <div className="nav">
          <Camera /> Live monitoring
          <i className="green" />
        </div>

        <div className="nav">
          <Activity /> Vehicle events
        </div>

        <div className="nav">
          <ShieldCheck /> System health
        </div>

        <div className="sidebottom">

          <div className="privacy">
            <ShieldCheck />
            <b>Local processing enabled</b>
            <small>
              Analytics data stays on this workstation.
            </small>
          </div>

          <div className="operator">
            <b>OP</b>
            <span>
              Operator console
              <small>Administrator</small>
            </span>
          </div>

        </div>
      </aside>

      {/* Main Dashboard */}
      <main>

        {/* Header */}
        <header>
          <span>
            Workspace / <b>Overview</b>
          </span>

          <div>
            <span className={`pill ${live ? '' : 'off'}`}>
              <i />
              {live ? 'SYSTEM LIVE' : 'CHECK CONNECTIONS'}
            </span>

            <span className="clock">
              {now.toLocaleTimeString()}
            </span>

            <b className="avatar">VA</b>
          </div>
        </header>

        <section className="content">

          {/* Page Heading */}
          <div className="heading">

            <div>
              <label>INTELLIGENCE OVERVIEW</label>
              <h1>Traffic command centre</h1>
              <p>
                Live vehicle movement, classification and corridor activity.
              </p>
            </div>

            <button onClick={refresh} disabled={busy}>
              <RefreshCw size={15} />
              Refresh
            </button>

          </div>

          {/* Error Message */}
          {err && (
            <div className="alert">
              <Wifi /> {err}
            </div>
          )}

          {/* Statistics Cards */}
          <div className="metrics">

            <Metric
              title="TOTAL VEHICLE EVENTS"
              value={stats?.total}
              note="Recorded crossing events"
              icon={<CarFront />}
            />

            <Metric
              title="INBOUND MOVEMENT"
              value={stats?.in_count}
              note="Vehicles crossing inward"
              icon={<ArrowDownRight />}
            />

            <Metric
              title="OUTBOUND MOVEMENT"
              value={stats?.out_count}
              note="Vehicles crossing outward"
              icon={<ArrowUpRight />}
            />

            <Metric
              title="CAMERA STREAM"
              value={live ? 'LIVE' : 'OFFLINE'}
              note={stream?.message || 'Waiting for pipeline'}
              icon={<RadioTower />}
            />

          </div>

          {/* Live Monitoring and System Health */}
          <div className="maingrid">

            <article className="panel">

              <Panel
                title="Live monitoring"
                tag="CAMERA 01 / NORTH CORRIDOR"
              />

              <div className="video">

                <img
                  src={`${API}/api/preview.jpg?t=${Math.floor(
                    now.getTime() / 1500
                  )}`}
                  onError={(e) => {
                    e.currentTarget.style.display = 'none';
                  }}
                  alt="Processed camera preview"
                />

                {!live && (
                  <div className="placeholder">
                    <Camera size={34} />
                    <b>Awaiting camera feed</b>
                    <small>
                      Start the Python detection pipeline to display frames.
                    </small>
                  </div>
                )}

                <div className="vidtop">
                  ● CAM-01
                  <span>YOLO + BYTETRACK</span>
                </div>

                <div className="vidbottom">
                  IN <b>{stats?.in_count ?? 0}</b>

                  <span>
                    OUT <b>{stats?.out_count ?? 0}</b>
                  </span>

                  <small>LOCAL RTSP</small>
                </div>

              </div>

              <div className="footline">
                <span>
                  <i className={live ? 'green' : 'amber'} />
                  {live
                    ? 'Detection pipeline active'
                    : 'Pipeline not detected'}
                </span>

                <small>
                  {stream?.run_id
                    ? `RUN ${stream.run_id}`
                    : 'NO ACTIVE SESSION'}
                </small>
              </div>

            </article>

            {/* System Health */}
            <article className="panel">

              <Panel
                title="System health"
                tag="INFRASTRUCTURE"
              />

              <div className="healthscore">
                <b>
                  {health?.database && live ? 'OK' : '—'}
                </b>

                <span>
                  {health?.database && live
                    ? 'All systems ready'
                    : 'Attention required'}

                  <small>Component availability</small>
                </span>
              </div>

              <Health
                name="Flask API"
                ok={!!health?.api}
              />

              <Health
                name="PostgreSQL"
                ok={!!health?.database}
              />

              <Health
                name="RTSP / Detector"
                ok={live}
              />

              <div className="note">
                <Database size={15} />
                Local database connection
              </div>

            </article>

          </div>

          {/* Charts */}
          <div className="charts">

            {/* Vehicle Activity Chart */}
            <article className="panel">

              <Panel
                title="Vehicle activity"
                tag="LATEST EVENTS"
              />

              <div className="chart">

                {activity.length ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={activity}>

                      <defs>
                        <linearGradient
                          id="fill"
                          x1="0"
                          y1="0"
                          x2="0"
                          y2="1"
                        >
                          <stop
                            offset="0%"
                            stopColor="#43d9c8"
                            stopOpacity=".3"
                          />

                          <stop
                            offset="100%"
                            stopColor="#43d9c8"
                            stopOpacity="0"
                          />
                        </linearGradient>
                      </defs>

                      <CartesianGrid
                        stroke="#26364a"
                        strokeDasharray="3 4"
                        vertical={false}
                      />

                      <XAxis
                        dataKey="time"
                        tick={{ fill: '#8392a8', fontSize: 10 }}
                        axisLine={false}
                        tickLine={false}
                      />

                      <YAxis
                        tick={{ fill: '#8392a8', fontSize: 10 }}
                        axisLine={false}
                        tickLine={false}
                      />

                      <Tooltip />

                      <Area
                        dataKey="count"
                        stroke="#43d9c8"
                        fill="url(#fill)"
                      />

                    </AreaChart>
                  </ResponsiveContainer>
                ) : (
                  <Empty>No recent event activity.</Empty>
                )}

              </div>
            </article>

            {/* Vehicle Classification */}
            <article className="panel">

              <Panel
                title="Vehicle classification"
                tag="DATABASE BREAKDOWN"
              />

              <div className="piearea">

                {stats?.types?.length ? (
                  <>
                    <div className="pie">

                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>

                          <Pie
                            data={stats.types}
                            dataKey="value"
                            nameKey="name"
                            innerRadius="65%"
                            outerRadius="90%"
                            paddingAngle={4}
                          >
                            {stats.types.map((x, i) => (
                              <Cell
                                key={x.name}
                                fill={palette[i % palette.length]}
                              />
                            ))}
                          </Pie>

                          <Tooltip />

                        </PieChart>
                      </ResponsiveContainer>

                      <b>
                        {stats.total}
                        <small>EVENTS</small>
                      </b>

                    </div>

                    <div className="legend">

                      {stats.types.map((x, i) => (
                        <div key={x.name}>
                          <i
                            style={{
                              background: palette[i % palette.length],
                            }}
                          />

                          {x.name}

                          <b>{x.value}</b>
                        </div>
                      ))}

                    </div>
                  </>
                ) : (
                  <Empty>No classification data yet.</Empty>
                )}

              </div>
            </article>

          </div>

          {/* Vehicle Event Log */}
          <article className="panel">

            <Panel
              title="Vehicle event log"
              tag={`${filtered.length} RECORDS`}
            />

            <div className="tools">

              <div>
                <Search />

                <input
                  placeholder="Search ID, type or colour..."
                  value={q}
                  onChange={(e) => Q(e.target.value)}
                />
              </div>

              <select
                value={filter}
                onChange={(e) => F(e.target.value)}
              >
                <option>All</option>
                <option>IN</option>
                <option>OUT</option>
              </select>

            </div>

            <div className="tablewrap">

              <table>

                <thead>
                  <tr>
                    <th>VEHICLE ID</th>
                    <th>CLASS</th>
                    <th>EST. COLOUR</th>
                    <th>DIRECTION</th>
                    <th>TIMESTAMP</th>
                  </tr>
                </thead>

                <tbody>

                  {filtered.slice(0, 12).map((x) => (
                    <tr key={x.id}>

                      <td className="mono">
                        {x.vehicle_id}
                      </td>

                      <td>
                        <Truck size={13} />
                        {' '}{x.vehicle_type}
                      </td>

                      <td>{x.vehicle_color}</td>

                      <td>
                        <span
                          className={`direction ${
                            x.direction === 'IN' ? 'in' : 'out'
                          }`}
                        >
                          {x.direction}
                        </span>
                      </td>

                      <td className="mono">
                        {new Date(x.event_timestamp).toLocaleString()}
                      </td>

                    </tr>
                  ))}

                  {!filtered.length && (
                    <tr>
                      <td colSpan="5" className="emptyrow">
                        No vehicle events recorded yet.
                      </td>
                    </tr>
                  )}

                </tbody>
              </table>

            </div>

            <div className="tablefoot">
              Latest database records
              <span>Auto-refresh · 5 sec</span>
            </div>

          </article>

          {/* Footer */}
          <footer>
            VANTA TRAFFIC INTELLIGENCE
            <span>LOCAL ANALYTICS CONSOLE</span>
          </footer>

        </section>
      </main>
    </div>
  );
}

// Statistics Card
function Metric({ title, value, note, icon }) {
  return (
    <article className="metric">

      <div>
        {title}
        <span>{icon}</span>
      </div>

      <strong>
        {value === undefined ? '—' : value}
      </strong>

      <small>{note}</small>

    </article>
  );
}

// Panel Heading
function Panel({ title, tag }) {
  return (
    <div className="panelhead">

      <div>
        <label>MONITORING / ANALYTICS</label>
        <h2>{title}</h2>
      </div>

      <small>{tag}</small>

    </div>
  );
}

// System Health Status
function Health({ name, ok }) {
  return (
    <div className="healthrow">

      <i className={ok ? 'green' : 'amber'} />

      <b>{name}</b>

      <span>{ok ? 'ONLINE' : 'OFFLINE'}</span>

    </div>
  );
}

// Empty State
function Empty({ children }) {
  return (
    <div className="empty">
      {children}
    </div>
  );
}
