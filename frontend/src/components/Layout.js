import React from 'react';
import WaveBackground from './WaveBackground';
import Header from './Header';

const Layout = ({ children, showHeader = true }) => {
  return (
    <div className="min-h-screen relative">
      <WaveBackground className="fixed inset-0 z-0" backdropBlurAmount="sm" />
      <div className="relative z-10 min-h-screen">
        {showHeader && <Header />}
        <main className="flex-1">
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout;