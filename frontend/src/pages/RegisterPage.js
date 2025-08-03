import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Mail, Lock, Shield, User, Phone } from 'lucide-react';
<<<<<<< HEAD
import { createUserWithEmailAndPassword } from 'firebase/auth';
import { auth } from '../firebase';
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
<<<<<<< HEAD
import FixedButton from '../components/ui/FixedButton';
import { useToast, ToastContainer } from '../components/ui/Toast';
import axios from 'axios';
import { API_ENDPOINTS } from '../config/api';
=======
import axios from 'axios';
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

const RegisterPage = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
<<<<<<< HEAD
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const navigate = useNavigate();
  const { toasts, removeToast, showSuccess, showError } = useToast();
=======
  const navigate = useNavigate();
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    // Validate passwords match
    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      setLoading(false);
      return;
    }

    // Validate password strength
    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters long');
      setLoading(false);
      return;
    }

    try {
<<<<<<< HEAD
      // Create user with Firebase Auth
      const userCredential = await createUserWithEmailAndPassword(auth, formData.email, formData.password);
      const user = userCredential.user;
      
      // Get the ID token
      const idToken = await user.getIdToken();
      
      // Call the backend register endpoint
      const response = await axios.post(API_ENDPOINTS.REGISTER, {
=======
      // Call the backend register endpoint
      const response = await axios.post('http://localhost:8001/register', {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        name: formData.name,
        email: formData.email,
        phone: formData.phone,
        password: formData.password
      });

<<<<<<< HEAD
      // Store user data and token
      localStorage.setItem('user', JSON.stringify(response.data));
      localStorage.setItem('token', idToken);
=======
      // Store user data
      localStorage.setItem('user', JSON.stringify(response.data));
      localStorage.setItem('token', 'dummy-token'); // In real app, use proper JWT token
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
      
      setSuccess('Account created successfully! Redirecting...');
      
      // Redirect after a short delay
      setTimeout(() => {
        navigate('/dashboard');
      }, 1500);

    } catch (err) {
<<<<<<< HEAD
      if (err.code) {
        // Firebase Auth error
        switch (err.code) {
          case 'auth/email-already-in-use':
            setError('An account with this email already exists');
            break;
          case 'auth/invalid-email':
            setError('Invalid email address');
            break;
          case 'auth/weak-password':
            setError('Password is too weak. Please choose a stronger password');
            break;
          default:
            setError('Registration failed. Please try again');
        }
      } else {
        setError(err.response?.data?.detail || 'Registration failed. Please try again.');
      }
=======
      setError(err.response?.data?.detail || 'Registration failed. Please try again.');
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    } finally {
      setLoading(false);
    }
  };

  return (
<<<<<<< HEAD
    <>
      <FixedButton 
        isMenuOpen={isMenuOpen} 
        onClick={() => setIsMenuOpen(!isMenuOpen)} 
      />
      <Layout showHeader={false}>
        <div className="min-h-screen flex items-center justify-center p-4">
          <Card className="w-full max-w-md">
=======
    <Layout showHeader={false}>
      <div className="min-h-screen flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
          <div className="text-center mb-8">
            <div className="flex justify-center mb-4">
              <div className="p-3 rounded-full bg-white/10">
                <Shield className="h-8 w-8 text-white" />
              </div>
            </div>
            <h1 className="text-2xl font-bold text-white mb-2">Join InsureBuddy</h1>
            <p className="text-white/70">Create your account to get started</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="relative">
              <User className="absolute left-3 top-1/2 transform -translate-y-1/2 text-white/50 h-5 w-5" />
              <Input
                type="text"
                name="name"
                placeholder="Full Name"
                value={formData.name}
                onChange={handleChange}
                className="pl-10"
                required
              />
            </div>

            <div className="relative">
              <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 text-white/50 h-5 w-5" />
              <Input
                type="email"
                name="email"
                placeholder="Email Address"
                value={formData.email}
                onChange={handleChange}
                className="pl-10"
                required
              />
            </div>

            <div className="relative">
              <Phone className="absolute left-3 top-1/2 transform -translate-y-1/2 text-white/50 h-5 w-5" />
              <Input
                type="tel"
                name="phone"
                placeholder="Phone Number"
                value={formData.phone}
                onChange={handleChange}
                className="pl-10"
                required
              />
            </div>

            <div className="relative">
              <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-white/50 h-5 w-5" />
              <Input
                type="password"
                name="password"
                placeholder="Password"
                value={formData.password}
                onChange={handleChange}
                className="pl-10"
                required
              />
            </div>

            <div className="relative">
              <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-white/50 h-5 w-5" />
              <Input
                type="password"
                name="confirmPassword"
                placeholder="Confirm Password"
                value={formData.confirmPassword}
                onChange={handleChange}
                className="pl-10"
                required
              />
            </div>

            {error && (
              <div className="text-red-300 text-sm text-center bg-red-500/10 border border-red-400/20 rounded-lg p-3">
                {error}
              </div>
            )}

            {success && (
              <div className="text-green-300 text-sm text-center bg-green-500/10 border border-green-400/20 rounded-lg p-3">
                {success}
              </div>
            )}

            <Button
              type="submit"
              className="w-full"
              loading={loading}
              disabled={loading}
            >
              {loading ? 'Creating Account...' : 'Create Account'}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <p className="text-white/70">
              Already have an account?{' '}
              <Link to="/login" className="text-white hover:text-white/80 font-medium">
                Sign in
              </Link>
            </p>
          </div>

          <div className="mt-4 text-center">
            <p className="text-white/50 text-xs">
              By creating an account, you agree to our Terms of Service and Privacy Policy
            </p>
          </div>
        </Card>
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

export default RegisterPage;