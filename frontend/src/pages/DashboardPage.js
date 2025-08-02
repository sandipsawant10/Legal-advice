import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, MessageSquare, Upload, Clock, TrendingUp } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import axios from 'axios';

const DashboardPage = () => {
  const [stats, setStats] = useState({
    totalDocuments: 0,
    totalQueries: 0,
    recentActivity: [],
    accuracyRate: 0
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const token = localStorage.getItem('token');

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      if (!token || !user.uid) {
        setStats({
          totalDocuments: 0,
          totalQueries: 0,
          recentActivity: [],
          accuracyRate: 0
        });
        setLoading(false);
        return;
      }

      // Fetch query history to get real data
      const response = await axios.get(`http://localhost:8000/history?user_id=${user.uid}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      const history = response.data.history || [];
      
      // Calculate stats from real data
      const totalQueries = history.length;
      const uniqueDocuments = [...new Set(history.map(item => item.doc_name))].length;
      
      // Get recent activity from history
      const recentActivity = history.slice(0, 5).map(item => ({
        type: 'query',
        text: `Asked: "${item.query.substring(0, 50)}${item.query.length > 50 ? '...' : ''}"`,
        time: item.timestamp ? new Date(item.timestamp.seconds * 1000).toLocaleDateString() : 'Recently',
        doc_name: item.doc_name
      }));

      // Calculate accuracy rate based on successful responses
      const successfulQueries = history.filter(item => 
        item.response && item.response.decision !== 'unknown'
      ).length;
      const accuracyRate = totalQueries > 0 ? Math.round((successfulQueries / totalQueries) * 100) : 0;

      setStats({
        totalDocuments: uniqueDocuments,
        totalQueries: totalQueries,
        recentActivity: recentActivity,
        accuracyRate: accuracyRate
      });

    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      setError('Failed to load dashboard data');
      // Set default values on error
      setStats({
        totalDocuments: 0,
        totalQueries: 0,
        recentActivity: [],
        accuracyRate: 0
      });
    } finally {
      setLoading(false);
    }
  };

  const quickActions = [
    {
      title: 'Upload Document',
      description: 'Upload a new insurance policy document',
      icon: Upload,
      link: '/documents/upload',
      color: 'bg-blue-500/20 border-blue-400/30'
    },
    {
      title: 'Ask Question',
      description: 'Query your insurance documents',
      icon: MessageSquare,
      link: '/query',
      color: 'bg-green-500/20 border-green-400/30'
    },
    {
      title: 'View Documents',
      description: 'Browse your uploaded documents',
      icon: FileText,
      link: '/documents',
      color: 'bg-purple-500/20 border-purple-400/30'
    }
  ];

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
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="mb-8 bg-black/20 backdrop-blur-sm rounded-lg p-6 border border-white/10">
          <h1 className="text-3xl font-bold text-white mb-2 drop-shadow-lg">
            Welcome back, {user.email?.split('@')[0] || 'User'}!
          </h1>
          <p className="text-white/90 drop-shadow-md">
            Manage your insurance documents and get instant answers to your questions.
          </p>
          {error && (
            <div className="mt-4 p-3 bg-red-500/20 border border-red-400/30 rounded-lg">
              <p className="text-red-200">{error}</p>
            </div>
          )}
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <Card className="text-center bg-black/30 backdrop-blur-sm border-white/20">
            <div className="flex items-center justify-center mb-4">
              <div className="p-3 rounded-full bg-blue-500/30 border border-blue-400/30">
                <FileText className="h-8 w-8 text-blue-200" />
              </div>
            </div>
            <h3 className="text-2xl font-bold text-white mb-1 drop-shadow-lg">{stats.totalDocuments}</h3>
            <p className="text-white/90 drop-shadow-sm">Documents Uploaded</p>
          </Card>

          <Card className="text-center bg-black/30 backdrop-blur-sm border-white/20">
            <div className="flex items-center justify-center mb-4">
              <div className="p-3 rounded-full bg-green-500/30 border border-green-400/30">
                <MessageSquare className="h-8 w-8 text-green-200" />
              </div>
            </div>
            <h3 className="text-2xl font-bold text-white mb-1 drop-shadow-lg">{stats.totalQueries}</h3>
            <p className="text-white/90 drop-shadow-sm">Queries Processed</p>
          </Card>

          <Card className="text-center bg-black/30 backdrop-blur-sm border-white/20">
            <div className="flex items-center justify-center mb-4">
              <div className="p-3 rounded-full bg-purple-500/30 border border-purple-400/30">
                <TrendingUp className="h-8 w-8 text-purple-200" />
              </div>
            </div>
            <h3 className="text-2xl font-bold text-white mb-1 drop-shadow-lg">{stats.accuracyRate}%</h3>
            <p className="text-white/90 drop-shadow-sm">Accuracy Rate</p>
          </Card>
        </div>

        {/* Quick Actions */}
        <div className="mb-8">
          <div className="bg-black/20 backdrop-blur-sm rounded-lg p-6 border border-white/10">
            <h2 className="text-xl font-semibold text-white mb-4 drop-shadow-lg">Quick Actions</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {quickActions.map((action, index) => (
                <Link key={index} to={action.link}>
                  <Card className={`hover:scale-105 transition-transform cursor-pointer ${action.color} bg-black/30 backdrop-blur-sm`}>
                    <div className="flex items-center space-x-4">
                      <div className="p-3 rounded-full bg-white/20">
                        <action.icon className="h-6 w-6 text-white" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-white drop-shadow-md">{action.title}</h3>
                        <p className="text-white/90 text-sm drop-shadow-sm">{action.description}</p>
                      </div>
                    </div>
                  </Card>
                </Link>
              ))}
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <Card className="bg-black/30 backdrop-blur-sm border-white/20">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold text-white drop-shadow-lg">Recent Activity</h2>
            <Link to="/query/history">
              <Button variant="outline" size="sm">
                View All
              </Button>
            </Link>
          </div>
          <div className="space-y-4">
            {stats.recentActivity.length > 0 ? (
              stats.recentActivity.map((activity, index) => (
                <div key={index} className="flex items-center space-x-4 p-4 rounded-lg bg-white/10 border border-white/10">
                  <div className="p-2 rounded-full bg-white/20">
                    {activity.type === 'query' ? (
                      <MessageSquare className="h-4 w-4 text-white" />
                    ) : (
                      <Upload className="h-4 w-4 text-white" />
                    )}
                  </div>
                  <div className="flex-1">
                    <p className="text-white drop-shadow-sm">{activity.text}</p>
                    <div className="flex items-center space-x-2 mt-1">
                      <Clock className="h-3 w-3 text-white/70" />
                      <span className="text-white/70 text-xs">{activity.time}</span>
                      {activity.doc_name && (
                        <span className="text-white/50 text-xs">• {activity.doc_name}</span>
                      )}
                    </div>
                  </div>
                  <Badge variant={activity.type === 'query' ? 'info' : 'success'}>
                    {activity.type}
                  </Badge>
                </div>
              ))
            ) : (
              <div className="text-center py-8">
                <MessageSquare className="h-12 w-12 text-white/30 mx-auto mb-4" />
                <p className="text-white/70 drop-shadow-sm">No recent activity</p>
                <p className="text-white/50 text-sm mt-2">Start by uploading a document or asking a question</p>
              </div>
            )}
          </div>
        </Card>
      </div>
    </Layout>
  );
};

export default DashboardPage;