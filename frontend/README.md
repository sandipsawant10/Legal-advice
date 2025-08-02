# InsureBuddy Frontend

A modern React frontend for the InsureBuddy AI insurance assistant application.

## Features

- **Beautiful UI**: Glass morphism design with animated wave background
- **Authentication**: Secure login with Firebase integration
- **Document Management**: Upload and manage insurance documents
- **AI Query Interface**: Ask questions about your insurance policies
- **Query History**: View and search through previous queries
- **Profile Management**: Manage user account and preferences
- **Responsive Design**: Works seamlessly on desktop and mobile

## Tech Stack

- **React 18**: Modern React with hooks
- **React Router DOM**: Client-side routing
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client for API calls
- **Lucide React**: Beautiful icon library
- **WebGL**: Custom animated background

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- npm or yarn

### Installation

1. Install dependencies:
```bash
npm install
```

2. Start the development server:
```bash
npm start
```

3. Open [http://localhost:3000](http://localhost:3000) to view it in the browser.

## Project Structure

```
src/
├── components/
│   ├── ui/           # Reusable UI components
│   ├── Layout.js     # Main layout wrapper
│   ├── Header.js     # Navigation header
│   ├── ProtectedRoute.js # Route protection
│   └── WaveBackground.js # Animated background
├── pages/
│   ├── LoginPage.js
│   ├── DashboardPage.js
│   ├── DocumentsPage.js
│   ├── UploadPage.js
│   ├── QueryPage.js
│   ├── QueryHistoryPage.js
│   └── ProfilePage.js
├── App.js           # Main app component
├── index.js         # Entry point
└── index.css        # Global styles
```

## API Integration

The frontend connects to the FastAPI backend running on `http://localhost:8000` with the following endpoints:

- `POST /login` - User authentication
- `POST /upload_document` - Document upload
- `POST /process_query` - Query processing
- `GET /history` - Query history

## Available Scripts

- `npm start` - Runs the app in development mode
- `npm run build` - Builds the app for production
- `npm test` - Launches the test runner
- `npm run eject` - Ejects from Create React App

## Environment Variables

Create a `.env` file in the root directory:

```
REACT_APP_API_URL=http://localhost:8000
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request