import React, { useState } from 'react';
import { useParams } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import { 
  ArrowLeftIcon,
  DocumentTextIcon,
  CalendarIcon,
  SparklesIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ClockIcon,
  PlayIcon
} from '@heroicons/react/24/outline';
import { Link } from 'react-router-dom';
import { toast } from 'react-hot-toast';
import api from '../services/api';

const TabButton = ({ active, onClick, children }) => (
  <button
    onClick={onClick}
    className={`px-4 py-2 font-medium transition-colors ${
      active 
        ? 'text-blue-400 border-b-2 border-blue-400' 
        : 'text-slate-400 hover:text-slate-200'
    }`}
  >
    {children}
  </button>
);

const CaseDetail = () => {
  const { id } = useParams();
  const [activeTab, setActiveTab] = useState('overview');
  const [analyzing, setAnalyzing] = useState(false);

  const { data: caseData, refetch } = useQuery({
    queryKey: ['case', id],
    queryFn: async () => {
      const response = await api.get(`/cases/${id}`);
      return response.data;
    },
  });

  const analyzeMutation = useMutation({
    mutationFn: async () => {
      setAnalyzing(true);
      const response = await api.post(`/cases/${id}/analyze`);
      return response.data;
    },
    onSuccess: () => {
      toast.success('Analysis complete!');
      refetch();
      setAnalyzing(false);
    },
    onError: () => {
      toast.error('Analysis failed');
      setAnalyzing(false);
    },
  });

  if (!caseData) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <Link to="/cases" className="flex items-center gap-2 text-slate-400 hover:text-slate-200 mb-2">
            <ArrowLeftIcon className="w-4 h-4" />
            Back to cases
          </Link>
          <h1 className="text-2xl font-bold text-white">{caseData.title}</h1>
          <p className="text-slate-400">{caseData.case_number}</p>
        </div>
        <button
          onClick={() => analyzeMutation.mutate()}
          disabled={analyzing}
          className="btn-primary flex items-center gap-2"
        >
          {analyzing ? (
            <>
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              Analyzing...
            </>
          ) : (
            <>
              <SparklesIcon className="w-5 h-5" />
              AI Analysis
            </>
          )}
        </button>
      </div>

      {/* Tabs */}
      <div className="border-b border-slate-700">
        <div className="flex gap-6">
          <TabButton active={activeTab === 'overview'} onClick={() => setActiveTab('overview')}>
            Overview
          </TabButton>
          <TabButton active={activeTab === 'documents'} onClick={() => setActiveTab('documents')}>
            Documents
          </TabButton>
          <TabButton active={activeTab === 'timeline'} onClick={() => setActiveTab('timeline')}>
            Timeline
          </TabButton>
          <TabButton active={activeTab === 'insights'} onClick={() => setActiveTab('insights')}>
            AI Insights
          </TabButton>
        </div>
      </div>

      {/* Content */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Info */}
          <div className="lg:col-span-2 space-y-6">
            <div className="card">
              <h3 className="text-lg font-semibold text-white mb-4">Case Details</h3>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-slate-400">Case Type</p>
                  <p className="text-slate-200 capitalize">{caseData.case_type.replace('_', ' ')}</p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Status</p>
                  <p className="text-slate-200 capitalize">{caseData.status.replace('_', ' ')}</p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Priority</p>
                  <p className="text-slate-200 capitalize">{caseData.priority_level}</p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Opened Date</p>
                  <p className="text-slate-200">{new Date(caseData.open_date).toLocaleDateString()}</p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Court</p>
                  <p className="text-slate-200">{caseData.court_jurisdiction || 'Not assigned'}</p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Judge</p>
                  <p className="text-slate-200">{caseData.judge_name || 'Not assigned'}</p>
                </div>
              </div>
              {caseData.description && (
                <div className="mt-4 pt-4 border-t border-slate-700">
                  <p className="text-sm text-slate-400">Description</p>
                  <p className="text-slate-200 mt-1">{caseData.description}</p>
                </div>
              )}
            </div>

            {/* Financial */}
            <div className="card">
              <h3 className="text-lg font-semibold text-white mb-4">Financial Information</h3>
              <div className="grid grid-cols-3 gap-4">
                <div>
                  <p className="text-sm text-slate-400">Case Value</p>
                  <p className="text-xl font-semibold text-white">
                    ${caseData.financial_value?.toLocaleString() || '0'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Total Billed</p>
                  <p className="text-xl font-semibold text-white">
                    ${caseData.total_billed?.toLocaleString() || '0'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Total Paid</p>
                  <p className="text-xl font-semibold text-green-400">
                    ${caseData.total_paid?.toLocaleString() || '0'}
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Sidebar - AI Predictions */}
          <div className="space-y-6">
            {caseData.win_probability !== null && (
              <div className="card">
                <h3 className="text-lg font-semibold text-white mb-4">AI Predictions</h3>
                
                {/* Win Probability */}
                <div className="mb-6">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm text-slate-400">Win Probability</span>
                    <span className={`text-lg font-bold ${
                      caseData.win_probability > 70 ? 'text-green-400' :
                      caseData.win_probability > 40 ? 'text-amber-400' : 'text-red-400'
                    }`}>
                      {Math.round(caseData.win_probability)}%
                    </span>
                  </div>
                  <div className="h-3 bg-slate-700 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full transition-all ${
                        caseData.win_probability > 70 ? 'bg-green-500' :
                        caseData.win_probability > 40 ? 'bg-amber-500' : 'bg-red-500'
                      }`}
                      style={{ width: `${caseData.win_probability}%` }}
                    />
                  </div>
                </div>

                {/* Risk Score */}
                <div className="mb-6">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm text-slate-400">Risk Score</span>
                    <span className={`text-lg font-bold ${
                      caseData.risk_score < 40 ? 'text-green-400' :
                      caseData.risk_score < 70 ? 'text-amber-400' : 'text-red-400'
                    }`}>
                      {caseData.risk_score}/100
                    </span>
                  </div>
                  <div className="h-3 bg-slate-700 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full transition-all ${
                        caseData.risk_score < 40 ? 'bg-green-500' :
                        caseData.risk_score < 70 ? 'bg-amber-500' : 'bg-red-500'
                      }`}
                      style={{ width: `${caseData.risk_score}%` }}
                    />
                  </div>
                </div>

                {caseData.predicted_outcome && (
                  <div className="pt-4 border-t border-slate-700">
                    <p className="text-sm text-slate-400">Predicted Outcome</p>
                    <p className="text-slate-200 capitalize">{caseData.predicted_outcome.replace('_', ' ')}</p>
                  </div>
                )}

                {caseData.predicted_resolution_days && (
                  <div className="pt-4 border-t border-slate-700">
                    <p className="text-sm text-slate-400">Est. Resolution</p>
                    <p className="text-slate-200">{caseData.predicted_resolution_days} days</p>
                  </div>
                )}
              </div>
            )}

            {/* Opposing Party */}
            <div className="card">
              <h3 className="text-lg font-semibold text-white mb-4">Opposing Party</h3>
              <div className="space-y-3">
                <div>
                  <p className="text-sm text-slate-400">Name</p>
                  <p className="text-slate-200">{caseData.opposing_party_name || 'Not specified'}</p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Counsel</p>
                  <p className="text-slate-200">{caseData.opposing_counsel_name || 'Not specified'}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'documents' && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white">Documents</h3>
            <button className="btn-primary">Upload Document</button>
          </div>
          <p className="text-slate-400">Documents will be listed here...</p>
        </div>
      )}

      {activeTab === 'timeline' && (
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Case Timeline</h3>
          <div className="space-y-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="flex gap-4">
                <div className="flex flex-col items-center">
                  <div className="w-3 h-3 rounded-full bg-blue-500" />
                  <div className="w-0.5 h-full bg-slate-700" />
                </div>
                <div className="pb-6">
                  <p className="text-sm text-slate-500">{new Date().toLocaleDateString()}</p>
                  <p className="text-slate-200">Case event {i}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeTab === 'insights' && (
        <div className="space-y-6">
          {!caseData.win_probability && (
            <div className="card text-center py-12">
              <SparklesIcon className="w-12 h-12 text-slate-500 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">No AI Insights Yet</h3>
              <p className="text-slate-400 mb-4">Run AI analysis to generate insights for this case</p>
              <button
                onClick={() => analyzeMutation.mutate()}
                className="btn-primary"
              >
                Generate Insights
              </button>
            </div>
          )}
          
          {caseData.win_probability && (
            <>
              <div className="card">
                <h3 className="text-lg font-semibold text-white mb-4">Legal Strategy Recommendations</h3>
                <div className="space-y-3">
                  <div className="flex items-start gap-3 p-3 bg-slate-800/50 rounded-lg">
                    <CheckCircleIcon className="w-5 h-5 text-green-400 mt-0.5" />
                    <div>
                      <p className="text-slate-200">Focus on contract interpretation</p>
                      <p className="text-sm text-slate-400">The ambiguous language in Section 4.2 provides opportunity for favorable interpretation</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3 p-3 bg-slate-800/50 rounded-lg">
                    <ExclamationTriangleIcon className="w-5 h-5 text-amber-400 mt-0.5" />
                    <div>
                      <p className="text-slate-200">Prepare for discovery challenges</p>
                      <p className="text-sm text-slate-400">Opposing counsel has history of aggressive discovery tactics</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-3 p-3 bg-slate-800/50 rounded-lg">
                    <ClockIcon className="w-5 h-5 text-blue-400 mt-0.5" />
                    <div>
                      <p className="text-slate-200">Consider early settlement</p>
                      <p className="text-sm text-slate-400">70% probability of favorable settlement before trial</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="card">
                <h3 className="text-lg font-semibold text-white mb-4">Similar Precedents</h3>
                <div className="space-y-3">
                  {[1, 2, 3].map((i) => (
                    <div key={i} className="p-3 bg-slate-800/50 rounded-lg">
                      <div className="flex items-center justify-between">
                        <p className="text-slate-200 font-medium">Smith v. Corp Inc. (2023)</p>
                        <span className="text-sm text-green-400">94% match</span>
                      </div>
                      <p className="text-sm text-slate-400 mt-1">Similar contract dispute with favorable outcome</p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default CaseDetail;
