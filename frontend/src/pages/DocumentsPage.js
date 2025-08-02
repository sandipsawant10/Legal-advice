import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Upload, Calendar, Eye, Trash2 } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';

const DocumentsPage = () => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    try {
      // Simulate documents data
      setDocuments([
        {
          id: 1,
          name: 'Vehicle Insurance Policy',
          uploadDate: '2024-01-15',
          size: '2.4 MB',
          status: 'processed',
          sections: 12
        },
        {
          id: 2,
          name: 'Health Insurance Policy',
          uploadDate: '2024-01-10',
          size: '1.8 MB',
          status: 'processed',
          sections: 8
        },
        {
          id: 3,
          name: 'Home Insurance Policy',
          uploadDate: '2024-01-05',
          size: '3.1 MB',
          status: 'processing',
          sections: 0
        }
      ]);
    } catch (error) {
      console.error('Error fetching documents:', error);
    } finally {
      setLoading(false);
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
      <Layout>
        <div className="flex items-center justify-center min-h-[60vh]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">Documents</h1>
            <p className="text-white/70">Manage your insurance policy documents</p>
          </div>
          <Link to="/documents/upload">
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
            <Link to="/documents/upload">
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
                  <Button variant="ghost" size="sm">
                    <Trash2 size={14} />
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
  );
};

export default DocumentsPage;