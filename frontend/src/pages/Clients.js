import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  PlusIcon, 
  MagnifyingGlassIcon,
  UserIcon,
  BuildingOfficeIcon,
  CheckCircleIcon,
  ExclamationCircleIcon,
  PhoneIcon,
  EnvelopeIcon
} from '@heroicons/react/24/outline';
import api from '../services/api';

const Clients = () => {
  const [search, setSearch] = useState('');
  const [clientType, setClientType] = useState('');

  const { data: clients, isLoading } = useQuery({
    queryKey: ['clients', { search, clientType }],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (clientType) params.append('client_type', clientType);
      
      const response = await api.get(`/clients?${params}`);
      return response.data;
    },
  });

  const getClientIcon = (type) => {
    return type === 'corporate' ? BuildingOfficeIcon : UserIcon;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Clients</h1>
          <p className="text-slate-400 mt-1">Manage your client relationships</p>
        </div>
        <button className="btn-primary flex items-center gap-2">
          <PlusIcon className="w-5 h-5" />
          New Client
        </button>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex flex-wrap gap-4">
          <div className="relative flex-1 min-w-[200px]">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
            <input
              type="text"
              placeholder="Search clients..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="input w-full pl-10"
            />
          </div>
          <select
            value={clientType}
            onChange={(e) => setClientType(e.target.value)}
            className="input"
          >
            <option value="">All Types</option>
            <option value="individual">Individual</option>
            <option value="corporate">Corporate</option>
            <option value="nonprofit">Nonprofit</option>
            <option value="government">Government</option>
          </select>
        </div>
      </div>

      {/* Clients Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {isLoading ? (
          <div className="col-span-full flex items-center justify-center h-64">
            <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : clients?.length === 0 ? (
          <div className="col-span-full text-center py-12 text-slate-400">
            No clients found
          </div>
        ) : (
          clients?.map((client) => {
            const Icon = getClientIcon(client.client_type);
            return (
              <div key={client.id} className="card hover:border-slate-600 transition-colors">
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 rounded-xl bg-blue-500/10 flex items-center justify-center">
                      <Icon className="w-6 h-6 text-blue-500" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-white">{client.name}</h3>
                      <p className="text-sm text-slate-400 capitalize">{client.client_type}</p>
                    </div>
                  </div>
                  {client.conflict_check_status === 'cleared' ? (
                    <CheckCircleIcon className="w-5 h-5 text-green-500" title="Conflict check cleared" />
                  ) : (
                    <ExclamationCircleIcon className="w-5 h-5 text-amber-500" title="Conflict check pending" />
                  )}
                </div>

                <div className="mt-4 space-y-2">
                  {client.email && (
                    <div className="flex items-center gap-2 text-sm text-slate-400">
                      <EnvelopeIcon className="w-4 h-4" />
                      {client.email}
                    </div>
                  )}
                  {client.phone && (
                    <div className="flex items-center gap-2 text-sm text-slate-400">
                      <PhoneIcon className="w-4 h-4" />
                      {client.phone}
                    </div>
                  )}
                </div>

                <div className="mt-4 pt-4 border-t border-slate-700 flex items-center justify-between">
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    client.engagement_letter_signed 
                      ? 'bg-green-500/10 text-green-400' 
                      : 'bg-amber-500/10 text-amber-400'
                  }`}>
                    {client.engagement_letter_signed ? 'Engaged' : 'Engagement Pending'}
                  </span>
                  <button className="text-sm text-blue-400 hover:text-blue-300">
                    View Details
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};

export default Clients;
