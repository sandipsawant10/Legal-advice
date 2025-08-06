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
      console.log('🔍 QUERY PAGE - Fetching documents...');
      // Backend extracts user_id from Firebase token, no need to pass as parameter
      const response = await makeAuthenticatedRequest(API_ENDPOINTS.DOCUMENTS);
      console.log('🔍 QUERY PAGE - Raw response:', response);

      // Handle different response structures - matching DocumentsPage logic
      let documentsArray = [];
      if (response && response.data && response.data.data && response.data.data.documents) {
        documentsArray = response.data.data.documents;
        console.log('🔍 QUERY PAGE - Found documents in response.data.data.documents:', documentsArray.length);
      } else if (response && response.data && response.data.documents) {
        documentsArray = response.data.documents;
        console.log('🔍 QUERY PAGE - Found documents in response.data.documents:', documentsArray.length);
      } else if (response && Array.isArray(response.documents)) {
        documentsArray = response.documents;
        console.log('🔍 QUERY PAGE - Found documents in response.documents:', documentsArray.length);
      } else if (response && Array.isArray(response)) {
        documentsArray = response;
        console.log('🔍 QUERY PAGE - Found documents in response array:', documentsArray.length);
      } else {
        console.log('🔍 QUERY PAGE - No documents found in response structure');
        console.log('🔍 QUERY PAGE - Response structure:', Object.keys(response || {}));
        if (response && response.data) {
          console.log('🔍 QUERY PAGE - Response.data structure:', Object.keys(response.data || {}));
          if (response.data.data) {
            console.log('🔍 QUERY PAGE - Response.data.data structure:', Object.keys(response.data.data || {}));
          }
        }
      }

      if (Array.isArray(documentsArray) && documentsArray.length > 0) {
        console.log('🔍 QUERY PAGE - Processing documents:', documentsArray);
        const formattedDocs = documentsArray.map(doc => {
          console.log('🔍 QUERY PAGE - Processing doc:', doc);
          return {
            name: doc.filename || doc.doc_name,
            sections: doc.sections ? doc.sections.length : 0
          };
        });
        console.log('🔍 QUERY PAGE - Formatted docs:', formattedDocs);
        setDocuments(formattedDocs);
      } else {
        console.log('🔍 QUERY PAGE - Setting empty documents array');
        setDocuments([]);
      }
    } catch (error) {
      console.error('🔍 QUERY PAGE - Error fetching documents:', error);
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

      console.log('🔍 QUERY PAGE - Query response:', response);
      
      // Handle the response structure similar to how we handle documents
      let resultData = null;
      if (response && response.data && response.data.data) {
        resultData = response.data.data;
      } else if (response && response.data) {
        resultData = response.data;
      } else if (response) {
        resultData = response;
      }

      console.log('🔍 QUERY PAGE - Processed result data:', resultData);
      
      if (resultData) {
        setResult(resultData);
        showSuccess('Query processed successfully!');
      } else {
        throw new Error('Invalid response structure');
      }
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
      case 'requires_review':
        return <AlertCircle className="h-6 w-6 text-yellow-400" />;
      case 'insufficient_information':
        return <AlertCircle className="h-6 w-6 text-orange-400" />;
      default:
        return <AlertCircle className="h-6 w-6 text-gray-400" />;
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
      case 'requires_review':
        return 'warning';
      case 'insufficient_information':
        return 'warning';
      default:
        return 'default';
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
          <h1 className="text-3xl font-bold text-white mb-2">AI Insurance Assistant</h1>
          <p className="text-white/70">
            Ask complex questions in natural language - our AI analyzes your policies with advanced reasoning
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            <Badge variant="info" className="text-xs">
              🧠 LLM-Powered Analysis
            </Badge>
            <Badge variant="info" className="text-xs">
              🔍 Semantic Document Search
            </Badge>
            <Badge variant="info" className="text-xs">
              📊 Confidence Scoring
            </Badge>
          </div>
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
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  {getDecisionIcon(result.decision)}
                  <div>
                    <h3 className="text-xl font-semibold text-white">AI Analysis Result</h3>
                    <Badge variant={getDecisionColor(result.decision)} className="mt-1">
                      {result.decision ? result.decision.charAt(0).toUpperCase() + result.decision.slice(1).replace('_', ' ') : 'Unknown'}
                    </Badge>
                  </div>
                </div>
                {result.confidence && (
                  <div className="text-right">
                    <p className="text-white/60 text-sm">AI Confidence</p>
                    <p className="text-lg font-semibold text-white">
                      {(result.confidence * 100).toFixed(0)}%
                    </p>
                  </div>
                )}
              </div>

              {/* Amount Display */}
              {result.amount && result.amount > 0 && (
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
                  <h4 className="font-medium text-white mb-3">Analysis & Explanation</h4>
                  <div className="space-y-2">
                    {result.justifications.map((justification, index) => (
                      <div key={index} className="bg-white/5 rounded-lg p-3">
                        <p className="text-white/90">{justification}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Reasoning Steps */}
              {result.reasoning_steps && result.reasoning_steps.length > 0 && (
                <div>
                  <h4 className="font-medium text-white mb-3">AI Reasoning Process</h4>
                  <div className="space-y-2">
                    {result.reasoning_steps.map((step, index) => (
                      <div key={index} className="flex items-start space-x-3 bg-white/5 rounded-lg p-3">
                        <div className="flex-shrink-0 w-6 h-6 bg-blue-500/20 rounded-full flex items-center justify-center">
                          <span className="text-xs text-blue-300">{index + 1}</span>
                        </div>
                        <p className="text-white/80 text-sm">{step}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Extracted Entities */}
              {result.extracted_entities && Object.keys(result.extracted_entities).length > 0 && (
                <div>
                  <h4 className="font-medium text-white mb-3">Key Information Identified</h4>
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(result.extracted_entities).map(([key, value], index) => (
                      <Badge key={index} variant="info">
                        {key.replace('_', ' ')}: {Array.isArray(value) ? value.join(', ') : value}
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

              {/* Processing Summary */}
              {result.processing_summary && (
                <div className="border-t border-white/10 pt-6">
                  <h4 className="font-medium text-white mb-3">AI Processing Summary</h4>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="text-center">
                      <p className="text-lg font-semibold text-white">
                        {result.processing_summary.entities_found || 0}
                      </p>
                      <p className="text-white/60 text-xs">Entities Found</p>
                    </div>
                    <div className="text-center">
                      <p className="text-lg font-semibold text-white">
                        {result.processing_summary.relevant_sections || 0}
                      </p>
                      <p className="text-white/60 text-xs">Relevant Sections</p>
                    </div>
                    <div className="text-center">
                      <p className="text-lg font-semibold text-white">
                        {((result.processing_summary.decision_confidence || 0) * 100).toFixed(0)}%
                      </p>
                      <p className="text-white/60 text-xs">AI Confidence</p>
                    </div>
                    <div className="text-center">
                      <p className="text-lg font-semibold text-white">
                        {result.processing_summary.query_type || result.processing_summary.analysis_type || 'Standard'}
                      </p>
                      <p className="text-white/60 text-xs">Query Type</p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </Card>
        )}

        {/* Comprehensive Sample Questions */}
        <Card className="mt-8">
          <h3 className="text-lg font-semibold text-white mb-4">Comprehensive Query Examples</h3>
          <p className="text-white/60 text-sm mb-6">
            Our AI can handle ANY insurance question with precise, PDF-sourced answers. Try these categories:
          </p>
          
          {/* Policy Information Questions */}
          <div className="mb-6">
            <h4 className="text-white font-medium mb-3 flex items-center">
              <Info size={16} className="mr-2 text-blue-400" />
              📋 Policy Information & Features
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[
                "What is covered under my policy?",
                "What are the exclusions in my policy?",
                "What is the sum insured amount?",
                "What are the policy terms and conditions?",
                "What is the waiting period for pre-existing diseases?",
                "What are the room rent limits?",
                "What is co-payment or deductible?",
                "What are the policy benefits and features?"
              ].map((question, index) => (
                <button
                  key={index}
                  onClick={() => setQuery(question)}
                  className="text-left p-3 rounded-lg bg-blue-500/10 hover:bg-blue-500/20 transition-colors text-white/80 hover:text-white text-sm border border-blue-500/20"
                >
                  <Info size={12} className="inline mr-2 text-blue-400" />
                  {question}
                </button>
              ))}
            </div>
          </div>

          {/* Claim Process Questions */}
          <div className="mb-6">
            <h4 className="text-white font-medium mb-3 flex items-center">
              <FileText size={16} className="mr-2 text-green-400" />
              � Claim Process & Procedures
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[
                "How to file a claim?",
                "What is the claim settlement process?",
                "What documents are required for claims?",
                "How to get cashless treatment?",
                "What is the reimbursement process?",
                "How to get pre-authorization?",
                "What is the claim settlement time?",
                "How to track claim status?"
              ].map((question, index) => (
                <button
                  key={index}
                  onClick={() => setQuery(question)}
                  className="text-left p-3 rounded-lg bg-green-500/10 hover:bg-green-500/20 transition-colors text-white/80 hover:text-white text-sm border border-green-500/20"
                >
                  <FileText size={12} className="inline mr-2 text-green-400" />
                  {question}
                </button>
              ))}
            </div>
          </div>

          {/* Network & Providers */}
          <div className="mb-6">
            <h4 className="text-white font-medium mb-3 flex items-center">
              <MessageSquare size={16} className="mr-2 text-purple-400" />
              🏥 Network Hospitals & Providers
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[
                "Which are the network hospitals?",
                "How to find empaneled hospitals?",
                "Can I get treatment at non-network hospitals?",
                "What is cashless facility?",
                "How to check hospital tie-ups?",
                "What are preferred provider networks?",
                "How to get hospital authorization?",
                "What are network hospital benefits?"
              ].map((question, index) => (
                <button
                  key={index}
                  onClick={() => setQuery(question)}
                  className="text-left p-3 rounded-lg bg-purple-500/10 hover:bg-purple-500/20 transition-colors text-white/80 hover:text-white text-sm border border-purple-500/20"
                >
                  <MessageSquare size={12} className="inline mr-2 text-purple-400" />
                  {question}
                </button>
              ))}
            </div>
          </div>

          {/* Coverage Decision Examples */}
          <div className="mb-6">
            <h4 className="text-white font-medium mb-3 flex items-center">
              <CheckCircle size={16} className="mr-2 text-orange-400" />
              🩺 Coverage Decision Scenarios
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[
                "46-year-old male, knee surgery in Pune, 3-month-old policy",
                "Emergency heart surgery for 35-year-old woman in Mumbai",
                "Diabetes treatment for 60-year-old with 2-year policy",
                "Accident injury treatment for 25-year-old student",
                "Maternity benefits for 28-year-old with 1-year policy",
                "Cancer treatment for 55-year-old with 5-year policy",
                "Eye surgery for 40-year-old in Chennai",
                "Dental treatment for 30-year-old in Delhi"
              ].map((question, index) => (
                <button
                  key={index}
                  onClick={() => setQuery(question)}
                  className="text-left p-3 rounded-lg bg-orange-500/10 hover:bg-orange-500/20 transition-colors text-white/80 hover:text-white text-sm border border-orange-500/20"
                >
                  <CheckCircle size={12} className="inline mr-2 text-orange-400" />
                  {question}
                </button>
              ))}
            </div>
          </div>

          {/* Premium & Payment Questions */}
          <div className="mb-6">
            <h4 className="text-white font-medium mb-3 flex items-center">
              <AlertCircle size={16} className="mr-2 text-yellow-400" />
              💰 Premium & Payment Queries
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[
                "What is my premium amount?",
                "How to pay premium?",
                "What are payment options?",
                "What happens if I miss premium payment?",
                "How to renew my policy?",
                "What is grace period for premium payment?",
                "Can I pay premium in installments?",
                "What are the premium due dates?"
              ].map((question, index) => (
                <button
                  key={index}
                  onClick={() => setQuery(question)}
                  className="text-left p-3 rounded-lg bg-yellow-500/10 hover:bg-yellow-500/20 transition-colors text-white/80 hover:text-white text-sm border border-yellow-500/20"
                >
                  <AlertCircle size={12} className="inline mr-2 text-yellow-400" />
                  {question}
                </button>
              ))}
            </div>
          </div>

          {/* Contact & Support */}
          <div>
            <h4 className="text-white font-medium mb-3 flex items-center">
              <XCircle size={16} className="mr-2 text-red-400" />
              📞 Contact & Support Information
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[
                "What is customer service contact number?",
                "How to contact insurance company?",
                "What is the complaint procedure?",
                "How to escalate grievances?",
                "What are the branch addresses?",
                "How to get policy documents?",
                "What is the email ID for claims?",
                "How to change policy details?"
              ].map((question, index) => (
                <button
                  key={index}
                  onClick={() => setQuery(question)}
                  className="text-left p-3 rounded-lg bg-red-500/10 hover:bg-red-500/20 transition-colors text-white/80 hover:text-white text-sm border border-red-500/20"
                >
                  <XCircle size={12} className="inline mr-2 text-red-400" />
                  {question}
                </button>
              ))}
            </div>
          </div>

          <div className="mt-6 p-4 bg-white/5 rounded-lg border border-white/10">
            <h5 className="text-white font-medium mb-2">🎯 Pro Tips for Best Results:</h5>
            <ul className="text-white/70 text-sm space-y-1">
              <li>• Be specific with medical conditions, procedures, or treatments</li>
              <li>• Include age, location, and policy duration for coverage decisions</li>
              <li>• Ask about specific sections like "waiting periods" or "exclusions"</li>
              <li>• Use natural language - our AI understands context and intent</li>
              <li>• All answers are sourced exclusively from your uploaded policy documents</li>
            </ul>
          </div>
        </Card>
      </div>
      <ToastContainer toasts={toasts} removeToast={removeToast} />
      </Layout>
    </>
  );
};

export default QueryPage;