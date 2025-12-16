'use client';

import React, { useState, useCallback, useRef, useEffect } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, File, AlertCircle, CheckCircle, Info, X, Loader2, FileCode, Home, ChevronRight } from 'lucide-react';
import toast from 'react-hot-toast';
import { api } from '../utils/api';

interface DocumentUploadProps {
  supabase: any;
  userId: string;
  onUploadComplete: () => void;
}

export default function DocumentUpload({ supabase, userId, onUploadComplete }: DocumentUploadProps) {
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [showGuidance, setShowGuidance] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  // Micro-animation: Fade-in on page load
  useEffect(() => {
    setIsLoaded(true);
  }, []);

  const onDrop = useCallback(async (acceptedFiles: File[], rejectedFiles: any[]) => {
    // Clear previous errors
    setError(null);
    
    // Handle rejected files (invalid type)
    if (rejectedFiles.length > 0) {
      const rejectedFile = rejectedFiles[0];
      setError(`Unsupported file type. Please upload JSON, YAML, PDF, or Markdown files.`);
      return;
    }

    // Validate file size (10MB limit)
    const maxSize = 10 * 1024 * 1024; // 10MB in bytes
    const oversizedFiles = acceptedFiles.filter(file => file.size > maxSize);
    
    if (oversizedFiles.length > 0) {
      setError(`File size exceeds 10MB limit. Please upload smaller files.`);
      return;
    }

    // Show selected files for feedback
    setSelectedFiles(acceptedFiles);
    setUploading(true);
    setUploadProgress(0);

    try {
      for (const file of acceptedFiles) {
        // Validate file type
        const allowedTypes = ['.yaml', '.yml', '.json', '.pdf', '.md', '.markdown'];
        const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));
        
        if (!allowedTypes.includes(fileExtension)) {
          setError(`File type ${fileExtension} not supported. Please upload JSON, YAML, PDF, or Markdown.`);
          setUploading(false);
          return;
        }

        // Determine document type
        const docTypeMap: { [key: string]: string } = {
          '.yaml': 'openapi', '.yml': 'openapi', '.json': 'openapi',
          '.pdf': 'pdf', '.md': 'markdown', '.markdown': 'markdown'
        };
        const docType = docTypeMap[fileExtension];

        // Upload to backend
        const formData = new FormData();
        formData.append('file', file);
        formData.append('user_id', userId);
        formData.append('version', ''); // Optional version field

        const result = await api.uploadDocument(formData);
        toast.success(`${file.name} uploaded successfully!`);
        setUploadProgress((prev) => prev + (100 / acceptedFiles.length));
      }

      // Clear selected files after successful upload
      setTimeout(() => {
        setSelectedFiles([]);
        onUploadComplete();
      }, 1000);
    } catch (error) {
      console.error('Upload error:', error);
      setError('Upload failed. Please try again.');
      setSelectedFiles([]);
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  }, [userId, onUploadComplete]);

  const handleBrowseClick = () => {
    fileInputRef.current?.click();
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    // HCI: Full keyboard navigation support
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      if (!uploading) {
        handleBrowseClick();
      }
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/json': ['.json'],
      'application/x-yaml': ['.yaml', '.yml'],
      'application/pdf': ['.pdf'],
      'text/markdown': ['.md', '.markdown'],
      'text/plain': ['.md', '.markdown']
    },
    multiple: true,
    maxSize: 10 * 1024 * 1024, // 10MB
    noClick: false,
    noKeyboard: false
  });

  // Get input props and attach ref
  const inputProps = getInputProps();
  const inputRef = (node: HTMLInputElement | null) => {
    fileInputRef.current = node;
    // Call the original ref callback if it exists
    if (typeof inputProps.ref === 'function') {
      inputProps.ref(node);
    } else if (inputProps.ref) {
      (inputProps.ref as React.MutableRefObject<HTMLInputElement | null>).current = node;
    }
  };

  return (
    <div className="p-6 bg-[#fafafa] min-h-screen">
      <div className="max-w-[720px] mx-auto">
        {/* Minimalistic breadcrumb-style header */}
        <nav className="mb-6 flex items-center gap-2 text-sm text-gray-500" aria-label="Breadcrumb">
          <Home size={14} className="text-gray-400" />
          <ChevronRight size={14} className="text-gray-400" />
          <span className="text-gray-900 font-medium">Upload</span>
        </nav>

        {/* Subtle card-based layout with soft shadow */}
        <div 
          className={`bg-white rounded-xl shadow-sm border border-gray-100 p-8 transition-opacity duration-200 ${
            isLoaded ? 'opacity-100' : 'opacity-0'
          }`}
        >
          {/* HCI: Improved Visual Hierarchy - Section 1: Page Title + Contextual Help */}
          <div className="text-center mb-8 pb-6 border-b border-gray-200">
            <h2 className="text-4xl font-extrabold text-gray-900 mb-3 leading-tight">Upload Documents</h2>
            <p className="text-base text-gray-500 mb-4 leading-relaxed">
              Upload API specifications, SDK manuals, or documentation files to start asking questions
            </p>
          
          {/* HCI: Progressive Disclosure - Micro-guidance tooltip */}
          <div className="inline-block">
            <button
              onClick={() => setShowGuidance(!showGuidance)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  setShowGuidance(!showGuidance);
                }
              }}
              className="flex items-center gap-2 text-sm text-blue-600 hover:text-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 rounded px-2 py-1 transition-all duration-150"
              aria-expanded={showGuidance}
              aria-label="Toggle upload guidance information"
            >
              <Info size={16} />
              <span>Need help getting started?</span>
            </button>
            {showGuidance && (
              <div className="mt-3 p-4 bg-blue-50 rounded-lg text-left max-w-md mx-auto border border-blue-200">
                <p className="text-sm text-gray-700">
                  💡 You can upload API specifications, SDK manuals, or any developer documentation to start asking questions. 
                  Supported formats include OpenAPI (YAML/JSON), PDF documents, and Markdown files.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* HCI: Improved Visual Hierarchy - Section 2: Upload Drop Zone */}
        <div className="mb-8">
          {/* HCI: Error State - Inline error feedback */}
          {error && (
            <div 
              className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3 transition-opacity duration-200"
              role="alert"
              aria-live="polite"
            >
              <AlertCircle size={20} className="text-red-600 mt-0.5 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-sm font-medium text-red-800">{error}</p>
              </div>
              <button
                onClick={() => setError(null)}
                className="text-red-600 hover:text-red-800 focus:outline-none focus:ring-2 focus:ring-red-500 rounded transition-colors duration-150"
                aria-label="Dismiss error message"
              >
                <X size={16} />
              </button>
            </div>
          )}

          {/* HCI: Affordance + Feedback - Enhanced Upload Box with improved iconography */}
          <div
            {...getRootProps()}
            onKeyDown={handleKeyDown}
            className={`border-2 border-dashed rounded-lg p-12 text-center transition-all duration-200 ${
              isDragActive
                ? 'border-blue-500 bg-blue-50 shadow-lg shadow-blue-200/50'
                : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
            } ${uploading ? 'pointer-events-none opacity-60' : 'cursor-pointer focus-within:ring-2 focus-within:ring-blue-500 focus-within:ring-offset-2'}`}
            role="button"
            tabIndex={uploading ? -1 : 0}
            aria-label="File Upload Area"
            aria-describedby="upload-instructions"
          >
            <input {...inputProps} ref={inputRef} />
            
            <div className="flex flex-col items-center">
              {uploading ? (
                <>
                  {/* HCI: Perceived Performance - Improved Loading State */}
                  <Loader2 size={48} className="text-blue-600 mb-4 animate-spin" />
                  <p className="text-lg font-semibold text-gray-900 mb-2">Processing your document…</p>
                  <div className="w-full max-w-xs bg-gray-200 rounded-full h-2.5 mb-3">
                    <div
                      className="bg-blue-600 h-2.5 rounded-full transition-all duration-300"
                      style={{ width: `${uploadProgress}%` }}
                      aria-valuenow={uploadProgress}
                      aria-valuemin={0}
                      aria-valuemax={100}
                      role="progressbar"
                    ></div>
                  </div>
                  <p className="text-sm text-gray-600">{Math.round(uploadProgress)}% complete</p>
                </>
              ) : selectedFiles.length > 0 ? (
                <>
                  {/* HCI: Immediate Feedback - Success State with File Preview */}
                  <CheckCircle size={48} className="text-green-600 mb-4" />
                  <p className="text-lg font-semibold text-gray-900 mb-2">Files selected successfully!</p>
                  <div className="mt-3 space-y-2 w-full max-w-md">
                    {selectedFiles.map((file, index) => (
                      <div key={index} className="flex items-center gap-2 p-2 bg-green-50 rounded border border-green-200">
                        <FileText size={16} className="text-green-600" />
                        <span className="text-sm text-gray-700 flex-1 text-left truncate">{file.name}</span>
                        <span className="text-xs text-gray-500">{(file.size / 1024).toFixed(1)} KB</span>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <>
                  {/* HCI: Affordance - Clear visual cues with improved iconography (10-15% larger) */}
                  <Upload size={56} className={`mb-5 transition-colors duration-200 ${isDragActive ? 'text-blue-600' : 'text-gray-400'}`} />
                  <p className="text-lg font-semibold text-gray-900 mb-2 leading-relaxed">
                    {isDragActive ? 'Drop to upload your file(s)' : 'Drag & drop files here'}
                  </p>
                  <p className="text-gray-600 mb-6">or</p>
                  
                  {/* HCI: Secondary Action - Browse Files Button with micro-animation */}
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleBrowseClick();
                    }}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        e.stopPropagation();
                        handleBrowseClick();
                      }
                    }}
                    className="px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-all duration-200 hover:shadow-md"
                    aria-label="Browse and select files"
                  >
                    Browse Files
                  </button>
                  
                  <p id="upload-instructions" className="sr-only">
                    Use drag and drop or click the Browse Files button to select files. Supported formats: JSON, YAML, PDF, and Markdown.
                  </p>
                </>
              )}
            </div>
          </div>
        </div>

        {/* HCI: Improved Visual Hierarchy - Section 3: Supported Formats */}
        <div className="mt-8 pt-6 border-t border-gray-200">
          <h3 className="text-xl font-semibold text-gray-900 mb-5 flex items-center gap-2 leading-relaxed">
            <CheckCircle size={20} className="text-green-600" />
            Supported Formats
          </h3>
          
          {/* HCI: Recognition over Recall - Premium pill-style badges with uniform spacing */}
          <div className="flex flex-wrap gap-3 mb-5">
            <div className="flex items-center gap-2.5 px-5 py-2.5 bg-gray-50 border border-gray-200 rounded-full shadow-sm hover:shadow-md hover:bg-white transition-all duration-200">
              <FileCode size={18} className="text-blue-600" />
              <span className="text-sm font-medium text-gray-900">OpenAPI</span>
              <span className="text-xs text-gray-500">(.yaml, .yml, .json)</span>
            </div>
            <div className="flex items-center gap-2.5 px-5 py-2.5 bg-gray-50 border border-gray-200 rounded-full shadow-sm hover:shadow-md hover:bg-white transition-all duration-200">
              <File size={18} className="text-red-600" />
              <span className="text-sm font-medium text-gray-900">PDF</span>
              <span className="text-xs text-gray-500">(.pdf)</span>
            </div>
            <div className="flex items-center gap-2.5 px-5 py-2.5 bg-gray-50 border border-gray-200 rounded-full shadow-sm hover:shadow-md hover:bg-white transition-all duration-200">
              <FileText size={18} className="text-green-600" />
              <span className="text-sm font-medium text-gray-900">Markdown</span>
              <span className="text-xs text-gray-500">(.md, .markdown)</span>
            </div>
          </div>
          
          {/* HCI: Recognition over Recall - Max file size prominently displayed */}
          <p className="text-sm text-gray-600 leading-relaxed">
            <span className="font-medium">Max file size: 10MB</span>
          </p>
        </div>

        {/* HCI: Progressive Disclosure - Tips section (kept but refined) */}
        <div className="mt-6 bg-yellow-50 rounded-lg p-4 border border-yellow-200">
          <div className="flex items-start gap-3">
            <AlertCircle size={20} className="text-yellow-600 mt-0.5 flex-shrink-0" />
            <div>
              <h4 className="font-medium text-gray-900 mb-1 leading-relaxed">Upload Tips</h4>
              <ul className="text-sm text-gray-700 space-y-1 leading-relaxed">
                <li>• Files are processed asynchronously - you'll be notified when ready</li>
                <li>• For OpenAPI specs, ensure they follow the 3.x specification</li>
                <li>• PDFs should be text-based (not scanned images)</li>
              </ul>
            </div>
          </div>
        </div>
        </div>
      </div>
    </div>
  );
} 