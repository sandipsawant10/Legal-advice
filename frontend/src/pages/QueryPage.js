import React, { useState, useEffect, useCallback } from 'react';
import { Send, FileText, MessageSquare, CheckCircle, XCircle, Info, AlertCircle } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import FixedButton from '../components/ui/FixedButton';
import { useToast, ToastContainer } from '../components/ui/Toast';
import { makeAuthenticatedRequest } from '../lib/auth';
import { API_ENDPOINTS } from '../config/api';

const QueryPage = () => {
  const { toasts, removeToast, showSuccess, showError } = useToast();
  const [documents, setDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState('');
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const fetchDocuments = useCallback(async () => {
    try {
      // Backend extracts user_id from Firebase token, no need to pass as parameter
      const response = await makeAuthenticatedRequest(API_ENDPOINTS.DOCUMENTS);

      // Handle different response structures
      let documentsArray = [];
      if (response && response.data && response.data.documents) {
        documentsArray = response.data.documents;
      } else if (response && Array.isArray(response.documents)) {
        documentsArray = response.documents;
      } else if (response && Array.isArray(response)) {
        documentsArray = response;
      }

      if (Array.isArray(documentsArray) && documentsArray.length > 0) {
        const formattedDocs = documentsArray.map(doc => ({
          name: doc.filename || doc.doc_name,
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
        return <CheckCircle className="h-6 w-6 text-green-400" />;
      case 'rejected':
        return <XCircle className="h-6 w-6 text-red-400" />;
      case 'information':
        return <Info className="h-6 w-6 text-blue-400" />;
      default:
        return <AlertCircle className="h-6 w-6 text-yellow-400" />;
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
    <>
      <FixedButton 
        isOpen={isMenuOpen}
        onClick={() => setIsMenuOpen(!isMenuOpen)}
      />
      <Layout>
      <div className="max-w-4xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Ask a Question</h1>
          <p className="text-white/70">
            Get instant answers about your insurance policies using AI
          </p>
        </div>

        {/* Query Form */}
        <Card className="mb-8">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-white/90 mb-2">
                Select Document
              </label>
              <select
                value={selectedDocument}
                onChange={(e) => setSelectedDocument(e.target.value)}
                className="w-full px-4 py-3 rounded-lg bg-white/10 border border-white/20 text-white backdrop-blur-sm focus:outline-none focus:ring-2 focus:ring-white/30 focus:border-white/40"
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
                placeholder="Ask about coverage, claims, premiums, or any other policy details..."
                rows={4}
                className="w-full px-4 py-3 rounded-lg bg-white/10 border border-white/20 text-white placeholder-white/50 backdrop-blur-sm focus:outline-none focus:ring-2 focus:ring-white/30 focus:border-white/40 resize-none"
                required
              />
            </div>

            {error && (
              <div className="flex items-center space-x-2 text-red-300 bg-red-500/10 border border-red-400/20 rounded-lg p-3">
                <AlertCircle size={16} />
                <span className="text-sm">{error}</span>
              </div>
            )}

            <Button
              type="submit"
              disabled={loading || !query.trim() || !selectedDocument}
              loading={loading}
              className="w-full"
            >
              <Send size={16} className="mr-2" />
              {loading ? 'Processing...' : 'Ask Question'}
            </Button>
          </form>
        </Card>

        {/* Query Result */}
        {result && (
          <Card>
            <div className="space-y-6">
              {/* Decision Header */}
              <div className="flex items-center space-x-4">
                {getDecisionIcon(result.decision)}
                <div>
                  <h3 className="text-xl font-semibold text-white">Query Result</h3>
                  <Badge variant={getDecisionColor(result.decision)} className="mt-1">
                    {result.decision.charAt(0).toUpperCase() + result.decision.slice(1)}
                  </Badge>
                </div>
              </div>

              {/* Amount Display */}
              {result.amount > 0 && (
                <div className="bg-white/5 rounded-lg p-4">
                  <h4 className="font-medium text-white mb-2">Amount Information</h4>
                  <p className="text-2xl font-bold text-green-400">
                    ₹{result.amount.toLocaleString()}
                  </p>
                </div>
              )}

              {/* Justifications */}
              {result.justifications && result.justifications.length > 0 && (
                <div>
                  <h4 className="font-medium text-white mb-3">Explanation</h4>
                  <div className="space-y-2">
                    {result.justifications.map((justification, index) => (
                      <div key={index} className="bg-white/5 rounded-lg p-3">
                        <p className="text-white/90">{justification}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Extracted Entities */}
              {result.extracted_entities && Object.keys(result.extracted_entities).length > 0 && (
                <div>
                  <h4 className="font-medium text-white mb-3">Key Terms Identified</h4>
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(result.extracted_entities).map(([entity, type], index) => (
                      <Badge key={index} variant="info">
                        {entity} ({type})
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              {/* Query Intent */}
              {result.query_intent && result.query_intent.length > 0 && (
                <div>
                  <h4 className="font-medium text-white mb-3">Query Keywords</h4>
                  <div className="flex flex-wrap gap-2">
                    {result.query_intent.map((intent, index) => (
                      <Badge key={index} variant="default">
                        {intent}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              {/* References */}
              {result.references && result.references.length > 0 && (
                <div>
                  <h4 className="font-medium text-white mb-3">Document References</h4>
                  <div className="space-y-3">
                    {result.references.map((ref, index) => (
                      <div key={index} className="bg-white/5 rounded-lg p-4">
                        <div className="flex items-start space-x-3">
                          <FileText className="h-5 w-5 text-blue-400 mt-0.5 flex-shrink-0" />
                          <div className="flex-1">
                            <p className="text-white/90 text-sm mb-2">{ref.text}</p>
                            <div className="flex items-center justify-between">
                              <span className="text-white/60 text-xs">
                                Section: {ref.section_id}
                              </span>
                              <Badge variant="info" className="text-xs">
                                Relevance: {ref.relevance?.toFixed(1)}
                              </Badge>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </Card>
        )}

        {/* Sample Questions */}
        <Card className="mt-8">
          <h3 className="text-lg font-semibold text-white mb-4">Sample Questions</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              "What is covered under my vehicle insurance?",
              "How do I file a claim for accident damage?",
              "What is the premium amount for my policy?",
              "Are medical expenses covered?",
              "What documents are needed for claims?",
              "What is the claim settlement process?"
            ].map((question, index) => (
              <button
                key={index}
                onClick={() => setQuery(question)}
                className="text-left p-3 rounded-lg bg-white/5 hover:bg-white/10 transition-colors text-white/80 hover:text-white text-sm"
              >
                <MessageSquare size={14} className="inline mr-2" />
                {question}
              </button>
            ))}
          </div>
        </Card>
      </div>
      <ToastContainer toasts={toasts} removeToast={removeToast} />
      </Layout>
    </>
  );
};

export default QueryPage;