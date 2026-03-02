import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { 
  PlusIcon, 
  MagnifyingGlassIcon,
  FunnelIcon,
  ChevronLeftIcon,
  ChevronRightIcon
} from '@heroicons/react/24/outline';
import api from '../services/api';

const caseStatusColors = {
  intake: 'bg-slate-500',
  active: 'bg-blue-500',
  pending: 'bg-amber-500',
  discovery: 'bg-purple-500',
  negotiation: 'bg-cyan-500',
  trial: 'bg-red-500',
  settled: 'bg-green-500',
  won: 'bg-green-600',
  lost: 'bg-red-600',
  dismissed: 'bg-slate-400',
  appeal: 'bg-orange-500',
  closed: 'bg-slate-600',
  archived: 'bg-slate-700',
};

const priorityColors = {
  low: 'text-slate-400',
  medium: 'text-blue-400',
  high: 'text-amber-400',
  urgent: 'text-red-400',
};

const Cases = () => {
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');
  const [caseType, setCaseType] = useState('');
  const [page, setPage] = useState(0);
  const limit = 20;

  const { data: cases, isLoading } = useQuery({
    queryKey: ['cases', { search, status, caseType, page }],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (status) params.append('status', status);
      if (caseType) params.append('case_type', caseType);
      params.append('skip', String(page * limit));
      params.append('limit', String(limit));
      
      const response = await api.get(`/cases?${params}`);
      return response.data;
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Cases</h1>
          <p className="text-slate-400 mt-1">Manage your firm's cases</p>
        </div>
        <button className="btn-primary flex items-center gap-2">
          <PlusIcon className="w-5 h-5" />
          New Case
        </button>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex flex-wrap gap-4">
          <div className="relative flex-1 min-w-[200px]">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
            <input
              type="text"
              placeholder="Search cases..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="input w-full pl-10"
            />
          </div>
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="input"
          >
            <option value="">All Statuses</option>
            <option value="intake">Intake</option>
            <option value="active">Active</option>
            <option value="pending">Pending</option>
            <option value="discovery">Discovery</option>
            <option value="trial">Trial</option>
            <option value="closed">Closed</option>
          </select>
          <select
            value={caseType}
            onChange={(e) => setCaseType(e.target.value)}
            className="input"
          >
            <option value="">All Types</option>
            <option value="civil">Civil</option>
            <option value="criminal">Criminal</option>
            <option value="corporate">Corporate</option>
            <option value="family">Family</option>
            <option value="contract">Contract</option>
          </select>
          <button className="btn-secondary flex items-center gap-2">
            <FunnelIcon className="w-5 h-5" />
            Filter
          </button>
        </div>
      </div>

      {/* Cases Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-700">
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Case</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Client</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Type</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Status</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Priority</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Win Prob</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-slate-400">Opened</th>
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-400">
                    Loading...
                  </td>
                </tr>
              ) : cases?.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-400">
                    No cases found
                  </td>
                </tr>
              ) : (
                cases?.map((caseItem) => (
                  <tr 
                    key={caseItem.id} 
                    className="border-b border-slate-700/50 hover:bg-slate-800/50 transition-colors"
                  >
                    <td className="py-3 px-4">
                      <Link 
                        to={`/cases/${caseItem.id}`}
                        className="block"
                      >
                        <p className="font-medium text-white hover:text-blue-400 transition-colors">
                          {caseItem.title}
                        </p>
                        <p className="text-sm text-slate-500">{caseItem.case_number}</p>
                      </Link>
                    </td>
                    <td className="py-3 px-4">
                      <span className="text-slate-300">{caseItem.client_name}</span>
                    </td>
                    <td className="py-3 px-4">
                      <span className="text-slate-400 capitalize">
                        {caseItem.case_type.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium text-white ${caseStatusColors[caseItem.status] || 'bg-slate-500'}`}>
                        {caseItem.status}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`capitalize font-medium ${priorityColors[caseItem.priority_level] || 'text-slate-400'}`}>
                        {caseItem.priority_level}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      {caseItem.win_probability !== null ? (
                        <div className="flex items-center gap-2">
                          <div className="w-16 h-2 bg-slate-700 rounded-full overflow-hidden">
                            <div 
                              className={`h-full rounded-full ${
                                caseItem.win_probability > 70 ? 'bg-green-500' :
                                caseItem.win_probability > 40 ? 'bg-amber-500' : 'bg-red-500'
                              }`}
                              style={{ width: `${caseItem.win_probability}%` }}
                            />
                          </div>
                          <span className="text-sm text-slate-300">
                            {Math.round(caseItem.win_probability)}%
                          </span>
                        </div>
                      ) : (
                        <span className="text-slate-500">-</span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-slate-400">
                      {new Date(caseItem.open_date).toLocaleDateString()}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="flex items-center justify-between p-4 border-t border-slate-700">
          <button
            onClick={() => setPage(p => Math.max(0, p - 1))}
            disabled={page === 0}
            className="flex items-center gap-2 text-slate-400 hover:text-slate-100 disabled:opacity-50"
          >
            <ChevronLeftIcon className="w-5 h-5" />
            Previous
          </button>
          <span className="text-slate-400">Page {page + 1}</span>
          <button
            onClick={() => setPage(p => p + 1)}
            disabled={cases?.length < limit}
            className="flex items-center gap-2 text-slate-400 hover:text-slate-100 disabled:opacity-50"
          >
            Next
            <ChevronRightIcon className="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default Cases;
