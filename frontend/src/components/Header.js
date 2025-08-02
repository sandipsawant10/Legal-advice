import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { User, LogOut, FileText, MessageSquare, Home } from 'lucide-react';

const Header = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const user = JSON.parse(localStorage.getItem('user') || '{}');

  const handleLogout = () => {
    localStorage.removeItem('user');
    localStorage.removeItem('token');
    navigate('/login');
  };

  const isActive = (path) => location.pathname === path;

  return (
    <header className="flex justify-center items-center backdrop-blur-xl border shadow-lg bg-white/10 border-white/20 text-black fixed top-4 right-4 z-50 rounded-full h-16 w-fit px-8">
      <div className="flex items-center space-x-4">
        <Link to="/dashboard" className="text-black font-bold text-xl hover:text-black/80 transition-colors">
          InsureBuddy
        </Link>
        
        {/* User info and logout - hidden on mobile */}
        <div className="hidden md:flex items-center space-x-4">
          <div className="flex items-center space-x-2 text-black/80">
            <User size={16} />
            <span className="text-sm">{user.email || 'User'}</span>
          </div>
          <button
            onClick={handleLogout}
            className="flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium text-black/80 hover:text-black hover:bg-black/10 transition-colors"
          >
            <LogOut size={16} />
            <span>Logout</span>
          </button>
        </div>
      </div>
    </header>
  );
};

export default Header;