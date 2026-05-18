'use client';

import { useState, useEffect, useRef } from 'react';
import { Upload, Send, FileText, Loader2, X, MessageSquare } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Label } from '@/components/ui/label';
import ReactMarkdown from 'react-markdown';

interface Document {
  id: string;
  title: string;
  file_type: string;
  status: string;
}

interface Message {
  id: string;
  role: string;
  content: string;
  sources?: Array<{ content: string; page_number: number | null }>;
}

const API_URL = 'http://localhost:8000';

function formatMessageContent(content: string): string {
  if (!content) return '';
  
  let formatted = content;

  formatted = formatted.replace(/^### (.+)$/gm, '### $1');
  formatted = formatted.replace(/^## (.+)$/gm, '## $1');
  formatted = formatted.replace(/^# (.+)$/gm, '# $1');

  formatted = formatted.replace(/^(\d+\.)\s+(.+)$/gm, '- $2');

  formatted = formatted.replace(/`([^`]+)`/g, '`$1`');

  formatted = formatted.replace(/^[-*]\s+(.+)$/gm, '- $1');

  formatted = formatted.replace(/(Error|Warning|Info|Tip|NOTE):/gi, '**$1:**');

  formatted = formatted.replace(/^(Name:|Namespace:|Status:|Type:|Reason:|Message:|Age:)\s*(.*)$/gm, '**$1** $2');

  formatted = formatted.replace(/\n{3,}/g, '\n\n');

  return formatted;
}

function LoadingScreen() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
      <div className="text-center">
        <Loader2 className="h-12 w-12 text-purple-400 animate-spin mx-auto mb-4" />
        <p className="text-white/70">Loading RAG Assistant...</p>
      </div>
    </div>
  );
}

export default function Home() {
  const [mounted, setMounted] = useState(false);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadDocuments = async () => {
    try {
      const res = await fetch(`${API_URL}/api/v1/documents`);
      const data = await res.json();
      setDocuments(data.documents || []);
    } catch (e) {
      console.error('Failed to load documents:', e);
    }
  };

  const loadConversations = async () => {
    try {
      const res = await fetch(`${API_URL}/api/v1/chat/conversations`);
      if (res.ok) {
        const data = await res.json();
        if (data.conversations?.length > 0) {
          const res2 = await fetch(`${API_URL}/api/v1/chat/conversations/${data.conversations[0].id}`);
          const data2 = await res2.json();
          setMessages(data2.messages || []);
        }
      }
    } catch (e) {
      console.error('Failed to load conversations:', e);
    }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      console.log('Uploading to:', `${API_URL}/api/v1/documents/upload`);
      const res = await fetch(`${API_URL}/api/v1/documents/upload`, {
        method: 'POST',
        body: formData,
      });
      
      console.log('Upload response:', res.status, res.statusText);
      
      if (res.ok) {
        await loadDocuments();
      } else {
        const err = await res.text();
        console.error('Upload error:', err);
        alert(`Upload failed: ${res.status} ${res.statusText}`);
      }
    } catch (e) {
      console.error('Upload failed:', e);
      alert('Upload failed: ' + (e as Error).message);
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    setIsLoading(true);

    setMessages(prev => [...prev, { id: `temp-${Date.now()}`, role: 'user', content: userMessage }]);

    try {
      const res = await fetch(`${API_URL}/api/v1/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage, include_sources: true }),
      });

      if (res.ok) {
        const data = await res.json();
        setMessages(prev => [
          ...prev,
          {
            id: data.message_id,
            role: 'assistant',
            content: data.response,
            sources: data.sources
          }
        ]);
      }
    } catch (e) {
      console.error('Chat failed:', e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const deleteDocument = async (id: string) => {
    try {
      await fetch(`${API_URL}/api/v1/documents/${id}`, { method: 'DELETE' });
      loadDocuments();
    } catch (e) {
      console.error('Delete failed:', e);
    }
  };

  useEffect(() => {
    setMounted(true);
    loadDocuments();
    loadConversations();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  if (!mounted) {
    return <LoadingScreen />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">🤖 RAG Assistant</h1>
          <p className="text-purple-300">Upload documents & ask questions</p>
        </div>

        <div className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1 space-y-4">
            <Card className="bg-white/10 border-white/20">
              <CardContent className="p-4">
                <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                  <Upload className="h-4 w-4" /> Upload PDF/DOCX/TXT
                </h3>
                <Label className="cursor-pointer">
                  <div className="border-2 border-dashed border-white/30 rounded-lg p-6 text-center hover:border-purple-400 transition-colors">
                    {isUploading ? (
                      <Loader2 className="h-8 w-8 mx-auto text-purple-400 animate-spin" />
                    ) : (
                      <>
                        <Upload className="h-8 w-8 mx-auto text-white/50 mb-2" />
                        <span className="text-white/70 text-sm">Click to upload</span>
                      </>
                    )}
                  </div>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.docx,.doc,.txt,.md"
                    className="hidden"
                    onChange={handleUpload}
                  />
                </Label>
              </CardContent>
            </Card>

            <Card className="bg-white/10 border-white/20">
              <CardContent className="p-4">
                <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                  <FileText className="h-4 w-4" /> Your Documents
                </h3>
                {documents.length === 0 ? (
                  <p className="text-white/50 text-sm">No documents yet</p>
                ) : (
                  <div className="space-y-2 max-h-64 overflow-auto">
                    {documents.map(doc => (
                      <div
                        key={doc.id}
                        className="flex items-center justify-between p-2 bg-white/5 rounded text-sm"
                      >
                        <span className="text-white/80 truncate flex-1">{doc.title}</span>
                        <div className="flex items-center gap-2">
                          <Badge
                            variant={doc.status === 'completed' ? 'default' : 'secondary'}
                            className="text-xs"
                          >
                            {doc.status}
                          </Badge>
                          <button
                            onClick={() => deleteDocument(doc.id)}
                            className="text-white/40 hover:text-red-400"
                          >
                            <X className="h-4 w-4" />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          <div className="lg:col-span-2">
            <Card className="bg-white/10 border-white/20 h-[600px] flex flex-col">
              <div className="flex-1 overflow-auto p-4 space-y-4">
                {messages.length === 0 ? (
                  <div className="flex flex-col items-center justify-center h-full text-center">
                    <MessageSquare className="h-16 w-16 text-white/20 mb-4" />
                    <h2 className="text-xl text-white mb-2">Start a conversation</h2>
                    <p className="text-white/50 max-w-md">
                      Upload documents first, then ask questions about their content
                    </p>
                  </div>
                ) : (
                  messages.map(msg => (
                    <div
                      key={msg.id}
                      className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}
                    >
                      <div
                        className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                          msg.role === 'user' ? 'bg-purple-500' : 'bg-white/20'
                        }`}
                      >
                        {msg.role === 'user' ? 'U' : 'AI'}
                      </div>
                      <div
                        className={`max-w-[80%] p-4 rounded-lg ${
                          msg.role === 'user' ? 'bg-purple-500 text-white' : 'bg-white/10 text-white'
                        }`}
                      >
                        <div className="prose prose-sm max-w-none prose-invert">
                          <ReactMarkdown
                            components={{
                              h1: ({children}) => <h1 className="text-xl font-bold text-purple-300 mb-2">{children}</h1>,
                              h2: ({children}) => <h2 className="text-lg font-semibold text-purple-300 mb-2 mt-3">{children}</h2>,
                              h3: ({children}) => <h3 className="text-md font-medium text-purple-200 mb-1 mt-2">{children}</h3>,
                              ul: ({children}) => <ul className="list-disc list-inside space-y-1 mb-2">{children}</ul>,
                              li: ({children}) => <li className="text-white/80">{children}</li>,
                              p: ({children}) => <p className="text-white/80 mb-2">{children}</p>,
                              code: ({children}) => <code className="bg-black/30 px-1 py-0.5 rounded text-purple-300 text-xs">{children}</code>,
                              strong: ({children}) => <strong className="text-purple-200">{children}</strong>,
                              br: () => <br />,
                            }}
                          >
                            {formatMessageContent(msg.content)}
                          </ReactMarkdown>
                        </div>
                        {msg.sources && msg.sources.length > 0 && (
                          <div className="mt-3 pt-2 border-t border-white/20">
                            <p className="text-xs text-purple-400 mb-2">📄 Sources:</p>
                            <div className="flex flex-wrap gap-1">
                              {msg.sources.map((src, i) => (
                                <Badge key={i} variant="outline" className="text-xs bg-purple-500/20 border-purple-500/30 text-purple-300">
                                  {src.page_number ? `Page ${src.page_number}` : `Source ${i + 1}`}
                                </Badge>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))
                )}
                {isLoading && (
                  <div className="flex gap-3">
                    <div className="w-8 h-8 rounded-full bg-white/20 flex items-center justify-center">AI</div>
                    <div className="bg-white/10 p-3 rounded-lg">
                      <Loader2 className="h-5 w-5 text-white animate-spin" />
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>

              <div className="p-4 border-t border-white/20">
                <div className="flex gap-2">
                  <Textarea
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask a question about your documents..."
                    className="bg-white/10 border-white/20 text-white placeholder:text-white/50 min-h-[60px]"
                    disabled={isLoading}
                  />
                  <Button
                    onClick={handleSend}
                    disabled={!input.trim() || isLoading}
                    className="bg-purple-500 hover:bg-purple-600"
                  >
                    {isLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                  </Button>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}