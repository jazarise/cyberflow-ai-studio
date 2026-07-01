'use client';
import { useEffect, useState } from 'react';
import { useWebSockets } from '@/hooks/useWebSockets';
import { JobTable, Job } from '@/components/JobTable';

export default function Home() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [wsUrl, setWsUrl] = useState<string>('');

  useEffect(() => {
    if (typeof window !== 'undefined') {
      setWsUrl(`ws://${window.location.host}/api/ws/updates`);
    }
  }, []);

  const { lastMessage, isConnected } = useWebSockets(wsUrl || '');

  // Fetch initial state
  useEffect(() => {
    fetch('/api/jobs')
      .then(res => res.json())
      .then(data => setJobs(data))
      .catch(err => console.error("Failed to fetch jobs", err));
  }, []);

  // Handle live websocket updates
  useEffect(() => {
    if (lastMessage?.event === 'JOB_UPDATE') {
      const updatedJob = lastMessage.data;
      setJobs(prevJobs => prevJobs.map(j => 
        j.id === updatedJob.id ? { ...j, progress: updatedJob.progress } : j
      ));
    }
  }, [lastMessage]);

  const handleApprove = async (jobId: string) => {
    try {
      const res = await fetch(`/api/jobs/${jobId}/approve`, {
        method: 'POST',
      });
      if (res.ok) {
        setJobs(prev => prev.map(j => j.id === jobId ? { ...j, status: 'APPROVED' } : j));
      }
    } catch (err) {
      console.error("Failed to approve job", err);
    }
  };

  return (
    <main className="min-h-screen bg-black text-white p-8 font-sans">
      <div className="max-w-7xl mx-auto">
        <header className="flex justify-between items-center mb-8 pb-4 border-b border-gray-800">
          <div>
            <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400">
              CyberFlow AI Studio
            </h1>
            <p className="text-sm text-gray-500 mt-1">Multi-Channel Content Platform</p>
          </div>
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-400">Live Services:</span>
            <span className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'} animate-pulse`}></span>
          </div>
        </header>

        <section className="mb-12">
          <div className="flex justify-between items-end mb-4">
            <div>
              <h2 className="text-xl font-semibold">Active Jobs</h2>
              <p className="text-sm text-gray-500">Monitoring real-time rendering and publishing queues.</p>
            </div>
            <button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded text-sm font-medium transition-colors">
              New Batch Run
            </button>
          </div>
          
          <JobTable jobs={jobs} onApprove={handleApprove} />
        </section>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
            <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Backlog Health</h3>
            <p className="text-3xl font-bold">14<span className="text-lg text-gray-500 font-normal ml-2">videos ready</span></p>
          </div>
          <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
            <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Weekly Views</h3>
            <p className="text-3xl font-bold">45.2K<span className="text-sm text-green-400 font-medium ml-2">+12%</span></p>
          </div>
          <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
            <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Top Brand</h3>
            <p className="text-3xl font-bold text-blue-400">Network Flow</p>
          </div>
        </div>
      </div>
    </main>
  );
}
