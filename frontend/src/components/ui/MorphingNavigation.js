"use client";

import React, { useEffect, useRef, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { cn } from "../../lib/utils";

export const MorphingNavigation = ({
  links,
  scrollThreshold = 100,
  enablePageBlur = true,
  theme = "custom",
  backgroundColor = "rgba(255, 255, 255, 0.9)",
  textColor = "#000000",
  borderColor = "rgba(0, 0, 0, 0.1)",
  initialTop = 70,
  compactTop = 20,
  animationDuration = 1,
  className,
  onLinkClick,
  onMenuToggle,
  enableSmoothTransitions = true,
  customHamburgerIcon,
  disableAutoMorph = false,
}) => {
  const [isSticky, setIsSticky] = useState(false);
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isMobile, setIsMobile] = useState(false);
  const navRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    const handleResize = () => {
      setIsMobile(window.innerWidth < 768);
    };
    handleResize();
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  const getThemeStyles = useCallback(() => {
    switch (theme) {
      case "dark":
        return {
          nav: "bg-black/20 border-white/10",
          text: "text-black",
          button: "bg-white/10 border-white/20",
        };
      case "light":
        return {
          nav: "bg-white/10 border-white/20",
          text: "text-black",
          button: "bg-white/20 border-white/30",
        };
      case "custom":
        return {
          nav: "bg-white/10 border-white/20",
          text: "text-black",
          button: "bg-white/15 border-white/25",
        };
      case "glass":
      default:
        return {
          nav: "bg-white/10 border-white/20",
          text: "text-black",
          button: "bg-white/15 border-white/25",
        };
    }
  }, [theme, backgroundColor, textColor]);

  const themeStyles = getThemeStyles();

  useEffect(() => {
    if (disableAutoMorph && !isMobile) return;
    const handleScroll = () => {
      if (isMobile) {
        setIsSticky(true);
        setIsMenuOpen(false);
      } else {
        setIsSticky(window.scrollY >= scrollThreshold);
        setIsMenuOpen(false);
      }
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, [scrollThreshold, disableAutoMorph, isMobile]);

  const handleMenuToggle = () => {
    const open = !isMenuOpen;
    setIsMenuOpen(open);
    if (isMobile && open) {
      setIsSticky(true);
    } else if (isMobile && !open) {
      setIsSticky(window.scrollY >= scrollThreshold);
    } else {
      setIsSticky(false);
    }
    onMenuToggle?.(open);
  };

  const handleLinkClick = (link, e) => {
    e.preventDefault();
    setIsMenuOpen(false);
    onLinkClick?.(link);
    
    // Handle special onClick functionality (like logout)
    if (link.onClick) {
      link.onClick();
    } else {
      // Use React Router navigation for regular links
      navigate(link.href);
    }
  };

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (navRef.current && !navRef.current.contains(e.target) && isMenuOpen) {
        setIsMenuOpen(false);
      }
    };
    document.addEventListener("click", handleClickOutside);
    return () => document.removeEventListener("click", handleClickOutside);
  }, [isMenuOpen]);

  const customStyles = {
    backgroundColor: theme === "custom" ? backgroundColor : undefined,
    color: theme === "custom" ? textColor : undefined,
    borderColor: theme === "custom" ? borderColor : undefined,
  };

  return (
    <>
      <AnimatePresence>
        {enablePageBlur && isMenuOpen && (
          <motion.div
            className="fixed inset-0 bg-black/30 backdrop-blur-md z-40"
            initial={{ 
              opacity: 0,
              backdropFilter: "blur(0px)"
            }}
            animate={{ 
              opacity: 1,
              backdropFilter: "blur(8px)"
            }}
            exit={{ 
              opacity: 0,
              backdropFilter: "blur(0px)"
            }}
            transition={{
              duration: 0.5,
              ease: "easeInOut"
            }}
          />
        )}
      </AnimatePresence>

      <motion.header
        className={cn("fixed top-4 left-4 z-50", className)}
        initial={false}
        animate={{
          top: isMobile ? compactTop : isSticky ? compactTop : initialTop,
          scale: isMobile ? 0.95 : 1,
        }}
        transition={{ 
          type: "spring",
          stiffness: 150,
          damping: 25,
          mass: 1.2,
          duration: 0.8
        }}
      >
        <motion.nav
          ref={navRef}
          className={cn(
            "flex justify-start items-center backdrop-blur-xl border shadow-lg bg-white/10 border-white/20 text-black px-6 overflow-hidden",
            {
              "sm:w-[70px] sm:h-[70px] sm:rounded-full px-0": isMobile,
            }
          )}
          animate={{
            height: isMobile ? 70 : isSticky ? 90 : 70,
            width: isMobile ? 70 : isSticky ? 90 : 'auto',
            borderRadius: 9999,
            minWidth: isMobile ? 70 : isSticky ? 90 : 600,
            boxShadow: isMobile || isSticky 
              ? "0 8px 32px rgba(31, 38, 135, 0.37)" 
              : "0 4px 16px rgba(31, 38, 135, 0.2)",
          }}
          transition={{ 
            type: "spring",
            stiffness: 120,
            damping: 20,
            mass: 1.0,
            duration: 1.0,
            boxShadow: { duration: 0.6, ease: "easeInOut" }
          }}
          style={{ 
            position: 'relative',
          }}
        >
          <div className="flex items-center space-x-2 flex-1">
            <AnimatePresence mode="wait">
              {!isMobile && !isSticky &&
                links.map((link, i) => (
                  <motion.a
                    key={link.id}
                    href={link.href}
                    onClick={(e) => handleLinkClick(link, e)}
                    data-magnetic
                    initial={{ 
                      opacity: 0, 
                      scale: 0.3,
                      y: -20,
                      filter: "blur(10px)"
                    }}
                    animate={{ 
                      opacity: 1, 
                      scale: 1,
                      y: 0,
                      filter: "blur(0px)"
                    }}
                    exit={{ 
                      opacity: 0, 
                      scale: 0.3,
                      y: 20,
                      filter: "blur(10px)"
                    }}
                    transition={{ 
                      type: "spring",
                      stiffness: 200,
                      damping: 20,
                      delay: i * 0.15,
                      duration: 0.8
                    }}
                    whileHover={{ 
                      scale: 1.03,
                      y: -1,
                      transition: { duration: 0.4 }
                    }}
                    whileTap={{ scale: 0.95 }}
                    className="px-3 py-2 text-sm font-medium text-black hover:text-gray-600 hover:bg-white/15 rounded-full transition-all duration-500 flex items-center space-x-2 whitespace-nowrap shadow-sm hover:shadow-md"
                  >
                    {link.icon && <span className="inline-block">{link.icon}</span>}
                    <span>{link.label}</span>
                  </motion.a>
                ))}
            </AnimatePresence>
          </div>

          <motion.button
            onClick={handleMenuToggle}
            data-magnetic
            className={cn(
              "absolute right-0 w-[60px] h-[60px] rounded-full outline-none border cursor-pointer text-black backdrop-blur-xl",
              "flex justify-center items-center backdrop-blur-xl border shadow-lg bg-white/10 border-white/20 text-black sm:w-[70px] sm:h-[70px] sm:rounded-full",
              {
                hidden: !isSticky && !isMobile,
                block: isMobile || isSticky,
              }
            )}
            style={{
              background: 'rgba(255, 255, 255, 0.15)',
              backdropFilter: 'blur(20px)',
              WebkitBackdropFilter: 'blur(20px)',
              border: '1px solid rgba(255, 255, 255, 0.25)',
              boxShadow: '0 4px 16px 0 rgba(31, 38, 135, 0.2)',
            }}
            initial={{ scale: 0, rotate: -180 }}
            animate={{ 
              scale: isMobile || isSticky ? 1 : 0,
              rotate: isMobile || isSticky ? 0 : -180,
              opacity: isMobile || isSticky ? 1 : 0
            }}
            transition={{ 
              type: "spring",
              stiffness: 180,
              damping: 18,
              delay: isMobile || isSticky ? 0.5 : 0,
              duration: 0.9
            }}
            whileHover={{ 
              scale: isMobile || isSticky ? 1.05 : 0,
              boxShadow: "0 6px 20px rgba(31, 38, 135, 0.3)",
              transition: { duration: 0.4 }
            }}
            whileTap={{ scale: 0.9 }}
          >
            {customHamburgerIcon || (
              <div className="flex flex-col items-center justify-center h-full w-full space-y-1">
                <span className="block w-4 h-0.5 bg-black"></span>
                <span className="block w-4 h-0.5 bg-black"></span>
                <span className="block w-4 h-0.5 bg-black"></span>
              </div>
            )}
          </motion.button>
        </motion.nav>
      </motion.header>

      <AnimatePresence>
        {isMenuOpen && (
          <motion.div
            className="fixed inset-0 z-40 flex items-center justify-center"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.4 }}
          >
            <motion.div
              className={cn(
                "p-8 rounded-3xl backdrop-blur-xl border w-11/12 max-w-sm shadow-2xl",
                themeStyles.text
              )}
              style={{
                background: 'rgba(255, 255, 255, 0.15)',
                backdropFilter: 'blur(25px)',
                WebkitBackdropFilter: 'blur(25px)',
                border: '1px solid rgba(255, 255, 255, 0.25)',
                boxShadow: '0 20px 40px rgba(31, 38, 135, 0.4)',
              }}
              initial={{ 
                opacity: 0, 
                scale: 0.8, 
                y: 50,
                filter: "blur(10px)"
              }}
              animate={{ 
                opacity: 1, 
                scale: 1, 
                y: 0,
                filter: "blur(0px)"
              }}
              exit={{ 
                opacity: 0, 
                scale: 0.8, 
                y: -50,
                filter: "blur(10px)"
              }}
              transition={{
                type: "spring",
                stiffness: 150,
                damping: 20,
                duration: 0.8
              }}
            >
              <div className="flex flex-col space-y-6">
                {links.map((link, i) => (
                  <motion.a
                    key={link.id}
                    href={link.href}
                    onClick={(e) => handleLinkClick(link, e)}
                    data-magnetic
                    className="font-bold text-lg tracking-wide lowercase hover:scale-105 transition-all duration-500 text-black p-3 rounded-xl hover:bg-white/10"
                    initial={{ 
                      opacity: 0, 
                      x: -30,
                      filter: "blur(5px)"
                    }}
                    animate={{ 
                      opacity: 1, 
                      x: 0,
                      filter: "blur(0px)"
                    }}
                    transition={{ 
                      delay: i * 0.15 + 0.3,
                      type: "spring",
                      stiffness: 200,
                      damping: 20
                    }}
                    whileHover={{ 
                      scale: 1.02,
                      x: 5,
                      transition: { duration: 0.4 }
                    }}
                    whileTap={{ scale: 0.95 }}
                  >
                    {link.icon && <span className="inline-block mr-3">{link.icon}</span>}
                    {link.label}
                  </motion.a>
                ))}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};

export default MorphingNavigation;