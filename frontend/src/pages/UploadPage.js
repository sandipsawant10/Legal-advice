import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileText, X, CheckCircle, AlertCircle } from 'lucide-react';
import Layout from '../components/Layout';
import Card from '../components/ui/Card';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
<<<<<<< HEAD
import FixedButton from '../components/ui/FixedButton';
import { useToast, ToastContainer } from '../components/ui/Toast';
import { makeAuthenticatedFileUpload } from '../lib/auth';
import { API_ENDPOINTS } from '../config/api';

const UploadPage = () => {
  console.log('UploadPage component mounted');
  const navigate = useNavigate();
  const { toasts, removeToast, showSuccess, showError } = useToast();
=======
import { useToast, ToastContainer } from '../components/ui/Toast';
import axios from 'axios';

const UploadPage = () => {
  const navigate = useNavigate();
  const { toasts, addToast, removeToast, showSuccess, showError, showWarning } = useToast();
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
  const fileInputRef = useRef(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [documentName, setDocumentName] = useState('');
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
<<<<<<< HEAD
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const handleFileSelect = (selectedFile) => {
    console.log('handleFileSelect called with:', selectedFile);
=======

  const handleFileSelect = (selectedFile) => {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    if (selectedFile && selectedFile.type === 'application/pdf') {
      if (selectedFile.size > 5 * 1024 * 1024) { // 5MB limit
        setError('File size must be less than 5MB');
        showError('File size must be less than 5MB');
        return;
      }
      setSelectedFile(selectedFile);
      setDocumentName(selectedFile.name.replace('.pdf', ''));
      setError('');
<<<<<<< HEAD
      console.log('File selected successfully:', selectedFile.name);
    } else {
      console.log('Invalid file type or no file selected');
=======
    } else {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
      setError('Please select a valid PDF file');
      showError('Please select a valid PDF file');
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
<<<<<<< HEAD
    console.log('File dropped');
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    const droppedFile = e.dataTransfer.files[0];
    handleFileSelect(droppedFile);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const removeFile = () => {
    setSelectedFile(null);
    setDocumentName('');
    setError('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleUpload = async () => {
<<<<<<< HEAD
    console.log('Upload button clicked');
    console.log('Selected file:', selectedFile);
    console.log('Document name:', documentName);
    
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    if (!selectedFile || !documentName.trim()) {
      setError('Please select a file and enter a document name');
      return;
    }

<<<<<<< HEAD
=======
    const token = localStorage.getItem('token');
    if (!token) {
      setError('Authentication required. Please log in again.');
      return;
    }

>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    setUploading(true);
    setError('');
    setUploadProgress(0);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('doc_name', documentName.trim());

<<<<<<< HEAD
      console.log('FormData created, making upload request...');

      // Simulate progress for user feedback since fetch doesn't support onUploadProgress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => Math.min(prev + 10, 90));
      }, 500);

      const response = await makeAuthenticatedFileUpload(API_ENDPOINTS.UPLOAD_DOCUMENT, formData);
      
      clearInterval(progressInterval);
      setUploadProgress(100);

      if (response.ok) {
        await response.json(); // Parse response but don't store unused data
=======
      const response = await axios.post('http://localhost:8001/upload_document', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          'Authorization': `Bearer ${token}`
        },
        onUploadProgress: (progressEvent) => {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          setUploadProgress(progress);
        },
        timeout: 300000 // 5 minute timeout for large files
      });

      if (response.data) {
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        setSuccess(true);
        setUploadProgress(100);
        showSuccess('Document uploaded successfully!');
        setTimeout(() => {
          navigate('/documents');
        }, 2000);
      } else {
<<<<<<< HEAD
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Upload failed');
=======
        throw new Error('Upload completed but no response data received');
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
      }
    } catch (err) {
      console.error('Upload error:', err);
      
<<<<<<< HEAD
      if (err.message === 'Authentication failed') {
        // Authentication utility already handles logout and redirect
        const errorMsg = 'Authentication expired. Please log in again.';
        setError(errorMsg);
        showError(errorMsg);
      } else {
        const errorMsg = err.message || 'Upload failed. Please try again.';
=======
      if (err.code === 'ECONNABORTED') {
        const errorMsg = 'Upload timeout. Please try again with a smaller file.';
        setError(errorMsg);
        showError(errorMsg);
      } else if (err.response?.status === 401) {
        const errorMsg = 'Authentication expired. Please log in again.';
        setError(errorMsg);
        showError(errorMsg);
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        setTimeout(() => navigate('/login'), 2000);
      } else if (err.response?.status === 413) {
        const errorMsg = 'File too large. Please select a file smaller than 5MB.';
        setError(errorMsg);
        showError(errorMsg);
      } else {
        const errorMsg = err.response?.data?.detail || err.message || 'Upload failed. Please try again.';
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        setError(errorMsg);
        showError(errorMsg);
      }
    } finally {
      setUploading(false);
    }
  };

  if (success) {
    return (
<<<<<<< HEAD
      <>
        <FixedButton 
          isMenuOpen={isMenuOpen} 
          onClick={() => setIsMenuOpen(!isMenuOpen)} 
        />
        <Layout>
          <div className="max-w-2xl mx-auto px-4 py-16">
            <Card className="text-center">
              <div className="flex justify-center mb-4">
                <div className="p-4 rounded-full bg-green-500/20">
                  <CheckCircle className="h-12 w-12 text-green-300" />
                </div>
              </div>
              <h2 className="text-2xl font-bold text-white mb-2">Upload Successful!</h2>
              <p className="text-white/70 mb-6">
                Your document has been uploaded and is being processed. You'll be redirected to the documents page.
              </p>
              <Button onClick={() => navigate('/documents')}>
                View Documents
              </Button>
            </Card>
          </div>
        </Layout>
      </>
=======
      <Layout>
        <div className="max-w-2xl mx-auto px-4 py-16">
          <Card className="text-center">
            <div className="flex justify-center mb-4">
              <div className="p-4 rounded-full bg-green-500/20">
                <CheckCircle className="h-12 w-12 text-green-300" />
              </div>
            </div>
            <h2 className="text-2xl font-bold text-white mb-2">Upload Successful!</h2>
            <p className="text-white/70 mb-6">
              Your document has been uploaded and is being processed. You'll be redirected to the documents page.
            </p>
            <Button onClick={() => navigate('/documents')}>
              View Documents
            </Button>
          </Card>
        </div>
      </Layout>
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    );
  }

  return (
<<<<<<< HEAD
    <>
      <FixedButton 
        isMenuOpen={isMenuOpen} 
        onClick={() => setIsMenuOpen(!isMenuOpen)} 
      />
      <Layout>
=======
    <Layout>
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
      <div className="max-w-2xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Upload Document</h1>
          <p className="text-white/70">
            Upload your insurance policy document for AI-powered analysis
          </p>
        </div>

        <Card>
          <div className="space-y-6">
            {/* File Upload Area */}
            <div
              className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                selectedFile
                  ? 'border-green-400/50 bg-green-500/10'
                  : 'border-white/30 hover:border-white/50'
              }`}
              onDrop={handleDrop}
              onDragOver={handleDragOver}
            >
              {selectedFile ? (
                <div className="space-y-4">
                  <div className="flex justify-center">
                    <div className="p-3 rounded-full bg-green-500/20">
                      <FileText className="h-8 w-8 text-green-300" />
                    </div>
                  </div>
                  <div>
                    <p className="text-white font-medium">{selectedFile.name}</p>
                    <p className="text-white/70 text-sm">
                      {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                    </p>
                  </div>
                  <Button variant="outline" size="sm" onClick={removeFile}>
                    <X size={16} className="mr-2" />
                    Remove File
                  </Button>
                </div>
              ) : (
                <div className="space-y-4">
                  <div className="flex justify-center">
                    <div className="p-3 rounded-full bg-white/10">
                      <Upload className="h-8 w-8 text-white/70" />
                    </div>
                  </div>
                  <div>
                    <p className="text-white font-medium mb-2">
                      Drop your PDF file here, or click to browse
                    </p>
                    <p className="text-white/70 text-sm">
                      Maximum file size: 5MB
                    </p>
                  </div>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf"
                    onChange={(e) => handleFileSelect(e.target.files[0])}
                    className="hidden"
                  />
                  <Button
                    variant="outline"
<<<<<<< HEAD
                    onClick={() => {
                      console.log('Browse Files button clicked');
                      fileInputRef.current?.click();
                    }}
=======
                    onClick={() => fileInputRef.current?.click()}
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
                  >
                    Browse Files
                  </Button>
                </div>
              )}
            </div>

            {/* Document Name Input */}
            <Input
              label="Document Name"
              value={documentName}
              onChange={(e) => setDocumentName(e.target.value)}
              placeholder="Enter a name for your document"
              required
            />

            {/* Upload Progress */}
            {uploading && (
              <div className="space-y-2">
                <div className="flex justify-between text-sm text-white/70">
                  <span>Uploading...</span>
                  <span>{uploadProgress}%</span>
                </div>
                <div className="w-full bg-white/20 rounded-full h-2">
                  <div
                    className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${uploadProgress}%` }}
                  ></div>
                </div>
              </div>
            )}

            {/* Error Message */}
            {error && (
              <div className="flex items-center space-x-2 text-red-300 bg-red-500/10 border border-red-400/20 rounded-lg p-3">
                <AlertCircle size={16} />
                <span className="text-sm">{error}</span>
              </div>
            )}

            {/* Upload Button */}
            <Button
<<<<<<< HEAD
              onClick={() => {
                console.log('Upload button clicked - selectedFile:', !!selectedFile, 'documentName:', documentName.trim(), 'uploading:', uploading);
                handleUpload();
              }}
=======
              onClick={handleUpload}
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
              disabled={!selectedFile || !documentName.trim() || uploading}
              loading={uploading}
              className="w-full"
            >
              {uploading ? 'Uploading...' : 'Upload Document'}
            </Button>
          </div>
        </Card>

        {/* Upload Guidelines */}
        <Card className="mt-6">
          <h3 className="text-lg font-semibold text-white mb-4">Upload Guidelines</h3>
          <div className="space-y-3 text-white/70 text-sm">
            <div className="flex items-start space-x-2">
              <CheckCircle size={16} className="text-green-400 mt-0.5 flex-shrink-0" />
              <span>Only PDF files are supported</span>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle size={16} className="text-green-400 mt-0.5 flex-shrink-0" />
              <span>Maximum file size is 5MB</span>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle size={16} className="text-green-400 mt-0.5 flex-shrink-0" />
              <span>Ensure the document text is clear and readable</span>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle size={16} className="text-green-400 mt-0.5 flex-shrink-0" />
              <span>Processing typically takes 1-5 minutes depending on document size</span>
            </div>
          </div>
        </Card>
      </div>
      <ToastContainer toasts={toasts} removeToast={removeToast} />
<<<<<<< HEAD
      </Layout>
    </>
=======
    </Layout>
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
  );
};

export default UploadPage;