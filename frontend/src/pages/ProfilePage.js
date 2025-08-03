import React, { useState, useEffect } from 'react';
<<<<<<< HEAD
import { User, Mail, Phone, Calendar, Shield, Edit2, Edit3, Save, X } from 'lucide-react';
=======
import { User, Mail, Phone, Calendar, Shield, Edit3, Save, X } from 'lucide-react';
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
<<<<<<< HEAD
import FixedButton from '../components/ui/FixedButton';
import Badge from '../components/ui/Badge';
import { useToast, ToastContainer } from '../components/ui/Toast';
import { makeAuthenticatedRequest } from '../lib/auth';
import { API_ENDPOINTS } from '../config/api';
=======
import Badge from '../components/ui/Badge';
import { useToast, ToastContainer } from '../components/ui/Toast';
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

const ProfilePage = () => {
  const [user, setUser] = useState({});
  const [editedUser, setEditedUser] = useState({});
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(false);
<<<<<<< HEAD
  const [isMenuOpen, setIsMenuOpen] = useState(false);
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
  const { toasts, addToast, removeToast, showSuccess, showError } = useToast();

  useEffect(() => {
    fetchProfileData();
  }, []);

  const fetchProfileData = async () => {
    try {
      const userId = localStorage.getItem('userId');
      const token = localStorage.getItem('authToken');
      
      if (!userId || !token) {
        console.error('User ID or token not found');
        // Fallback to localStorage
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
        return;
      }

<<<<<<< HEAD
      const response = await fetch(`${API_ENDPOINTS.PROFILE}?user_id=${userId}`, {
=======
      const response = await fetch(`http://localhost:8001/profile?user_id=${userId}`, {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        const profileData = {
          name: data.profile.name || 'John Doe',
          email: data.profile.email || 'john.doe@example.com',
          phone: data.profile.phone || '+91 9876543210',
          joinDate: data.profile.joinDate || '2024-01-01',
          plan: data.profile.plan || 'Premium',
          documentsUploaded: data.profile.documentsUploaded || 0,
          queriesAsked: data.profile.queriesAsked || 0,
          lastLogin: data.profile.lastLogin || new Date().toISOString()
        };
        setUser(profileData);
        setEditedUser(profileData);
      } else {
        console.error('Failed to fetch profile data');
        // Fallback to localStorage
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
      }
    } catch (error) {
      console.error('Error fetching profile data:', error);
      // Fallback to localStorage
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
    }
  };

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
      const token = localStorage.getItem('token');
      
      if (token) {
        // In a real implementation, you would call a backend API to update user profile
        // For now, we'll update localStorage and simulate success
<<<<<<< HEAD
        const response = await fetch(API_ENDPOINTS.UPDATE_PROFILE, {
=======
        const response = await fetch('http://localhost:8001/update_profile', {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            name: editedUser.name,
            email: editedUser.email,
            phone: editedUser.phone
          })
        });

        if (response.ok) {
          // Update localStorage with new data
          localStorage.setItem('user', JSON.stringify(editedUser));
          setUser(editedUser);
          setIsEditing(false);
          showSuccess('Profile updated successfully!');
        } else {
          throw new Error('Failed to update profile');
        }
      } else {
        // Update localStorage as fallback
        localStorage.setItem('user', JSON.stringify(editedUser));
        setUser(editedUser);
        setIsEditing(false);
        showSuccess('Profile updated successfully!');
      }
    } catch (error) {
      console.error('Error updating profile:', error);
      showError('Failed to update profile. Please try again.');
      // Still update localStorage as fallback
      localStorage.setItem('user', JSON.stringify(editedUser));
      setUser(editedUser);
      setIsEditing(false);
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
<<<<<<< HEAD
    <>
      <FixedButton 
        isMenuOpen={isMenuOpen} 
        onClick={() => setIsMenuOpen(!isMenuOpen)} 
      />
      <Layout>
        <div className="max-w-4xl mx-auto px-4 py-8">
=======
    <Layout>
      <div className="max-w-4xl mx-auto px-4 py-8">
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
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
                  className="w-full"
                  onClick={() => window.location.href = '/upload'}
                >
                  Upload Document
                </Button>
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="w-full"
                  onClick={() => window.location.href = '/query'}
                >
                  Ask Question
                </Button>
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="w-full"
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
                <Button variant="outline" size="sm" className="w-full">
                  Change Password
                </Button>
                <Button variant="outline" size="sm" className="w-full">
                  Two-Factor Auth
                </Button>
                <Button variant="danger" size="sm" className="w-full">
                  Delete Account
                </Button>
              </div>
            </Card>
          </div>
        </div>
<<<<<<< HEAD
        </div>
        <ToastContainer toasts={toasts} removeToast={removeToast} />
      </Layout>
    </>
=======
      </div>
      <ToastContainer toasts={toasts} removeToast={removeToast} />
    </Layout>
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
  );
};

export default ProfilePage;