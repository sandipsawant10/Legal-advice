import React from 'react';
import { motion } from 'framer-motion';
import { Menu, X } from 'lucide-react';

const FixedButton = ({ 
  isOpen = false, 
  onClick, 
  icon = null,
  className = "",
  children 
}) => {
  return (
    <motion.button
      onClick={onClick}
      className={`fixed top-4 left-4 z-50 w-[60px] h-[60px] rounded-full outline-none border cursor-pointer backdrop-blur-xl flex justify-center items-center bg-white/10 border-white/20 text-white shadow-lg hover:shadow-xl transition-all duration-300 ${className}`}
      style={{
        background: 'rgba(255, 255, 255, 0.15)',
        backdropFilter: 'blur(20px)',
        WebkitBackdropFilter: 'blur(20px)',
        border: '1px solid rgba(255, 255, 255, 0.25)',
        boxShadow: '0 4px 16px 0 rgba(31, 38, 135, 0.2)',
      }}
      initial={{ scale: 0, rotate: -180 }}
      animate={{ 
        scale: 1,
        rotate: 0,
        opacity: 1
      }}
      transition={{ 
        type: "spring",
        stiffness: 180,
        damping: 18,
        duration: 0.9
      }}
      whileHover={{ 
        scale: 1.05,
        boxShadow: "0 6px 20px rgba(31, 38, 135, 0.3)",
        transition: { duration: 0.4 }
      }}
      whileTap={{ scale: 0.9 }}
    >
      {children || icon || (
        <motion.div
          animate={{ rotate: isOpen ? 45 : 0 }}
          transition={{ duration: 0.3 }}
        >
          {isOpen ? <X size={20} /> : <Menu size={20} />}
        </motion.div>
      )}
    </motion.button>
  );
};

export default FixedButton;