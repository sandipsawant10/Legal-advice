import React from 'react';

const Input = ({ 
  label, 
  error, 
  className = '', 
  type = 'text',
  ...props 
}) => {
  return (
    <div className="space-y-2">
      {label && (
        <label className="block text-sm font-medium text-white/90">
          {label}
        </label>
      )}
      <input
        type={type}
        className={`
          w-full px-4 py-3 rounded-lg
          bg-white/10 border border-white/20
          text-white placeholder-white/50
          backdrop-blur-sm
          focus:outline-none focus:ring-2 focus:ring-white/30 focus:border-white/40
          transition-all duration-200
          ${error ? 'border-red-400/50 focus:ring-red-400/30' : ''}
          ${className}
        `}
        {...props}
      />
      {error && (
        <p className="text-red-300 text-sm">{error}</p>
      )}
    </div>
  );
};

export default Input;