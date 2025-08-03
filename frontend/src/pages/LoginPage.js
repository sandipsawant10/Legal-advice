import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
<<<<<<< HEAD
import { Eye, EyeOff, LogIn, Shield, Mail, Lock } from 'lucide-react';
=======
import { Mail, Lock, Shield } from 'lucide-react';
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
<<<<<<< HEAD
import FixedButton from '../components/ui/FixedButton';
import { useToast, ToastContainer } from '../components/ui/Toast';
import { API_ENDPOINTS } from '../config/api';
import { auth } from '../firebase';
import { signInWithEmailAndPassword } from 'firebase/auth';
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
import axios from 'axios';

const LoginPage = () => {
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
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

    try {
<<<<<<< HEAD
      // Sign in with Firebase Auth
      const userCredential = await signInWithEmailAndPassword(auth, formData.email, formData.password);
      const user = userCredential.user;
      
      // Get the ID token
      const idToken = await user.getIdToken();
      
      // Get user data from backend using authenticated request
      const response = await axios.post(API_ENDPOINTS.LOGIN, 
        { email: formData.email },
        {
          headers: {
            'Authorization': `Bearer ${idToken}`,
            'Content-Type': 'application/json'
          }
        }
      );
      
      // Store user data and token
      localStorage.setItem('user', JSON.stringify(response.data));
      localStorage.setItem('token', idToken);
      
      // Small delay to ensure auth state is properly updated
      setTimeout(() => {
        navigate('/dashboard');
      }, 100);
    } catch (err) {
      if (err.code) {
        // Firebase Auth error
        switch (err.code) {
          case 'auth/user-not-found':
            setError('No account found with this email');
            break;
          case 'auth/wrong-password':
            setError('Incorrect password');
            break;
          case 'auth/invalid-email':
            setError('Invalid email address');
            break;
          case 'auth/too-many-requests':
            setError('Too many failed attempts. Please try again later');
            break;
          default:
            setError('Login failed. Please try again');
        }
      } else {
        setError(err.response?.data?.detail || 'Login failed');
      }
=======
      const response = await axios.post('http://localhost:8001/login', formData);
      localStorage.setItem('user', JSON.stringify(response.data));
      localStorage.setItem('token', 'dummy-token'); // Since backend doesn't return token
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed');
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
            <h1 className="text-2xl font-bold text-white mb-2">Welcome to InsureBuddy</h1>
            <p className="text-white/70">Sign in to your account</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="relative">
              <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 text-white/50 h-5 w-5" />
              <Input
                type="email"
                name="email"
                placeholder="Enter your email"
                value={formData.email}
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
                placeholder="Enter your password"
                value={formData.password}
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

            <Button
              type="submit"
              className="w-full"
              loading={loading}
              disabled={loading}
            >
              {loading ? 'Signing in...' : 'Sign In'}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <p className="text-white/70">
              Don't have an account?{' '}
              <Link to="/register" className="text-white hover:text-white/80 font-medium">
                Sign up
              </Link>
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

export default LoginPage;