import React from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import { BarChart3, TrendingUp } from "lucide-react";

const SERIES_COLORS = [
  "#2563eb", // blue
  "#16a34a", // green
  "#d97706", // amber
  "#dc2626", // red
  "#9333ea", // purple
  "#0891b2", // cyan
];

export default function EconomicChart({ chartData }) {
  if (!chartData || !chartData.data || !Array.isArray(chartData.data) || chartData.data.length === 0) {
    return null;
  }

  const {
    type = "bar",
    title = "Economic Trends",
    xAxis = "year",
    series = [],
    data = [],
    unit = "",
  } = chartData;

  // Auto-detect series keys if not explicitly provided
  const detectedSeries =
    series.length > 0
      ? series
      : Object.keys(data[0] || {}).filter((k) => k !== xAxis && typeof data[0][k] === "number");

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="chart-tooltip">
          <p className="tooltip-label">{`${xAxis.toUpperCase()}: ${label}`}</p>
          {payload.map((entry, index) => (
            <p key={`item-${index}`} style={{ color: entry.color }} className="tooltip-item">
              <span className="tooltip-dot" style={{ backgroundColor: entry.color }}></span>
              {`${entry.name}: `}
              <strong>
                {entry.value} {unit}
              </strong>
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="economic-chart-card">
      <div className="chart-header">
        <div className="chart-icon">
          {type === "line" ? <TrendingUp size={18} /> : <BarChart3 size={18} />}
        </div>
        <h4 className="chart-title">{title}</h4>
      </div>

      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={260}>
          {type === "line" ? (
            <LineChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
              <XAxis dataKey={xAxis} stroke="#94a3b8" tick={{ fontSize: 12 }} />
              <YAxis stroke="#94a3b8" tick={{ fontSize: 12 }} />
              <Tooltip content={<CustomTooltip />} />
              <Legend wrapperStyle={{ fontSize: 12, paddingTop: 6 }} />
              {detectedSeries.map((s, idx) => (
                <Line
                  key={s}
                  type="monotone"
                  dataKey={s}
                  stroke={SERIES_COLORS[idx % SERIES_COLORS.length]}
                  strokeWidth={2.5}
                  dot={{ r: 4 }}
                  activeDot={{ r: 6 }}
                />
              ))}
            </LineChart>
          ) : (
            <BarChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
              <XAxis dataKey={xAxis} stroke="#94a3b8" tick={{ fontSize: 12 }} />
              <YAxis stroke="#94a3b8" tick={{ fontSize: 12 }} />
              <Tooltip content={<CustomTooltip />} />
              <Legend wrapperStyle={{ fontSize: 12, paddingTop: 6 }} />
              {detectedSeries.map((s, idx) => (
                <Bar
                  key={s}
                  dataKey={s}
                  fill={SERIES_COLORS[idx % SERIES_COLORS.length]}
                  radius={[4, 4, 0, 0]}
                  maxBarSize={45}
                />
              ))}
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}
