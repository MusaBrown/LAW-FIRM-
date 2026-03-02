import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  BriefcaseIcon, 
  CheckCircleIcon, 
  ClockIcon, 
  ExclamationTriangleIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon
} from '@heroicons/react/24/outline';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import api from '../services/api';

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

const Dashboard = () => {
  const { data: analytics, isLoading } = useQuery({
    queryKey: ['dashboard-analytics'],
    queryFn: async () => {
      const response = await api.get('/analytics/dashboard');
      return response.data;
    },
  });

  const { data: caseload } = useQuery({
    queryKey: ['caseload-analytics'],
    queryFn: async () => {
      const response = await api.get('/analytics/caseload');
      return response.data;
    },
  });

  // Mock data for chart when real data isn't available
  const mockChartData = [
    { month: 'Jan', cases: 12 },
    { month: 'Feb', cases: 19 },
    { month: 'Mar', cases: 15 },
    { month: 'Apr', cases: 22 },
    { month: 'May', cases: 28 },
    { month: 'Jun', cases: 24 },
  ];

  const chartData = caseload?.monthly_intake?.map(item => ({
    month: `${item.year}-${String(item.month).padStart(2, '0')}`,
    cases: item.count
  })) || mockChartData;

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const stats = analytics?.overview || {};
  const distribution = analytics?.distribution || {};

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="text-slate-400 mt-1">Overview of your firm's performance</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Cases"
          value={stats.total_cases || 0}
          change="+12%"
          changeType="positive"
          icon={BriefcaseIcon}
          color="bg-blue-500"
        />
        <StatCard
          title="Active Cases"
          value={stats.active_cases || 0}
          change="+5%"
          changeType="positive"
          icon={ClockIcon}
          color="bg-amber-500"
        />
        <StatCard
          title="Win Rate"
          value={`${stats.win_rate || 0}%`}
          change="+2.3%"
          changeType="positive"
          icon={CheckCircleIcon}
          color="bg-green-500"
        />
        <StatCard
          title="Upcoming Deadlines"
          value={stats.upcoming_deadlines || 0}
          change="3 urgent"
          changeType="negative"
          icon={ExclamationTriangleIcon}
          color="bg-red-500"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Case Intake Over Time</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="month" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Line 
                  type="monotone" 
                  dataKey="cases" 
                  stroke="#3b82f6" 
                  strokeWidth={2}
                  dot={{ fill: '#3b82f6' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Cases by Type</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={Object.entries(distribution.by_type || {}).map(([type, count]) => ({
                type: type.replace('_', ' '),
                count
              }))}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="type" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h3 className="text-lg font-semibold text-white mb-4">Recent Activity</h3>
        <div className="space-y-4">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="flex items-center gap-4 p-3 bg-slate-800/50 rounded-lg">
              <div className="w-10 h-10 rounded-full bg-blue-500/10 flex items-center justify-center">
                <BriefcaseIcon className="w-5 h-5 text-blue-500" />
              </div>
              <div className="flex-1">
                <p className="text-slate-200">New case assigned to you</p>
                <p className="text-sm text-slate-400">Smith v. Jones - Contract Dispute</p>
              </div>
              <span className="text-sm text-slate-500">2h ago</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
