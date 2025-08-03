import React, { useState, useEffect, useCallback } from 'react';
import { Send, FileText, CheckCircle, XCircle, Info, AlertCircle } from 'lucide-react';
import Card from './ui/Card';
import Button from './ui/Button';
import Badge from './ui/Badge';
import { useToast } from './ui/Toast';
import { makeAuthenticatedRequest } from '../lib/auth';
import { API_ENDPOINTS } from '../config/api';

const QuerySection = ({ compact = false }) => {
  const { showSuccess, showError } = useToast();
  const [documents, setDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState('');
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const fetchDocuments = useCallback(async () => {
    try {
      const user = JSON.parse(localStorage.getItem('user') || '{}');
      
      if (!user.uid) {
        setDocuments([]);
        return;
      }

      const response = await makeAuthenticatedRequest(`${API_ENDPOINTS.DOCUMENTS}?user_id=${user.uid}`);

      if (response.data && response.data.documents) {
        const formattedDocs = response.data.documents.map(doc => ({
          name: doc.doc_name,
          sections: doc.sections ? doc.sections.length : 0
        }));
        setDocuments(formattedDocs);
      } else {
        setDocuments([]);
      }
    } catch (error) {
      console.error('Error fetching documents:', error);
      setDocuments([]);
      showError('Failed to load documents. Please try again.');
    }
  }, [showError]);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim() || !selectedDocument) {
      const errorMsg = 'Please enter a query and select a document';
      setError(errorMsg);
      showError(errorMsg);
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await makeAuthenticatedRequest(
        API_ENDPOINTS.PROCESS_QUERY,
        {
          method: 'POST',
          body: JSON.stringify({
            query: query.trim(),
            doc_name: selectedDocument
          })
        }
      );

      setResult(response.data);
      showSuccess('Query processed successfully!');
    } catch (err) {
      const errorMsg = err.message || 'Query processing failed';
      setError(errorMsg);
      showError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const getDecisionIcon = (decision) => {
    switch (decision) {
      case 'approved':
        return <CheckCircle className="h-5 w-5 text-green-400" />;
      case 'rejected':
        return <XCircle className="h-5 w-5 text-red-400" />;
      case 'information':
        return <Info className="h-5 w-5 text-blue-400" />;
      default:
        return <AlertCircle className="h-5 w-5 text-yellow-400" />;
    }
  };

  const getDecisionColor = (decision) => {
    switch (decision) {
      case 'approved':
        return 'success';
      case 'rejected':
        return 'danger';
      case 'information':
        return 'info';
      default:
        return 'warning';
    }
  };

  return (
    <div className="space-y-6">
      {/* Query Form */}
      <Card className="bg-black/50 backdrop-blur-md border-white/40 shadow-2xl">
        <div className="mb-4">
          <h3 className="text-lg font-semibold text-white drop-shadow-2xl" style={{textShadow: '2px 2px 4px rgba(0,0,0,0.8)'}}>
            Quick Query
          </h3>
          <p className="text-white/70 text-sm mt-1">Ask questions about your insurance documents</p>
        </div>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-white/90 mb-2">
              Select Document
            </label>
            <select
              value={selectedDocument}
              onChange={(e) => setSelectedDocument(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/20 text-white backdrop-blur-sm focus:outline-none focus:ring-2 focus:ring-white/30 focus:border-white/40 text-sm"
              required
            >
              <option value="">Choose a document...</option>
              {documents.map((doc, index) => (
                <option key={index} value={doc.name} className="bg-gray-800">
                  {doc.name} ({doc.sections} sections)
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-white/90 mb-2">
              Your Question
            </label>
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask about coverage, claims, premiums..."
              rows={compact ? 2 : 3}
              className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/20 text-white placeholder-white/50 backdrop-blur-sm focus:outline-none focus:ring-2 focus:ring-white/30 focus:border-white/40 resize-none text-sm"
              required
            />
          </div>

          {error && (
            <div className="flex items-center space-x-2 text-red-300 bg-red-500/10 border border-red-400/20 rounded-lg p-2">
              <AlertCircle size={14} />
              <span className="text-xs">{error}</span>
            </div>
          )}

          <Button
            type="submit"
            disabled={loading || !query.trim() || !selectedDocument}
            loading={loading}
            className="w-full"
            size="sm"
          >
            <Send size={14} className="mr-2" />
            {loading ? 'Processing...' : 'Ask Question'}
          </Button>
        </form>
      </Card>

      {/* Query Result */}
      {result && (
        <Card className="bg-black/50 backdrop-blur-md border-white/40 shadow-2xl">
          <div className="space-y-4">
            {/* Decision Header */}
            <div className="flex items-center space-x-3">
              {getDecisionIcon(result.decision)}
              <div>
                <h4 className="font-semibold text-white">Query Result</h4>
                <Badge variant={getDecisionColor(result.decision)} className="mt-1 text-xs">
                  {result.decision.charAt(0).toUpperCase() + result.decision.slice(1)}
                </Badge>
              </div>
            </div>

            {/* Amount Display */}
            {result.amount > 0 && (
              <div className="bg-white/5 rounded-lg p-3">
                <h5 className="font-medium text-white mb-1 text-sm">Amount Information</h5>
                <p className="text-xl font-bold text-green-400">
                  ₹{result.amount.toLocaleString()}
                </p>
              </div>
            )}

            {/* Response */}
            <div className="bg-white/5 rounded-lg p-3">
              <h5 className="font-medium text-white mb-2 text-sm">Response</h5>
              <p className="text-white/90 text-sm leading-relaxed">
                {result.response}
              </p>
            </div>

            {/* Relevant Sections */}
            {result.relevant_sections && result.relevant_sections.length > 0 && (
              <div className="bg-white/5 rounded-lg p-3">
                <h5 className="font-medium text-white mb-2 text-sm flex items-center">
                  <FileText size={14} className="mr-1" />
                  Relevant Sections
                </h5>
                <div className="space-y-2">
                  {result.relevant_sections.slice(0, compact ? 2 : 3).map((section, index) => (
                    <div key={index} className="text-xs text-white/80 bg-white/5 rounded p-2">
                      <p className="font-medium mb-1">Section {section.section_number}</p>
                      <p className="line-clamp-2">{section.content}</p>
                    </div>
                  ))}
                  {result.relevant_sections.length > (compact ? 2 : 3) && (
                    <p className="text-xs text-white/60">
                      +{result.relevant_sections.length - (compact ? 2 : 3)} more sections
                    </p>
                  )}
                </div>
              </div>
            )}
          </div>
        </Card>
      )}
    </div>
  );
};

export default QuerySection;