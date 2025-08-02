import React, { useState, useEffect } from 'react';
import { Calendar, MessageSquare, FileText, Filter, Search } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import axios from 'axios';

const QueryHistoryPage = () => {
  const [queries, setQueries] = useState([]);
  const [filteredQueries, setFilteredQueries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedDoc, setSelectedDoc] = useState('');
  const [dateFilter, setDateFilter] = useState('');

  useEffect(() => {
    fetchQueryHistory();
  }, []);

  useEffect(() => {
    filterQueries();
  }, [queries, searchTerm, selectedDoc, dateFilter]);

  const fetchQueryHistory = async () => {
    try {
      const user = JSON.parse(localStorage.getItem('user') || '{}');
      const token = localStorage.getItem('token');
      
      // Simulate query history data since we need user_id for the actual API
      setQueries([
        {
          id: 1,
          query: "What is covered under my vehicle insurance?",
          doc_name: "Vehicle Insurance Policy",
          response: {
            decision: "information",
            amount: 0,
            justifications: ["Your vehicle insurance covers third-party liability, own damage, and theft protection."]
          },
          timestamp: "2024-01-15T10:30:00Z"
        },
        {
          id: 2,
          query: "How much is my premium?",
          doc_name: "Vehicle Insurance Policy",
          response: {
            decision: "information",
            amount: 15000,
            justifications: ["Your annual premium is ₹15,000 for comprehensive coverage."]
          },
          timestamp: "2024-01-14T15:45:00Z"
        },
        {
          id: 3,
          query: "Are medical expenses covered in accidents?",
          doc_name: "Health Insurance Policy",
          response: {
            decision: "approved",
            amount: 500000,
            justifications: ["Medical expenses up to ₹5,00,000 are covered for accident-related treatments."]
          },
          timestamp: "2024-01-13T09:15:00Z"
        }
      ]);
    } catch (error) {
      console.error('Error fetching query history:', error);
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

    if (selectedDoc) {
      filtered = filtered.filter(q => q.doc_name === selectedDoc);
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
      <Layout>
        <div className="flex items-center justify-center min-h-[60vh]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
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
                value={selectedDoc}
                onChange={(e) => setSelectedDoc(e.target.value)}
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

          {(searchTerm || selectedDoc || dateFilter) && (
            <div className="mt-4 flex items-center justify-between">
              <p className="text-white/70 text-sm">
                Showing {filteredQueries.length} of {queries.length} queries
              </p>
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  setSearchTerm('');
                  setSelectedDoc('');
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
      </div>
    </Layout>
  );
};

export default QueryHistoryPage;