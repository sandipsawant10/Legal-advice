import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Upload, Calendar, Eye, Trash2 } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import { useToast, ToastContainer } from '../components/ui/Toast';
import { makeAuthenticatedRequest } from '../lib/auth';
import { API_ENDPOINTS } from '../config/api';
import { auth } from '../firebase';

const DocumentsPage = () => {
  const { toasts, removeToast, showSuccess, showError } = useToast();
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(null);

  useEffect(() => {
    const fetchDocuments = async () => {
      setLoading(true);
      try {
        console.log('🔍 FRONTEND - Fetching documents...');
        const response = await makeAuthenticatedRequest(API_ENDPOINTS.DOCUMENTS);
        console.log('🔍 FRONTEND - Raw response:', response);
        
        // Handle different response structures
        // The makeAuthenticatedRequest wraps the backend response in { ok: true, data: backendResponse }
        // Backend response structure: { message, user_id, data: { documents: [...] } }
        let documentsArray = [];
        if (response && response.data && response.data.data && response.data.data.documents) {
          documentsArray = response.data.data.documents;
          console.log('🔍 FRONTEND - Found documents in response.data.data.documents:', documentsArray.length);
        } else if (response && response.data && response.data.documents) {
          documentsArray = response.data.documents;
          console.log('🔍 FRONTEND - Found documents in response.data.documents:', documentsArray.length);
        } else if (response && Array.isArray(response.documents)) {
          documentsArray = response.documents;
          console.log('🔍 FRONTEND - Found documents in response.documents:', documentsArray.length);
        } else if (response && Array.isArray(response)) {
          documentsArray = response;
          console.log('🔍 FRONTEND - Found documents in response array:', documentsArray.length);
        } else {
          console.log('🔍 FRONTEND - No documents found in response structure');
          console.log('🔍 FRONTEND - Response structure:', Object.keys(response || {}));
          if (response && response.data) {
            console.log('🔍 FRONTEND - Response.data structure:', Object.keys(response.data || {}));
            if (response.data.data) {
              console.log('🔍 FRONTEND - Response.data.data structure:', Object.keys(response.data.data || {}));
            }
          }
        }
        
        if (Array.isArray(documentsArray) && documentsArray.length > 0) {
          console.log('🔍 FRONTEND - Processing documents:', documentsArray);
          const formattedDocs = documentsArray.map(doc => {
            console.log('🔍 FRONTEND - Processing doc:', doc);
            return {
              id: doc.filename || doc.doc_name || doc.id,
              name: doc.original_filename || doc.filename || doc.doc_name || 'Untitled Document',
              filename: doc.filename || doc.doc_name,
              uploadDate: doc.upload_timestamp || doc.timestamp ? 
                new Date(doc.upload_timestamp || doc.timestamp).toLocaleDateString() : 'N/A',
              sections: doc.sections ? doc.sections.length : 0,
              status: doc.file_url ? 'processed' : 'processing',
              fileUrl: doc.file_url,
            };
          });
          console.log('🔍 FRONTEND - Formatted docs:', formattedDocs);
          setDocuments(formattedDocs);
          showSuccess(`Successfully loaded ${formattedDocs.length} documents.`);
        } else {
          console.log('🔍 FRONTEND - Setting empty documents array');
          setDocuments([]);
        }
      } catch (error) {
        console.error('🔍 FRONTEND - Error fetching documents:', error);
        showError(`Failed to load documents: ${error.message}`);
        setDocuments([]);
      } finally {
        setLoading(false);
      }
    };

    fetchDocuments();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleDeleteDocument = async (docToDelete) => {
    if (!window.confirm(`Are you sure you want to delete "${docToDelete.name}"?`)) {
      return;
    }
    setDeleting(docToDelete.id);
    try {
      const user = JSON.parse(localStorage.getItem('user') || '{}');
      await makeAuthenticatedRequest(API_ENDPOINTS.DELETE_DOCUMENT, {
        method: 'DELETE',
        body: JSON.stringify({
          user_id: user.uid,
          filename: docToDelete.filename,
        }),
      });
      setDocuments(prev => prev.filter(doc => doc.id !== docToDelete.id));
      showSuccess(`Document "${docToDelete.name}" deleted.`);
    } catch (error) {
      console.error('Error deleting document:', error);
      showError(error.message || 'Failed to delete document.');
    } finally {
      setDeleting(null);
    }
  };

  const getStatusBadge = (status) => {
    if (status === 'processed') return <Badge variant="success">Processed</Badge>;
    if (status === 'processing') return <Badge variant="warning">Processing</Badge>;
    return <Badge variant="danger">Error</Badge>;
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center min-h-[60vh]">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white mx-auto mb-4"></div>
            <p className="text-white/70">Loading Your Documents...</p>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <>
      <Layout>
        <ToastContainer toasts={toasts} removeToast={removeToast} />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="flex justify-between items-center mb-8">
            <div>
              <h1 className="text-3xl font-bold text-white">Your Documents</h1>
              <p className="text-white/70">
                {documents.length > 0 ? `You have ${documents.length} documents.` : 'No documents found.'}
              </p>
            </div>
            <Link to="/upload">
              <Button className="flex items-center space-x-2">
                <Upload size={16} />
                <span>Upload New Document</span>
              </Button>
            </Link>
          </div>

          {documents.length === 0 ? (
            <Card className="text-center py-12">
                <FileText className="h-12 w-12 text-white/50 mx-auto mb-4" />
                <h3 className="text-xl font-semibold text-white">No Documents Yet</h3>
                <p className="text-white/70 mb-6">Click the button below to upload your first document.</p>
                <Link to="/upload">
                    <Button><Upload size={16} className="mr-2" />Upload Document</Button>
                </Link>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {documents.map((doc) => (
                <Card key={doc.id}>
                  <div className="flex items-start justify-between mb-4">
                    <FileText className="h-8 w-8 text-blue-400" />
                    {getStatusBadge(doc.status)}
                  </div>

                  <h3 className="font-semibold text-white mb-2 truncate" title={doc.name}>
                    {doc.name}
                  </h3>
                  
                  <div className="text-sm text-white/70 mb-4 flex items-center">
                    <Calendar size={14} className="mr-2" />
                    <span>Uploaded: {doc.uploadDate}</span>
                  </div>

                  <div className="flex flex-col space-y-2">
                    <Button 
                      variant="primary" 
                      onClick={() => window.open(doc.fileUrl, '_blank')}
                      disabled={!doc.fileUrl}
                    >
                      <Eye size={16} className="mr-2" />
                      View PDF
                    </Button>
                    <div className="flex space-x-2">
                      <Link to={`/query?document=${encodeURIComponent(doc.filename)}`} className="flex-1">
                        <Button variant="outline" className="w-full">Query</Button>
                      </Link>
                      <Button 
                        variant="danger-ghost" 
                        size="icon"
                        onClick={() => handleDeleteDocument(doc)}
                        disabled={deleting === doc.id}
                      >
                        {deleting === doc.id ? <div className="animate-spin rounded-full h-4 w-4 border-b-2"></div> : <Trash2 size={16} />}
                      </Button>
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      </Layout>
    </>
  );
};

export default DocumentsPage;