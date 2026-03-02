import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  ChartBarIcon,
  TrophyIcon,
  BanknotesIcon,
  UsersIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon
} from '@heroicons/react/24/outline';
import { 
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from 'recharts';
import api from '../services/api';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'];

const StatCard = ({ title, value, change, changeType, icon: Icon, color }) => (
  <div className="card">
    <div className="flex items-start justify-between">
      <div>
        <p className="text-sm text-slate-400">{title}</p>
        <p className="text-2xl font-bold text-white mt-1">{value}</p>
        {change && (
          <div className={`flex items-center gap-1 mt-2 text-sm ${
            changeType === 'positive' ? 'text-green-400' : 'text-red-400'
          }`}>
            {changeType === 'positive' ? (
              <ArrowTrendingUpIcon className="w-4 h-4" />
            ) : (
              <ArrowTrendingDownIcon className="w-4 h-4" />
            )}
            <span>{change}</span>
          </div>
        )}
      </div>
      <div className={`p-3 rounded-xl ${color}`}>
        <Icon className="w-6 h-6 text-white" />
      </div>
    </div>
  </div>
);

const Analytics = () => {
  const [timeRange, setTimeRange] = useState('year');

  const { data: dashboardData } = useQuery({
    queryKey: ['dashboard-analytics'],
    queryFn: async () => {
      const response = await api.get('/analytics/dashboard');
      return response.data;
    },
  });

  const { data: winRates } = useQuery({
    queryKey: ['win-rates'],
    queryFn: async () => {
      const response = await api.get('/analytics/win-rates');
      return response.data;
    },
  });

  const { data: financial } = useQuery({
    queryKey: ['financial-analytics'],
    queryFn: async () => {
      const response = await api.get('/analytics/financial');
      return response.data;
    },
  });

  const distribution = dashboardData?.distribution || {};
  
  const caseTypeData = Object.entries(distribution.by_type || {}).map(([type, count]) => ({
    name: type.replace('_', ' ').toUpperCase(),
    value: count
  }));

  const winRateData = winRates?.by_lawyer?.slice(0, 5).map(lawyer => ({
    name: lawyer.lawyer_name.split(' ')[0],
    winRate: lawyer.win_rate,
    totalCases: lawyer.total_cases
  })) || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Analytics</h1>
          <p className="text-slate-400 mt-1">Performance metrics and insights</p>
        </div>
        <select
          value={timeRange}
          onChange={(e) => setTimeRange(e.target.value)}
          className="input"
        >
          <option value="month">This Month</option>
          <option value="quarter">This Quarter</option>
          <option value="year">This Year</option>
          <option value="all">All Time</option>
        </select>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Revenue"
          value={`$${(financial?.by_practice_area?.reduce((sum, area) => sum + (area.billed || 0), 0) / 1000000).toFixed(1)}M`}
          change="+15%"
          changeType="positive"
          icon={BanknotesIcon}
          color="bg-green-500"
        />
        <StatCard
          title="Win Rate"
          value={`${dashboardData?.overview?.win_rate || 0}%`}
          change="+2.3%"
          changeType="positive"
          icon={TrophyIcon}
          color="bg-blue-500"
        />
        <StatCard
          title="Active Cases"
          value={dashboardData?.overview?.active_cases || 0}
          change="-3%"
          changeType="negative"
          icon={ChartBarIcon}
          color="bg-purple-500"
        />
        <StatCard
          title="Total Clients"
          value={dashboardData?.overview?.total_cases || 0}
          change="+8%"
          changeType="positive"
          icon={UsersIcon}
          color="bg-amber-500"
        />
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Cases by Type</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={caseTypeData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {caseTypeData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Win Rates by Lawyer</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={winRateData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Bar dataKey="winRate" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Revenue by Practice Area */}
      <div className="card">
        <h3 className="text-lg font-semibold text-white mb-4">Revenue by Practice Area</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-700">
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Practice Area</th>
                <th className="text-right py-3 px-4 text-sm font-medium text-slate-400">Billed</th>
                <th className="text-right py-3 px-4 text-sm font-medium text-slate-400">Paid</th>
                <th className="text-right py-3 px-4 text-sm font-medium text-slate-400">Outstanding</th>
                <th className="text-right py-3 px-4 text-sm font-medium text-slate-400">Collection Rate</th>
              </tr>
            </thead>
            <tbody>
              {financial?.by_practice_area?.map((area) => {
                const collectionRate = area.billed > 0 ? (area.paid / area.billed * 100).toFixed(1) : 0;
                return (
                  <tr key={area.case_type} className="border-b border-slate-700/50">
                    <td className="py-3 px-4 text-slate-200 capitalize">{area.case_type.replace('_', ' ')}</td>
                    <td className="py-3 px-4 text-right text-slate-200">${area.billed?.toLocaleString()}</td>
                    <td className="py-3 px-4 text-right text-green-400">${area.paid?.toLocaleString()}</td>
                    <td className="py-3 px-4 text-right text-amber-400">${area.outstanding?.toLocaleString()}</td>
                    <td className="py-3 px-4 text-right">
                      <span className={`${collectionRate > 80 ? 'text-green-400' : 'text-amber-400'}`}>
                        {collectionRate}%
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
