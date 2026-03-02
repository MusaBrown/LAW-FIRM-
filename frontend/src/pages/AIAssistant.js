import React, { useState, useRef, useEffect } from 'react';
import { useMutation } from '@tanstack/react-query';
import { 
  PaperAirplaneIcon,
  SparklesIcon,
  DocumentTextIcon,
  ScaleIcon,
  ClockIcon,
  UserIcon,
  BotIcon
} from '@heroicons/react/24/outline';
import { toast } from 'react-hot-toast';
import api from '../services/api';

const Message = ({ message }) => {
  const isUser = message.role === 'user';
  
  return (
    <div className={`flex gap-4 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser ? 'bg-blue-500' : 'bg-purple-500'
      }`}>
        {isUser ? (
          <UserIcon className="w-5 h-5 text-white" />
        ) : (
          <BotIcon className="w-5 h-5 text-white" />
        )}
      </div>
      <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${
        isUser 
          ? 'bg-blue-600 text-white' 
          : 'bg-slate-800 text-slate-200 border border-slate-700'
      }`}>
        <p className="whitespace-pre-wrap">{message.content}</p>
        {message.sources && (
          <div className="mt-2 pt-2 border-t border-slate-700/50">
            <p className="text-xs text-slate-400">Sources: {message.sources.join(', ')}</p>
          </div>
        )}
      </div>
    </div>
  );
};

const SuggestionButton = ({ icon: Icon, title, description, onClick }) => (
  <button
    onClick={onClick}
    className="flex items-start gap-3 p-4 bg-slate-800/50 hover:bg-slate-800 border border-slate-700 hover:border-slate-600 rounded-xl transition-all text-left"
  >
    <div className="p-2 bg-blue-500/10 rounded-lg">
      <Icon className="w-5 h-5 text-blue-400" />
    </div>
    <div>
      <h4 className="font-medium text-slate-200">{title}</h4>
      <p className="text-sm text-slate-400 mt-1">{description}</p>
    </div>
  </button>
);

const AIAssistant = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [selectedCase, setSelectedCase] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const chatMutation = useMutation({
    mutationFn: async (query) => {
      const response = await api.post('/ai/chat', {
        query,
        case_id: selectedCase,
      });
      return response.data;
    },
    onSuccess: (data) => {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response.response,
        sources: data.response.sources
      }]);
    },
    onError: () => {
      toast.error('Failed to get response');
    },
  });

  const handleSend = () => {
    if (!input.trim()) return;
    
    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    chatMutation.mutate(input);
    setInput('');
  };

  const handleSuggestion = (text) => {
    setInput(text);
  };

  return (
    <div className="h-[calc(100vh-8rem)] flex flex-col">
      <div className="mb-4">
        <h1 className="text-2xl font-bold text-white">AI Legal Assistant</h1>
        <p className="text-slate-400 mt-1">Get AI-powered legal research and document assistance</p>
      </div>

      {messages.length === 0 ? (
        <div className="flex-1 flex flex-col items-center justify-center">
          <div className="w-16 h-16 bg-blue-500/10 rounded-2xl flex items-center justify-center mb-6">
            <SparklesIcon className="w-8 h-8 text-blue-500" />
          </div>
          <h2 className="text-xl font-semibold text-white mb-2">How can I help you today?</h2>
          <p className="text-slate-400 mb-8 text-center max-w-md">
            I can help with legal research, document drafting, case analysis, and more.
            Select a case for context-aware assistance.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 w-full max-w-2xl">
            <SuggestionButton
              icon={DocumentTextIcon}
              title="Draft a Motion"
              description="Generate a motion for summary judgment or other filings"
              onClick={() => handleSuggestion("Draft a motion for summary judgment")}
            />
            <SuggestionButton
              icon={ScaleIcon}
              title="Legal Research"
              description="Find relevant case law and precedents"
              onClick={() => handleSuggestion("What are the key precedents for breach of contract?")}
            />
            <SuggestionButton
              icon={ClockIcon}
              title="Calculate Deadlines"
              description="Calculate statutory deadlines and filing dates"
              onClick={() => handleSuggestion("Calculate discovery deadlines for a civil case")}
            />
            <SuggestionButton
              icon={SparklesIcon}
              title="Analyze Strategy"
              description="Get strategic recommendations for your case"
              onClick={() => handleSuggestion("Analyze case strategy and recommend next steps")}
            />
          </div>
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto space-y-6 mb-4 pr-2">
          {messages.map((message, index) => (
            <Message key={index} message={message} />
          ))}
          {chatMutation.isLoading && (
            <div className="flex items-center gap-2 text-slate-400">
              <div className="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
              Thinking...
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      )}

      {/* Input Area */}
      <div className="card mt-auto">
        <div className="flex items-center gap-4">
          <select 
            className="input w-40"
            value={selectedCase || ''}
            onChange={(e) => setSelectedCase(e.target.value ? parseInt(e.target.value) : null)}
          >
            <option value="">All Cases</option>
            <option value="1">Smith v. Jones</option>
            <option value="2">Corp v. LLC</option>
          </select>
          <div className="flex-1 relative">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSend()}
              placeholder="Ask anything about your cases, legal research, or document drafting..."
              className="input w-full pr-12"
            />
            <button
              onClick={handleSend}
              disabled={chatMutation.isLoading || !input.trim()}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-2 text-blue-400 hover:text-blue-300 disabled:opacity-50"
            >
              <PaperAirplaneIcon className="w-5 h-5" />
            </button>
          </div>
        </div>
        <p className="text-xs text-slate-500 mt-2">
          AI-generated content should be reviewed by a licensed attorney before use.
        </p>
      </div>
    </div>
  );
};

export default AIAssistant;
