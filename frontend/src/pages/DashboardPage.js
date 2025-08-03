import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FileText, MessageSquare, Upload, Clock, TrendingUp, Home, User, Settings, LogOut } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import { GlowingCards, GlowingCard } from '../components/ui/GlowingCards';
import MorphingNavigation from '../components/ui/MorphingNavigation';
<<<<<<< HEAD
import { makeAuthenticatedRequest, logout } from '../lib/auth';
=======
import axios from 'axios';
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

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
  const navigate = useNavigate();

  const handleLogout = () => {
<<<<<<< HEAD
    logout();
  };

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const user = JSON.parse(localStorage.getItem('user'));
        if (!user) {
          console.error('No user found in localStorage');
          setLoading(false);
          return;
        }

        console.log('Fetching dashboard data for user:', user.uid);
        const startTime = Date.now();

        const response = await makeAuthenticatedRequest(
          `http://localhost:8002/history?user_id=${user.uid}&limit=20`
        );

        const fetchTime = Date.now() - startTime;
        console.log(`Dashboard data fetch took ${fetchTime}ms`);

        if (response.ok) {
          const data = response.data;
          console.log('Dashboard data received:', data);
          
          const history = data.history || [];
          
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
        } else {
          console.error('Failed to fetch dashboard data');
          setError('Failed to load dashboard data');
          // Set default values on error
          setStats({
            totalDocuments: 0,
            totalQueries: 0,
            recentActivity: [],
            accuracyRate: 0
          });
        }
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        setError('Failed to load dashboard data');
        // Set default values on error
=======
    localStorage.removeItem('user');
    localStorage.removeItem('token');
    navigate('/login');
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      if (!token || !user.uid) {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        setStats({
          totalDocuments: 0,
          totalQueries: 0,
          recentActivity: [],
          accuracyRate: 0
        });
<<<<<<< HEAD
      } finally {
        setLoading(false);
      }
    };

    // Add a small delay to let the page render first
    const timer = setTimeout(fetchDashboardData, 100);
    return () => clearTimeout(timer);
  }, []);
=======
        setLoading(false);
        return;
      }

      // Fetch query history to get real data
      const response = await axios.get(`http://localhost:8001/history?user_id=${user.uid}`, {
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
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

  const navigationLinks = [
    {
      id: 'home',
      label: 'Dashboard',
      href: '/dashboard',
      icon: <Home size={16} />
    },
    {
      id: 'documents',
      label: 'Documents',
      href: '/documents',
      icon: <FileText size={16} />
    },
    {
      id: 'query',
      label: 'Query',
      href: '/query',
      icon: <MessageSquare size={16} />
    },
    {
      id: 'user',
      label: user.email || 'User',
      href: '/profile',
      icon: <User size={16} />
    },
    {
      id: 'logout',
      label: 'Logout',
      href: '#logout',
      icon: <LogOut size={16} />,
      onClick: handleLogout
    }
  ];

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
    <>
      <MorphingNavigation
        links={navigationLinks}
        theme="glass"
        scrollThreshold={100}
        enablePageBlur={true}
        enableSmoothTransitions={true}
      />
      <Layout>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 pt-32">
        {error && (
          <div className="mb-8 p-3 bg-red-500/30 border border-red-400/50 rounded-lg">
            <p className="text-red-100 font-medium">{error}</p>
          </div>
        )}

        {/* Stats Cards */}
        <GlowingCards 
          enableGlow={true}
          glowRadius={30}
          glowOpacity={0.8}
          className="mb-8"
        >
          <GlowingCard glowColor="#3b82f6">
            <div className="text-center">
              <div className="flex items-center justify-center mb-4">
                <div className="p-3 rounded-full bg-blue-500/50 border-2 border-blue-400/60 shadow-lg">
                  <FileText className="h-8 w-8 text-blue-100" />
                </div>
              </div>
              <h3 className="text-2xl font-bold mb-2">
                {stats.totalDocuments}
              </h3>
              <p className="text-sm opacity-80">
                Documents
              </p>
            </div>
          </GlowingCard>
          
          <GlowingCard glowColor="#10b981">
            <div className="text-center">
              <div className="flex items-center justify-center mb-4">
                <div className="p-3 rounded-full bg-green-500/50 border-2 border-green-400/60 shadow-lg">
                  <MessageSquare className="h-8 w-8 text-green-100" />
                </div>
              </div>
              <h3 className="text-2xl font-bold mb-2">
                {stats.totalQueries}
              </h3>
              <p className="text-sm opacity-80">
                Queries
              </p>
            </div>
          </GlowingCard>
          
          <GlowingCard glowColor="#f59e0b">
            <div className="text-center">
              <div className="flex items-center justify-center mb-4">
                <div className="p-3 rounded-full bg-purple-500/50 border-2 border-purple-400/60 shadow-lg">
                  <TrendingUp className="h-8 w-8 text-purple-100" />
                </div>
              </div>
              <h3 className="text-2xl font-bold mb-2">
                {stats.accuracyRate}%
              </h3>
              <p className="text-sm opacity-80">
                Accuracy
              </p>
            </div>
          </GlowingCard>
        </GlowingCards>

        {/* Quick Actions */}
        <div className="mb-8">
          <div className="bg-black/50 backdrop-blur-md rounded-lg p-6 border border-white/30 shadow-2xl">
            <h2 className="text-xl font-semibold text-white mb-4 drop-shadow-2xl" style={{textShadow: '2px 2px 4px rgba(0,0,0,0.8)'}}>Quick Actions</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {quickActions.map((action, index) => (
                <Link key={index} to={action.link}>
                  <Card data-magnetic className={`hover:scale-105 transition-transform cursor-pointer ${action.color} bg-black/50 backdrop-blur-md border-white/30 shadow-xl`}>
                    <div className="flex items-center space-x-4">
                      <div className="p-3 rounded-full bg-white/30 border border-white/40 shadow-lg">
                        <action.icon className="h-6 w-6 text-white" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-white drop-shadow-lg" style={{textShadow: '1px 1px 3px rgba(0,0,0,0.8)'}}>{action.title}</h3>
                        <p className="text-white text-sm drop-shadow-md font-medium" style={{textShadow: '1px 1px 2px rgba(0,0,0,0.7)'}}>{action.description}</p>
                      </div>
                    </div>
                  </Card>
                </Link>
              ))}
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <Card className="bg-black/50 backdrop-blur-md border-white/40 shadow-2xl">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold text-white drop-shadow-2xl" style={{textShadow: '2px 2px 4px rgba(0,0,0,0.8)'}}>Recent Activity</h2>
            <Link to="/query/history">
              <Button variant="outline" size="sm" className="border-white/50 text-white hover:bg-white/20">
                View All
              </Button>
            </Link>
          </div>
          <div className="space-y-4">
            {stats.recentActivity.length > 0 ? (
              stats.recentActivity.map((activity, index) => (
                <div key={index} className="flex items-center space-x-4 p-4 rounded-lg bg-white/20 border border-white/30 shadow-lg">
                  <div className="p-2 rounded-full bg-white/30 border border-white/40 shadow-md">
                    {activity.type === 'query' ? (
                      <MessageSquare className="h-4 w-4 text-white" />
                    ) : (
                      <Upload className="h-4 w-4 text-white" />
                    )}
                  </div>
                  <div className="flex-1">
                    <p className="text-white drop-shadow-lg font-medium" style={{textShadow: '1px 1px 2px rgba(0,0,0,0.8)'}}>{activity.text}</p>
                    <div className="flex items-center space-x-2 mt-1">
                      <Clock className="h-3 w-3 text-white/90" />
                      <span className="text-white/90 text-xs font-medium">{activity.time}</span>
                      {activity.doc_name && (
                        <span className="text-white/80 text-xs font-medium">• {activity.doc_name}</span>
                      )}
                    </div>
                  </div>
                  <Badge variant={activity.type === 'query' ? 'info' : 'success'} className="bg-white/20 text-white border-white/30">
                    {activity.type}
                  </Badge>
                </div>
              ))
            ) : (
              <div className="text-center py-8">
                <MessageSquare className="h-12 w-12 text-white/50 mx-auto mb-4" />
                <p className="text-white drop-shadow-lg font-medium" style={{textShadow: '1px 1px 2px rgba(0,0,0,0.8)'}}>No recent activity</p>
                <p className="text-white/80 text-sm mt-2 font-medium">Start by uploading a document or asking a question</p>
              </div>
            )}
          </div>
        </Card>
        </div>
      </Layout>
    </>
  );
};

export default DashboardPage;