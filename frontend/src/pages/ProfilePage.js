import React, { useState, useEffect } from 'react';
import { User, Mail, Phone, Calendar, Shield, Edit3, Save, X } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';

const ProfilePage = () => {
  const [user, setUser] = useState({});
  const [isEditing, setIsEditing] = useState(false);
  const [editedUser, setEditedUser] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Load user data from localStorage or API
    const userData = JSON.parse(localStorage.getItem('user') || '{}');
    const defaultUser = {
      name: userData.name || 'John Doe',
      email: userData.email || 'john.doe@example.com',
      phone: '+91 9876543210',
      joinDate: '2024-01-01',
      plan: 'Premium',
      documentsUploaded: 3,
      queriesAsked: 15,
      lastLogin: new Date().toISOString(),
      ...userData
    };
    setUser(defaultUser);
    setEditedUser(defaultUser);
  }, []);

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleCancel = () => {
    setEditedUser(user);
    setIsEditing(false);
  };

  const handleSave = async () => {
    setLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Update localStorage
      localStorage.setItem('user', JSON.stringify(editedUser));
      setUser(editedUser);
      setIsEditing(false);
    } catch (error) {
      console.error('Error updating profile:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (field, value) => {
    setEditedUser(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const formatLastLogin = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInHours = Math.floor((now - date) / (1000 * 60 * 60));
    
    if (diffInHours < 1) return 'Just now';
    if (diffInHours < 24) return `${diffInHours} hours ago`;
    return date.toLocaleDateString();
  };

  return (
    <Layout>
      <div className="max-w-4xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Profile</h1>
          <p className="text-white/70">
            Manage your account information and preferences
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Profile Information */}
          <div className="lg:col-span-2 space-y-6">
            <Card>
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-semibold text-white">Personal Information</h2>
                {!isEditing ? (
                  <Button variant="outline" size="sm" onClick={handleEdit}>
                    <Edit3 className="h-4 w-4 mr-2" />
                    Edit
                  </Button>
                ) : (
                  <div className="flex space-x-2">
                    <Button variant="outline" size="sm" onClick={handleCancel}>
                      <X className="h-4 w-4 mr-2" />
                      Cancel
                    </Button>
                    <Button size="sm" onClick={handleSave} loading={loading}>
                      <Save className="h-4 w-4 mr-2" />
                      Save
                    </Button>
                  </div>
                )}
              </div>

              <div className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-white/70 text-sm font-medium mb-2">
                      Full Name
                    </label>
                    {isEditing ? (
                      <Input
                        value={editedUser.name}
                        onChange={(e) => handleInputChange('name', e.target.value)}
                        placeholder="Enter your full name"
                      />
                    ) : (
                      <div className="flex items-center space-x-2">
                        <User className="h-5 w-5 text-white/50" />
                        <span className="text-white">{user.name}</span>
                      </div>
                    )}
                  </div>

                  <div>
                    <label className="block text-white/70 text-sm font-medium mb-2">
                      Email Address
                    </label>
                    {isEditing ? (
                      <Input
                        type="email"
                        value={editedUser.email}
                        onChange={(e) => handleInputChange('email', e.target.value)}
                        placeholder="Enter your email"
                      />
                    ) : (
                      <div className="flex items-center space-x-2">
                        <Mail className="h-5 w-5 text-white/50" />
                        <span className="text-white">{user.email}</span>
                      </div>
                    )}
                  </div>

                  <div>
                    <label className="block text-white/70 text-sm font-medium mb-2">
                      Phone Number
                    </label>
                    {isEditing ? (
                      <Input
                        value={editedUser.phone}
                        onChange={(e) => handleInputChange('phone', e.target.value)}
                        placeholder="Enter your phone number"
                      />
                    ) : (
                      <div className="flex items-center space-x-2">
                        <Phone className="h-5 w-5 text-white/50" />
                        <span className="text-white">{user.phone}</span>
                      </div>
                    )}
                  </div>

                  <div>
                    <label className="block text-white/70 text-sm font-medium mb-2">
                      Member Since
                    </label>
                    <div className="flex items-center space-x-2">
                      <Calendar className="h-5 w-5 text-white/50" />
                      <span className="text-white">{formatDate(user.joinDate)}</span>
                    </div>
                  </div>
                </div>
              </div>
            </Card>

            {/* Account Activity */}
            <Card>
              <h2 className="text-xl font-semibold text-white mb-6">Account Activity</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="text-center">
                  <div className="bg-blue-500/20 rounded-full p-4 w-16 h-16 mx-auto mb-3 flex items-center justify-center">
                    <Shield className="h-8 w-8 text-blue-400" />
                  </div>
                  <p className="text-2xl font-bold text-white">{user.documentsUploaded}</p>
                  <p className="text-white/70 text-sm">Documents Uploaded</p>
                </div>
                <div className="text-center">
                  <div className="bg-green-500/20 rounded-full p-4 w-16 h-16 mx-auto mb-3 flex items-center justify-center">
                    <User className="h-8 w-8 text-green-400" />
                  </div>
                  <p className="text-2xl font-bold text-white">{user.queriesAsked}</p>
                  <p className="text-white/70 text-sm">Queries Asked</p>
                </div>
                <div className="text-center">
                  <div className="bg-purple-500/20 rounded-full p-4 w-16 h-16 mx-auto mb-3 flex items-center justify-center">
                    <Calendar className="h-8 w-8 text-purple-400" />
                  </div>
                  <p className="text-lg font-bold text-white">{formatLastLogin(user.lastLogin)}</p>
                  <p className="text-white/70 text-sm">Last Login</p>
                </div>
              </div>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Plan Information */}
            <Card>
              <h3 className="text-lg font-semibold text-white mb-4">Current Plan</h3>
              <div className="text-center">
                <Badge variant="success" className="mb-3">
                  {user.plan} Plan
                </Badge>
                <p className="text-white/70 text-sm mb-4">
                  Unlimited document uploads and queries
                </p>
                <Button variant="outline" size="sm" className="w-full">
                  Manage Plan
                </Button>
              </div>
            </Card>

            {/* Quick Actions */}
            <Card>
              <h3 className="text-lg font-semibold text-white mb-4">Quick Actions</h3>
              <div className="space-y-3">
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="w-full justify-start"
                  onClick={() => window.location.href = '/upload'}
                >
                  Upload Document
                </Button>
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="w-full justify-start"
                  onClick={() => window.location.href = '/query'}
                >
                  Ask Question
                </Button>
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="w-full justify-start"
                  onClick={() => window.location.href = '/history'}
                >
                  View History
                </Button>
              </div>
            </Card>

            {/* Security */}
            <Card>
              <h3 className="text-lg font-semibold text-white mb-4">Security</h3>
              <div className="space-y-3">
                <Button variant="outline" size="sm" className="w-full justify-start">
                  Change Password
                </Button>
                <Button variant="outline" size="sm" className="w-full justify-start">
                  Two-Factor Auth
                </Button>
                <Button variant="danger" size="sm" className="w-full justify-start">
                  Delete Account
                </Button>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default ProfilePage;