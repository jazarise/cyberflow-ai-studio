'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

export default function ContentHubPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);
  const [hubData, setHubData] = useState<any | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/content')
      .then(res => res.json())
      .then(data => {
        const completedJobs = data.filter((j: any) => 
          ['SCRIPT_READY', 'VERIFICATION_COMPLETED', 'REVIEW_COMPLETED', 'REPURPOSING', 'REPURPOSE_COMPLETED'].includes(j.status)
        );
        setJobs(completedJobs);
      })
      .catch(err => console.error("Failed to fetch jobs", err));
  }, []);

  useEffect(() => {
    if (selectedJobId) {
      fetchHubData(selectedJobId);
    }
  }, [selectedJobId]);

  const fetchHubData = async (jobId: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`/api/repurpose/${jobId}`);
      if (res.ok) {
        const data = await res.json();
        setHubData(data);
      } else if (res.status === 404) {
        setHubData({ master_content: null, variants: [] });
      } else {
        setError('Failed to fetch content hub data');
      }
    } catch (err) {
      setError('An error occurred while fetching hub data');
    }
    setLoading(false);
  };

  const handleGenerateMaster = async () => {
    if (!selectedJobId) return;
    try {
      await fetch(`/api/repurpose/${selectedJobId}/master`, { method: 'POST' });
      // Poll or optimistically update UI
      setTimeout(() => fetchHubData(selectedJobId), 2000);
    } catch (err) {
      console.error(err);
    }
  };

  const handleGenerateAll = async () => {
    if (!selectedJobId) return;
    try {
      await fetch(`/api/repurpose/${selectedJobId}/all`, { method: 'POST' });
      setTimeout(() => fetchHubData(selectedJobId), 2000);
    } catch (err) {
      console.error(err);
    }
  };

  const handleGenerateVariant = async (variant: string) => {
    if (!selectedJobId) return;
    try {
      await fetch(`/api/repurpose/${selectedJobId}/${variant}`, { method: 'POST' });
      setTimeout(() => fetchHubData(selectedJobId), 2000);
    } catch (err) {
      console.error(err);
    }
  };

  const variantTypes = [
    { id: 'shorts', name: 'YouTube Shorts' },
    { id: 'blog', name: 'Blog Article' },
    { id: 'carousel', name: 'Insta Carousel' },
    { id: 'linkedin', name: 'LinkedIn Post' },
    { id: 'twitter', name: 'X Thread' },
    { id: 'telegram', name: 'Telegram Post' },
    { id: 'pdf', name: 'Study Guide' },
    { id: 'flashcards', name: 'Flashcards' },
    { id: 'quiz', name: 'Interactive Quiz' }
  ];

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-teal-400 to-emerald-500">Content Hub</h1>
          <p className="text-gray-400 mt-2">Manage and repurpose your master content across all platforms.</p>
        </div>
        <Link href="/" className="text-sm bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg transition-colors border border-gray-700">
          ← Back to Dashboard
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="col-span-1 bg-gray-900 rounded-xl border border-gray-800 overflow-hidden flex flex-col h-[600px]">
          <div className="p-4 border-b border-gray-800 bg-gray-900/50">
            <h2 className="font-semibold text-gray-200">Select Job</h2>
          </div>
          <div className="flex-1 overflow-y-auto p-2 space-y-1">
            {jobs.map(job => (
              <button
                key={job.id}
                onClick={() => setSelectedJobId(job.id)}
                className={`w-full text-left px-3 py-3 rounded-lg text-sm transition-colors ${
                  selectedJobId === job.id 
                    ? 'bg-emerald-900/40 text-emerald-300 border border-emerald-800/50' 
                    : 'text-gray-400 hover:bg-gray-800 hover:text-gray-200 border border-transparent'
                }`}
              >
                <div className="font-medium truncate">{job.topic}</div>
                <div className="text-xs opacity-60 mt-1">{job.status}</div>
              </button>
            ))}
            {jobs.length === 0 && (
              <div className="text-gray-500 text-sm text-center p-4">No completed jobs found.</div>
            )}
          </div>
        </div>

        <div className="col-span-1 md:col-span-3 bg-gray-900 rounded-xl border border-gray-800 p-6 min-h-[600px]">
          {!selectedJobId ? (
            <div className="flex flex-col items-center justify-center h-full text-gray-500">
              <svg className="w-16 h-16 mb-4 text-gray-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path>
              </svg>
              <p>Select a job from the sidebar to view its Content Hub</p>
            </div>
          ) : loading ? (
            <div className="flex items-center justify-center h-full text-emerald-400">Loading...</div>
          ) : error ? (
            <div className="text-red-400 p-4 bg-red-900/20 rounded-lg border border-red-900/50">{error}</div>
          ) : !hubData?.master_content ? (
            <div className="flex flex-col items-center justify-center h-full space-y-4">
              <div className="text-gray-400 text-center">
                <p className="text-lg mb-2">Master Content not generated yet</p>
                <p className="text-sm">Generate the Master Content to use as the source of truth for repurposing.</p>
              </div>
              <button 
                onClick={handleGenerateMaster}
                className="bg-emerald-600 hover:bg-emerald-700 text-white px-6 py-2 rounded-lg transition-colors font-medium"
              >
                Generate Master Content
              </button>
            </div>
          ) : (
            <div className="space-y-6">
              <div className="flex justify-between items-start">
                <div>
                  <h2 className="text-xl font-bold text-white">{hubData.master_content.title}</h2>
                  <p className="text-gray-400 text-sm mt-1">{hubData.master_content.summary}</p>
                </div>
                <button 
                  onClick={handleGenerateAll}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap shadow-lg shadow-indigo-900/20"
                >
                  Generate All Formats
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mt-8">
                {variantTypes.map(vt => {
                  const variant = hubData.variants.find((v: any) => v.variant_type === vt.id);
                  
                  return (
                    <div key={vt.id} className="bg-gray-800/50 border border-gray-700/50 rounded-lg p-4 flex flex-col h-48 group hover:border-gray-600 transition-colors">
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="font-medium text-gray-200">{vt.name}</h3>
                        {variant ? (
                          <span className={`text-[10px] px-2 py-0.5 rounded-full ${
                            variant.status === 'READY' ? 'bg-emerald-900/50 text-emerald-400' :
                            variant.status === 'FAILED' ? 'bg-red-900/50 text-red-400' :
                            'bg-blue-900/50 text-blue-400 animate-pulse'
                          }`}>
                            {variant.status}
                          </span>
                        ) : (
                          <span className="text-[10px] px-2 py-0.5 rounded-full bg-gray-800 text-gray-500">
                            PENDING
                          </span>
                        )}
                      </div>
                      
                      <div className="flex-1 overflow-hidden text-xs text-gray-500 font-mono mb-4">
                        {variant ? (
                          <div className="line-clamp-4">{variant.content}</div>
                        ) : (
                          <div className="flex items-center justify-center h-full opacity-30">
                            No content generated
                          </div>
                        )}
                      </div>

                      <div className="flex space-x-2 mt-auto">
                        <button 
                          onClick={() => handleGenerateVariant(vt.id)}
                          className="flex-1 bg-gray-800 hover:bg-gray-700 text-gray-300 text-xs py-1.5 rounded border border-gray-700 transition-colors"
                        >
                          {variant ? 'Regenerate' : 'Generate'}
                        </button>
                        {variant?.status === 'READY' && (
                          <button 
                            className="flex-1 bg-teal-600/20 hover:bg-teal-600/40 text-teal-400 text-xs py-1.5 rounded border border-teal-800/50 transition-colors"
                          >
                            Preview
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
