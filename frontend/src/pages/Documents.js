import React, { useState, useCallback } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useDropzone } from 'react-dropzone';
import { 
  DocumentTextIcon,
  MagnifyingGlassIcon,
  CloudArrowUpIcon,
  FileIcon,
  CheckCircleIcon,
  ClockIcon,
  ExclamationCircleIcon,
  FunnelIcon
} from '@heroicons/react/24/outline';
import api from '../services/api';

const documentTypeColors = {
  contract: 'bg-purple-500',
  pleading: 'bg-blue-500',
  brief: 'bg-green-500',
  motion: 'bg-amber-500',
  evidence: 'bg-red-500',
  discovery: 'bg-cyan-500',
  correspondence: 'bg-slate-500',
  memo: 'bg-indigo-500',
  other: 'bg-slate-600',
};

const DocumentUploadModal = ({ isOpen, onClose, caseId }) => {
  const [uploading, setUploading] = useState(false);

  const onDrop = useCallback(async (acceptedFiles) => {
    if (!caseId) return;
    
    setUploading(true);
    
    for (const file of acceptedFiles) {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('case_id', caseId);
      formData.append('doc_type', 'other');
      
      try {
        await api.post('/documents/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
      } catch (error) {
        console.error('Upload failed:', error);
      }
    }
    
    setUploading(false);
    onClose();
  }, [caseId, onClose]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop });

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/80">
      <div className="card w-full max-w-lg">
        <h3 className="text-lg font-semibold text-white mb-4">Upload Documents</h3>
        
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
            isDragActive ? 'border-blue-500 bg-blue-500/10' : 'border-slate-600 hover:border-slate-500'
          }`}
        >
          <input {...getInputProps()} />
          <CloudArrowUpIcon className="w-12 h-12 text-slate-400 mx-auto mb-4" />
          {isDragActive ? (
            <p className="text-blue-400">Drop files here...</p>
          ) : (
            <>
              <p className="text-slate-300">Drag & drop files here, or click to select</p>
              <p className="text-sm text-slate-500 mt-1">PDF, Word, images up to 100MB</p>
            </>
          )}
        </div>

        {uploading && (
          <div className="mt-4 flex items-center justify-center gap-2 text-slate-400">
            <div className="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
            Uploading...
          </div>
        )}

        <div className="mt-6 flex justify-end gap-3">
          <button onClick={onClose} className="btn-secondary">Cancel</button>
        </div>
      </div>
    </div>
  );
};

const Documents = () => {
  const [search, setSearch] = useState('');
  const [docType, setDocType] = useState('');
  const [uploadModalOpen, setUploadModalOpen] = useState(false);

  const { data: documents, isLoading } = useQuery({
    queryKey: ['documents', { search, docType }],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (docType) params.append('doc_type', docType);
      
      const response = await api.get(`/documents?${params}`);
      return response.data;
    },
  });

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="w-5 h-5 text-green-500" />;
      case 'processing':
        return <ClockIcon className="w-5 h-5 text-amber-500" />;
      case 'failed':
        return <ExclamationCircleIcon className="w-5 h-5 text-red-500" />;
      default:
        return <ClockIcon className="w-5 h-5 text-slate-500" />;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Documents</h1>
          <p className="text-slate-400 mt-1">Manage case documents and files</p>
        </div>
        <button 
          onClick={() => setUploadModalOpen(true)}
          className="btn-primary flex items-center gap-2"
        >
          <CloudArrowUpIcon className="w-5 h-5" />
          Upload
        </button>
      </div>

      {/* Search & Filter */}
      <div className="card">
        <div className="flex flex-wrap gap-4">
          <div className="relative flex-1 min-w-[200px]">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
            <input
              type="text"
              placeholder="Search documents..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="input w-full pl-10"
            />
          </div>
          <select
            value={docType}
            onChange={(e) => setDocType(e.target.value)}
            className="input"
          >
            <option value="">All Types</option>
            <option value="contract">Contract</option>
            <option value="pleading">Pleading</option>
            <option value="brief">Brief</option>
            <option value="motion">Motion</option>
            <option value="evidence">Evidence</option>
            <option value="discovery">Discovery</option>
          </select>
          <button className="btn-secondary flex items-center gap-2">
            <FunnelIcon className="w-5 h-5" />
            Semantic Search
          </button>
        </div>
      </div>

      {/* Documents Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {isLoading ? (
          <div className="col-span-full flex items-center justify-center h-64">
            <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : documents?.length === 0 ? (
          <div className="col-span-full text-center py-12 text-slate-400">
            No documents found
          </div>
        ) : (
          documents?.map((doc) => (
            <div key={doc.id} className="card hover:border-slate-600 transition-colors group">
              <div className="flex items-start justify-between mb-3">
                <div className={`p-2 rounded-lg ${documentTypeColors[doc.doc_type] || 'bg-slate-600'} bg-opacity-20`}>
                  <DocumentTextIcon className="w-6 h-6 text-white" />
                </div>
                {getStatusIcon(doc.processing_status)}
              </div>
              
              <h3 className="font-medium text-white truncate" title={doc.original_filename}>
                {doc.original_filename}
              </h3>
              <p className="text-sm text-slate-400 capitalize">{doc.doc_type}</p>
              
              <div className="mt-4 flex items-center justify-between text-xs text-slate-500">
                <span>{(doc.file_size / 1024 / 1024).toFixed(2)} MB</span>
                <span>{new Date(doc.upload_date).toLocaleDateString()}</span>
              </div>

              <div className="mt-4 pt-4 border-t border-slate-700 opacity-0 group-hover:opacity-100 transition-opacity">
                <button className="text-sm text-blue-400 hover:text-blue-300">
                  View Document
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      <DocumentUploadModal 
        isOpen={uploadModalOpen} 
        onClose={() => setUploadModalOpen(false)}
        caseId={1} // Would be dynamic in real app
      />
    </div>
  );
};

export default Documents;
