import React, { useState, useEffect } from 'react';
import { Calendar, MessageSquare, FileText, Filter, Search } from 'lucide-react';
import { motion } from 'framer-motion';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
<<<<<<< HEAD
import FixedButton from '../components/ui/FixedButton';
import { useToast, ToastContainer } from '../components/ui/Toast';
import { makeAuthenticatedRequest } from '../lib/auth';
import { API_ENDPOINTS } from '../config/api';
=======
import { useToast, ToastContainer } from '../components/ui/Toast';
import axios from 'axios';
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

const QueryHistoryPage = () => {
  const { toasts, addToast, removeToast, showSuccess, showError, showWarning } = useToast();
  const [queries, setQueries] = useState([]);
  const [filteredQueries, setFilteredQueries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedDocument, setSelectedDocument] = useState('');
  const [dateFilter, setDateFilter] = useState('');
<<<<<<< HEAD
  const [isMenuOpen, setIsMenuOpen] = useState(false);
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

  useEffect(() => {
    fetchQueryHistory();
  }, []);

  useEffect(() => {
    filterQueries();
  }, [queries, searchTerm, selectedDocument, dateFilter]);

  const fetchQueryHistory = async () => {
    try {
      const user = JSON.parse(localStorage.getItem('user') || '{}');
<<<<<<< HEAD
      
      if (!user.uid) {
=======
      const token = localStorage.getItem('token');
      
      if (!user.uid || !token) {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        setQueries([]);
        return;
      }

<<<<<<< HEAD
      const response = await makeAuthenticatedRequest(`${API_ENDPOINTS.HISTORY}?user_id=${user.uid}`);
=======
      const response = await axios.get(`http://localhost:8001/history?user_id=${user.uid}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

      if (response.data && response.data.history) {
        const formattedQueries = response.data.history.map((item, index) => ({
          id: index + 1,
          query: item.query,
          doc_name: item.doc_name,
          response: item.response,
<<<<<<< HEAD
          timestamp: item.timestamp ? new Date(item.timestamp).toISOString() : new Date().toISOString()
=======
          timestamp: item.timestamp ? new Date(item.timestamp.seconds * 1000).toISOString() : new Date().toISOString()
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        }));
        setQueries(formattedQueries);
      } else {
        setQueries([]);
      }
    } catch (error) {
      console.error('Error fetching query history:', error);
      setQueries([]);
      showError('Failed to load query history. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const filterQueries = () => {
    let filtered = queries;

    if (searchTerm) {
      filtered = filtered.filter(q => 
        q.query.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    if (selectedDocument) {
      filtered = filtered.filter(q => q.doc_name === selectedDocument);
    }

    if (dateFilter) {
      const filterDate = new Date(dateFilter);
      filtered = filtered.filter(q => {
        const queryDate = new Date(q.timestamp);
        return queryDate.toDateString() === filterDate.toDateString();
      });
    }

    setFilteredQueries(filtered);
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

  const formatDate = (timestamp) => {
    return new Date(timestamp).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const uniqueDocuments = [...new Set(queries.map(q => q.doc_name))];

  if (loading) {
    return (
<<<<<<< HEAD
      <>
        <FixedButton 
          isMenuOpen={isMenuOpen} 
          onClick={() => setIsMenuOpen(!isMenuOpen)} 
        />
        <Layout>
          <div className="flex items-center justify-center min-h-[60vh]">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
        </div>
        <ToastContainer toasts={toasts} removeToast={removeToast} />
      </Layout>
      </>
    );
  }

  return (
    <>
      <FixedButton 
        isMenuOpen={isMenuOpen} 
        onClick={() => setIsMenuOpen(!isMenuOpen)} 
      />
      <Layout>
=======
      <Layout>
        <div className="flex items-center justify-center min-h-[60vh]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
      </div>
      <ToastContainer toasts={toasts} removeToast={removeToast} />
    </Layout>
  );
  }

  return (
    <Layout>
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Query History</h1>
          <p className="text-white/70">
            View and search through your previous insurance queries
          </p>
        </div>

        {/* Filters */}
        <Card className="mb-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-white/50 h-5 w-5" />
              <Input
                placeholder="Search queries..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10"
              />
            </div>

            <div>
              <select
                value={selectedDocument}
                onChange={(e) => setSelectedDocument(e.target.value)}
                className="w-full px-4 py-3 rounded-lg bg-white/10 border border-white/20 text-white backdrop-blur-sm focus:outline-none focus:ring-2 focus:ring-white/30 focus:border-white/40"
              >
                <option value="">All Documents</option>
                {uniqueDocuments.map((doc, index) => (
                  <option key={index} value={doc} className="bg-gray-800">
                    {doc}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <Input
                type="date"
                value={dateFilter}
                onChange={(e) => setDateFilter(e.target.value)}
                placeholder="Filter by date"
              />
            </div>
          </div>

          {(searchTerm || selectedDocument || dateFilter) && (
            <div className="mt-4 flex items-center justify-between">
              <p className="text-white/70 text-sm">
                Showing {filteredQueries.length} of {queries.length} queries
              </p>
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  setSearchTerm('');
                  setSelectedDocument('');
                  setDateFilter('');
                }}
              >
                Clear Filters
              </Button>
            </div>
          )}
        </Card>

        {/* Query List */}
        {filteredQueries.length === 0 ? (
          <Card className="text-center py-12">
            <div className="flex justify-center mb-4">
              <div className="p-4 rounded-full bg-white/10">
                <MessageSquare className="h-12 w-12 text-white/50" />
              </div>
            </div>
            <h3 className="text-xl font-semibold text-white mb-2">
              {queries.length === 0 ? 'No queries yet' : 'No matching queries'}
            </h3>
            <p className="text-white/70 mb-6">
              {queries.length === 0 
                ? 'Start by asking your first question about your insurance policies.'
                : 'Try adjusting your search filters to find what you\'re looking for.'
              }
            </p>
            {queries.length === 0 && (
              <Button onClick={() => window.location.href = '/query'}>
                Ask Your First Question
              </Button>
            )}
          </Card>
        ) : (
          <div className="space-y-6">
            {filteredQueries.map((queryItem) => (
              <Card key={queryItem.id} className="hover:scale-[1.02] transition-transform">
                <div className="space-y-4">
                  {/* Query Header */}
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-2">
                        <MessageSquare className="h-5 w-5 text-blue-400" />
                        <Badge variant={getDecisionColor(queryItem.response.decision)}>
                          {queryItem.response.decision}
                        </Badge>
                      </div>
                      <h3 className="text-lg font-medium text-white mb-2">
                        {queryItem.query}
                      </h3>
                      <div className="flex items-center space-x-4 text-white/60 text-sm">
                        <div className="flex items-center space-x-1">
                          <FileText className="h-4 w-4" />
                          <span>{queryItem.doc_name}</span>
                        </div>
                        <div className="flex items-center space-x-1">
                          <Calendar className="h-4 w-4" />
                          <span>{formatDate(queryItem.timestamp)}</span>
                        </div>
                      </div>
                    </div>
                    {queryItem.response.amount > 0 && (
                      <div className="text-right">
                        <p className="text-white/60 text-sm">Amount</p>
                        <p className="text-xl font-bold text-green-400">
                          ₹{queryItem.response.amount.toLocaleString()}
                        </p>
                      </div>
                    )}
                  </div>

                  {/* Response Summary */}
                  {queryItem.response.justifications && queryItem.response.justifications.length > 0 && (
                    <div className="bg-white/5 rounded-lg p-4">
                      <h4 className="font-medium text-white mb-2">Response</h4>
                      <div className="space-y-2">
                        {queryItem.response.justifications.slice(0, 2).map((justification, index) => (
                          <p key={index} className="text-white/80 text-sm">
                            {justification}
                          </p>
                        ))}
                        {queryItem.response.justifications.length > 2 && (
                          <p className="text-white/60 text-xs">
                            +{queryItem.response.justifications.length - 2} more details
                          </p>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </Card>
            ))}
          </div>
        )}

        {/* Statistics */}
        {queries.length > 0 && (
          <Card className="mt-8">
            <h3 className="text-lg font-semibold text-white mb-4">Query Statistics</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="text-center">
                <p className="text-2xl font-bold text-white">{queries.length}</p>
                <p className="text-white/70 text-sm">Total Queries</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-white">{uniqueDocuments.length}</p>
                <p className="text-white/70 text-sm">Documents Queried</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-white">
                  {Math.round((queries.filter(q => q.response.decision !== 'unknown').length / queries.length) * 100)}%
                </p>
                <p className="text-white/70 text-sm">Success Rate</p>
              </div>
            </div>
          </Card>
        )}
<<<<<<< HEAD
        </div>
        <ToastContainer toasts={toasts} removeToast={removeToast} />
      </Layout>
    </>
=======
      </div>
    </Layout>
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
  );
};

export default QueryHistoryPage;