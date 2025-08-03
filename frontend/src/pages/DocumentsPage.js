import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Upload, Calendar, Eye, Trash2 } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import FixedButton from '../components/ui/FixedButton';
import { useToast, ToastContainer } from '../components/ui/Toast';
import { makeAuthenticatedRequest } from '../lib/auth';
import { API_ENDPOINTS } from '../config/api';

const DocumentsPage = () => {
  const { toasts, addToast, removeToast, showSuccess, showError, showWarning } = useToast();
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(null);
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    try {
      const user = JSON.parse(localStorage.getItem('user') || '{}');
      
      if (!user.uid) {
        setDocuments([]);
        return;
      }

      // Fetch documents from Firestore via backend with automatic token refresh
      const response = await makeAuthenticatedRequest(`${API_ENDPOINTS.DOCUMENTS}?user_id=${user.uid}`);

      if (response.data && response.data.documents) {
        const formattedDocs = response.data.documents.map((doc, index) => {
          let uploadDate;
          try {
            uploadDate = doc.timestamp ? new Date(doc.timestamp).toISOString().split('T')[0] : new Date().toISOString().split('T')[0];
          } catch (error) {
            console.warn('Invalid timestamp format for document:', doc.doc_name, doc.timestamp);
            uploadDate = new Date().toISOString().split('T')[0];
          }
          
          return {
            id: index + 1,
            name: doc.doc_name,
            uploadDate: uploadDate,
            size: `${(Math.random() * 3 + 1).toFixed(1)} MB`, // Simulated size
            status: doc.sections && doc.sections.length > 0 ? 'processed' : 'processing',
            sections: doc.sections ? doc.sections.length : 0
          };
        });
        setDocuments(formattedDocs);
      } else {
        // Fallback to empty array if API fails
        setDocuments([]);
      }
    } catch (error) {
      console.error('Error fetching documents:', error);
      // Fallback to empty array on error
      setDocuments([]);
      showError('Failed to load documents. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDocument = async (docName) => {
    if (!window.confirm(`Are you sure you want to delete "${docName}"? This action cannot be undone.`)) {
      return;
    }

    setDeleting(docName);
    try {
      const user = JSON.parse(localStorage.getItem('user') || '{}');

      const response = await makeAuthenticatedRequest(API_ENDPOINTS.DELETE_DOCUMENT, {
        method: 'DELETE',
        body: JSON.stringify({
          user_id: user.uid,
          doc_name: docName
        })
      });

      // Remove document from local state
      setDocuments(prev => prev.filter(doc => doc.name !== docName));
      showSuccess(`Document "${docName}" deleted successfully`);
    } catch (error) {
      console.error('Error deleting document:', error);
      showError(error.message || 'Network error. Please check your connection and try again.');
    } finally {
      setDeleting(null);
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'processed':
        return <Badge variant="success">Processed</Badge>;
      case 'processing':
        return <Badge variant="warning">Processing</Badge>;
      case 'failed':
        return <Badge variant="danger">Failed</Badge>;
      default:
        return <Badge variant="default">Unknown</Badge>;
    }
  };

  if (loading) {
    return (
      <>
        <FixedButton 
          isOpen={isMenuOpen}
          onClick={() => setIsMenuOpen(!isMenuOpen)}
        />
        <Layout>
          <div className="flex items-center justify-center min-h-[60vh]">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
          </div>
        </Layout>
      </>
    );
  }

  return (
    <>
      <FixedButton 
        isOpen={isMenuOpen}
        onClick={() => setIsMenuOpen(!isMenuOpen)}
      />
      <Layout>
      <ToastContainer toasts={toasts} removeToast={removeToast} />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">Documents</h1>
            <p className="text-white/70">Manage your insurance policy documents</p>
          </div>
          <Link to="/upload">
            <Button className="flex items-center space-x-2">
              <Upload size={16} />
              <span>Upload Document</span>
            </Button>
          </Link>
        </div>

        {/* Documents Grid */}
        {documents.length === 0 ? (
          <Card className="text-center py-12">
            <div className="flex justify-center mb-4">
              <div className="p-4 rounded-full bg-white/10">
                <FileText className="h-12 w-12 text-white/50" />
              </div>
            </div>
            <h3 className="text-xl font-semibold text-white mb-2">No documents uploaded</h3>
            <p className="text-white/70 mb-6">
              Upload your first insurance policy document to get started.
            </p>
            <Link to="/upload">
              <Button>
                <Upload size={16} className="mr-2" />
                Upload Document
              </Button>
            </Link>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {documents.map((doc) => (
              <Card key={doc.id} className="hover:scale-105 transition-transform">
                <div className="flex items-start justify-between mb-4">
                  <div className="p-3 rounded-full bg-blue-500/20">
                    <FileText className="h-6 w-6 text-blue-300" />
                  </div>
                  {getStatusBadge(doc.status)}
                </div>

                <h3 className="font-semibold text-white mb-2 truncate">{doc.name}</h3>
                
                <div className="space-y-2 text-sm text-white/70 mb-4">
                  <div className="flex items-center space-x-2">
                    <Calendar size={14} />
                    <span>Uploaded: {new Date(doc.uploadDate).toLocaleDateString()}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Size: {doc.size}</span>
                    <span>Sections: {doc.sections}</span>
                  </div>
                </div>

                <div className="flex space-x-2">
                  <Button variant="outline" size="sm" className="flex-1">
                    <Eye size={14} className="mr-1" />
                    View
                  </Button>
                  <Button 
                    variant="ghost" 
                    size="sm"
                    onClick={() => handleDeleteDocument(doc.name)}
                    disabled={deleting === doc.name}
                  >
                    {deleting === doc.name ? (
                      <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-red-400"></div>
                    ) : (
                      <Trash2 size={14} />
                    )}
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        )}

        {/* Upload Instructions */}
        <Card className="mt-8">
          <h3 className="text-lg font-semibold text-white mb-4">Upload Guidelines</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-white/70">
            <div>
              <h4 className="font-medium text-white mb-2">Supported Formats</h4>
              <ul className="space-y-1 text-sm">
                <li>• PDF files only</li>
                <li>• Maximum file size: 5MB</li>
                <li>• Clear, readable text</li>
              </ul>
            </div>
            <div>
              <h4 className="font-medium text-white mb-2">Processing Time</h4>
              <ul className="space-y-1 text-sm">
                <li>• Small documents: 1-2 minutes</li>
                <li>• Large documents: 3-5 minutes</li>
                <li>• You'll be notified when complete</li>
              </ul>
            </div>
          </div>
        </Card>
      </div>
      </Layout>
    </>
  );
};

export default DocumentsPage;