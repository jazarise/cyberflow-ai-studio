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

  const [contentJobs, setContentJobs] = useState<any[]>([]);
  const [topic, setTopic] = useState('');
  const [difficulty, setDifficulty] = useState('Beginner');
  const [duration, setDuration] = useState('5 min');
  const [style, setStyle] = useState('Educational');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [theme, setTheme] = useState('default');

  const toggleTheme = () => {
    setTheme(prev => prev === 'default' ? 'matrix' : prev === 'matrix' ? 'neon' : 'default');
  };

  const handleGenerateBlueprint = async (jobId: string) => {
    try {
      const res = await fetch(`/api/content/${jobId}/enrich`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj =>
          cj.id === jobId ? { ...cj, status: 'GENERATING_PRODUCTION_PLAN' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to generate blueprint", err);
    }
  };

  const handleGenerateAssets = async (jobId: string) => {
    try {
      const res = await fetch(`/api/content/${jobId}/generate-assets`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj =>
          cj.id === jobId ? { ...cj, status: 'GENERATING_ASSETS' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to generate assets", err);
    }
  };

  const handleRenderVideo = async (jobId: string) => {
    try {
      const res = await fetch(`/api/content/${jobId}/render`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj =>
          cj.id === jobId ? { ...cj, status: 'RENDERING' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to render video", err);
    }
  };

  const handlePublish = async (jobId: string) => {
    try {
      const res = await fetch(`/api/content/${jobId}/publish`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj =>
          cj.id === jobId ? { ...cj, status: 'PUBLISHING' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to publish", err);
    }
  };

  // Fetch initial states
  useEffect(() => {
    fetch('/api/jobs')
      .then(res => res.json())
      .then(data => setJobs(data))
      .catch(err => console.error("Failed to fetch video jobs", err));
      
    fetchContentJobs();
  }, []);
  
  const fetchContentJobs = () => {
    fetch('/api/content')
      .then(res => res.json())
      .then(data => setContentJobs(data))
      .catch(err => console.error("Failed to fetch content jobs", err));
  };

  const handleStartResearch = async (jobId: string) => {
    try {
      const res = await fetch(`/api/research/${jobId}/collect`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj => 
          cj.id === jobId ? { ...cj, status: 'RESEARCHING' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to trigger research", err);
    }
  };

  const handleVerifyFacts = async (jobId: string) => {
    try {
      const res = await fetch(`/api/research/${jobId}/verify`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj => 
          cj.id === jobId ? { ...cj, status: 'VERIFYING_FACTS' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to trigger fact verification", err);
    }
  };

  const handleGenerateScript = async (jobId: string) => {
    try {
      const res = await fetch(`/api/content/${jobId}/generate`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj => 
          cj.id === jobId ? { ...cj, status: 'GENERATING_SCRIPT' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to trigger script generation", err);
    }
  };

  const handleReviewScript = async (jobId: string) => {
    try {
      const res = await fetch(`/api/content/${jobId}/review`, { method: 'POST' });
      if (res.ok) {
        setContentJobs(prev => prev.map(cj => 
          cj.id === jobId ? { ...cj, status: 'REVIEWING_SCRIPT' } : cj
        ));
      }
    } catch (err) {
      console.error("Failed to trigger script review", err);
    }
  };

  const handleReviewAction = async (jobId: string, action: 'accept' | 'reject') => {
    try {
      const res = await fetch(`/api/content/${jobId}/review/action`, { 
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action })
      });
      if (res.ok) {
        fetchContentJobs();
      }
    } catch (err) {
      console.error("Failed to submit review action", err);
    }
  };

  // Handle live websocket updates for video jobs AND content jobs
  useEffect(() => {
    if (!lastMessage) return;
    
    if (lastMessage.event === 'JOB_UPDATE') {
      const updatedJob = lastMessage.data;
      setJobs(prevJobs => prevJobs.map(j => 
        j.id === updatedJob.id ? { ...j, progress: updatedJob.progress } : j
      ));
    }
    else if (lastMessage.event.startsWith('SCRIPT_GENERATION_') || lastMessage.event.startsWith('SCRIPT_REVIEW_')) {
      // Re-fetch the whole queue to get the latest script/review metadata
      fetchContentJobs();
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

  const handleGenerate = async () => {
    try {
      const res = await fetch(`/api/jobs/generate`, { method: 'POST' });
      if (!res.ok) console.error("Failed to generate batch job");
    } catch (err) {
      console.error("Failed to generate batch job", err);
    }
  };

  const handleCreateContentJob = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      const res = await fetch('/api/content', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic,
          difficulty,
          duration,
          style,
          language: 'English'
        })
      });
      if (res.ok) {
        setTopic('');
        fetchContentJobs();
      }
    } catch (err) {
      console.error("Failed to create content job", err);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className={`min-h-screen ${theme === 'matrix' ? 'bg-black text-green-500 font-mono' : theme === 'neon' ? 'bg-fuchsia-900 text-cyan-300' : 'bg-gray-950 text-gray-100 font-sans'}`}>
      <nav className={`border-b ${theme === 'matrix' ? 'border-green-800' : 'border-gray-800'} px-6 py-4 flex items-center justify-between`}>
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
            </div>
            <span className="text-xl font-bold tracking-tight">CyberFlow AI Studio</span>
          </div>
          <div className="hidden md:flex space-x-4 border-l border-gray-700 pl-6">
            <a href="/studio" className="text-sm font-medium hover:text-indigo-400 transition-colors text-blue-400">🤖 AI Studio</a>
            <a href="/admin" className="text-sm font-medium hover:text-indigo-400 transition-colors text-gray-400">⚙️ Administration</a>
            <a href="/hub" className="text-sm font-medium hover:text-indigo-400 transition-colors text-fuchsia-400">🌟 Content Hub</a>
            <a href="/library" className="text-sm font-medium hover:text-indigo-400 transition-colors">📚 Library</a>
            <a href="/research" className="text-sm font-medium hover:text-indigo-400 transition-colors">🔍 Research</a>
            <a href="/roadmap" className="text-sm font-medium hover:text-indigo-400 transition-colors">🗺️ Roadmap</a>
            <a href="/operations" className="text-sm font-medium hover:text-indigo-400 transition-colors">⚙️ Operations</a>
          </div>
        </div>
        <div className="flex items-center space-x-4">
          <span className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'} animate-pulse`}></span>
          <button onClick={toggleTheme} className="text-xs px-3 py-1.5 border border-gray-700 rounded hover:bg-gray-800 transition">
            Theme: {theme}
          </button>
        </div>
      </nav>

      <main className="p-8">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center justify-between mb-8">
            <h1 className="text-2xl font-semibold">Content Pipeline</h1>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
            <div className="col-span-1 bg-gray-900/50 border border-gray-800 rounded-lg p-6">
              <h2 className="text-lg font-medium mb-4">New Topic</h2>
              <form onSubmit={handleCreateContentJob} className="space-y-4">
                <div>
                  <label className="block text-xs text-gray-400 mb-1">Topic / Subject</label>
                  <input required value={topic} onChange={e => setTopic(e.target.value)} type="text" className="w-full bg-black border border-gray-700 rounded px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="e.g. TCP/IP Handshake" />
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">Difficulty</label>
                  <select value={difficulty} onChange={e => setDifficulty(e.target.value)} className="w-full bg-black border border-gray-700 rounded px-3 py-2 text-sm focus:outline-none focus:border-indigo-500">
                    <option>Beginner</option>
                    <option>Intermediate</option>
                    <option>Advanced</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">Target Duration</label>
                  <select value={duration} onChange={e => setDuration(e.target.value)} className="w-full bg-black border border-gray-700 rounded px-3 py-2 text-sm focus:outline-none focus:border-indigo-500">
                    <option>30 sec</option>
                    <option>60 sec</option>
                    <option>3 min</option>
                    <option>5 min</option>
                    <option>10 min</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">Style</label>
                  <select value={style} onChange={e => setStyle(e.target.value)} className="w-full bg-black border border-gray-700 rounded px-3 py-2 text-sm focus:outline-none focus:border-indigo-500">
                    <option>Educational</option>
                    <option>Storytelling</option>
                    <option>Tutorial</option>
                    <option>Whiteboard</option>
                    <option>Exam Prep</option>
                  </select>
                </div>
                <button type="submit" disabled={isSubmitting} className={`w-full bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded transition-colors ${isSubmitting ? 'opacity-50 cursor-not-allowed' : ''}`}>
                  {isSubmitting ? 'Queueing...' : 'Queue Content Job'}
                </button>
              </form>
            </div>

            <div className="col-span-2 bg-gray-900/50 border border-gray-800 rounded-lg overflow-hidden flex flex-col">
              <div className="px-6 py-4 border-b border-gray-800 flex justify-between items-center bg-black/20">
                <h2 className="text-lg font-medium">Pipeline Queue</h2>
                <span className="text-xs text-gray-400">{contentJobs.length} active jobs</span>
              </div>
              <div className="flex-1 overflow-auto">
                <table className="w-full text-sm text-left">
                  <thead className="text-xs text-gray-400 bg-black/40 border-b border-gray-800">
                    <tr>
                      <th className="px-4 py-3 font-medium">Topic / Metadata</th>
                      <th className="px-4 py-3 font-medium w-32">Status</th>
                      <th className="px-4 py-3 font-medium w-40 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {contentJobs.length === 0 ? (
                      <tr>
                        <td colSpan={3} className="px-4 py-8 text-center text-gray-500 italic">No content jobs in pipeline.</td>
                      </tr>
                    ) : (
                      contentJobs.map(cj => (
                        <tr key={cj.id} className="border-b border-gray-800 hover:bg-black/40 transition-colors">
                          <td className="py-4 px-4">
                            <div className="font-medium text-blue-400">{cj.topic}</div>
                            <div className="text-xs text-gray-500 mt-1 mb-3">
                              {cj.difficulty} • {cj.duration} • {cj.style}
                            </div>
                            
                            {(cj.status === 'SCRIPT_READY' || cj.status === 'REVIEW_FAILED' || cj.status === 'REVIEWING_SCRIPT') && cj.script && (
                              <div className="p-3 bg-black/50 rounded border border-gray-800">
                                <h4 className="text-white font-medium mb-1">Generated Script: {cj.title}</h4>
                                <p className="text-gray-400 text-xs italic mb-2">&quot;{cj.hook}&quot;</p>
                                <p className="text-gray-300 text-xs line-clamp-3">{cj.script}</p>
                              </div>
                            )}

                            {cj.status === 'REVIEW_COMPLETED' && cj.reviewed_script && (
                              <div className="mt-3 space-y-3">
                                <div className="grid grid-cols-5 gap-2 text-center text-xs">
                                  <div className="bg-gray-800 rounded p-2 border border-gray-700">
                                    <div className="text-gray-400 mb-1">Overall</div>
                                    <div className={`text-lg font-bold ${cj.overall_score && cj.overall_score > 90 ? 'text-green-400' : 'text-yellow-400'}`}>{cj.overall_score}</div>
                                  </div>
                                  <div className="bg-gray-800 rounded p-2 border border-gray-700">
                                    <div className="text-gray-400 mb-1">Technical</div>
                                    <div className="text-white font-medium">{cj.technical_score}</div>
                                  </div>
                                  <div className="bg-gray-800 rounded p-2 border border-gray-700">
                                    <div className="text-gray-400 mb-1">Grammar</div>
                                    <div className="text-white font-medium">{cj.grammar_score}</div>
                                  </div>
                                  <div className="bg-gray-800 rounded p-2 border border-gray-700">
                                    <div className="text-gray-400 mb-1">Engagement</div>
                                    <div className="text-white font-medium">{cj.engagement_score}</div>
                                  </div>
                                  <div className="bg-gray-800 rounded p-2 border border-gray-700">
                                    <div className="text-gray-400 mb-1">Education</div>
                                    <div className="text-white font-medium">{cj.education_score}</div>
                                  </div>
                                </div>
                                
                                {cj.review_notes && (
                                  <div className="bg-blue-900/20 border border-blue-900/50 p-3 rounded">
                                    <h5 className="text-xs font-semibold text-blue-400 mb-1">Reviewer Notes</h5>
                                    <p className="text-xs text-blue-200">{cj.review_notes}</p>
                                  </div>
                                )}

                                <div className="grid grid-cols-2 gap-4">
                                  <div className="p-3 bg-black/40 rounded border border-gray-800">
                                    <h4 className="text-gray-400 text-xs font-semibold mb-2">Original Script</h4>
                                    <p className="text-gray-500 text-xs whitespace-pre-wrap line-clamp-6">{cj.script}</p>
                                  </div>
                                  <div className="p-3 bg-emerald-900/10 rounded border border-emerald-900/30">
                                    <h4 className="text-emerald-400 text-xs font-semibold mb-2">Reviewed Script</h4>
                                    <p className="text-gray-300 text-xs whitespace-pre-wrap line-clamp-6">{cj.reviewed_script}</p>
                                  </div>
                                </div>
                                
                                <div className="flex space-x-2 pt-2">
                                  <button onClick={() => handleReviewAction(cj.id, 'accept')} className="bg-green-600 hover:bg-green-700 text-white text-xs px-3 py-1.5 rounded transition">Accept Review</button>
                                  <button onClick={() => handleReviewAction(cj.id, 'reject')} className="bg-red-600 hover:bg-red-700 text-white text-xs px-3 py-1.5 rounded transition">Reject Review</button>
                                  <button onClick={() => handleReviewScript(cj.id)} className="bg-gray-700 hover:bg-gray-600 text-white text-xs px-3 py-1.5 rounded transition">Re-run Review</button>
                                </div>
                              </div>
                            )}
                          </td>
                          <td className="py-4 px-4 align-top pt-5">
                            <span className={`px-2 py-1 rounded text-xs ${
                              cj.status === 'SCRIPT_READY' || cj.status === 'RESEARCH_COMPLETED' || cj.status === 'VERIFICATION_COMPLETED' || cj.status === 'REPURPOSE_COMPLETED' ? 'bg-green-900/50 text-green-400' :
                              cj.status === 'GENERATING_SCRIPT' || cj.status === 'RESEARCHING' || cj.status === 'VERIFYING_FACTS' || cj.status === 'REVIEWING_SCRIPT' || cj.status === 'GENERATING_PRODUCTION_PLAN' || cj.status === 'GENERATING_ASSETS' || cj.status === 'RENDERING' || cj.status === 'PUBLISHING' || cj.status === 'REPURPOSING' ? 'bg-blue-900/50 text-blue-400 animate-pulse' :
                              cj.status === 'REVIEW_COMPLETED' || cj.status === 'ASSETS_READY' || cj.status === 'VIDEO_READY' || cj.status === 'PUBLISHED' ? 'bg-emerald-900/50 text-emerald-400' :
                              cj.status === 'PRODUCTION_READY' ? 'bg-purple-900/50 text-purple-400' :
                              cj.status === 'SCRIPT_FAILED' || cj.status === 'RESEARCH_FAILED' || cj.status === 'VERIFICATION_FAILED' || cj.status === 'REVIEW_FAILED' || cj.status === 'PRODUCTION_PLAN_FAILED' || cj.status === 'ASSET_GENERATION_FAILED' || cj.status === 'RENDER_FAILED' || cj.status === 'PUBLISH_FAILED' || cj.status === 'REPURPOSE_FAILED' ? 'bg-red-900/50 text-red-400' :
                              'bg-yellow-900/50 text-yellow-500'
                            }`}>
                              {cj.status}
                            </span>
                          </td>
                          <td className="py-4 px-4 align-top pt-4 text-right flex flex-col space-y-2 items-end">
                            {cj.status === 'QUEUED' || cj.status === 'RESEARCH_FAILED' ? (
                              <button onClick={() => handleStartResearch(cj.id)} className="text-xs bg-blue-600 hover:bg-blue-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                Start Research
                              </button>
                            ) : (cj.status === 'RESEARCH_COMPLETED' || cj.status === 'SCRIPT_FAILED') ? (
                              <button onClick={() => handleGenerateScript(cj.id)} className="text-xs bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                Generate Script
                              </button>
                            ) : (cj.status === 'SCRIPT_READY' || cj.status === 'VERIFICATION_FAILED') ? (
                              <button onClick={() => handleVerifyFacts(cj.id)} className="text-xs bg-teal-600 hover:bg-teal-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                Verify Facts
                              </button>
                            ) : (cj.status === 'VERIFICATION_COMPLETED' || cj.status === 'REVIEW_FAILED') ? (
                              <button onClick={() => handleReviewScript(cj.id)} className="text-xs bg-purple-600 hover:bg-purple-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                Review Script
                              </button>
                            ) : (cj.status === 'REVIEW_COMPLETED' || cj.status === 'PRODUCTION_PLAN_FAILED') ? (
                              <button onClick={() => handleGenerateBlueprint(cj.id)} className="text-xs bg-blue-600 hover:bg-blue-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                Generate Blueprint
                              </button>
                            ) : (cj.status === 'PRODUCTION_READY' || cj.status === 'ASSET_GENERATION_FAILED') ? (
                              <>
                                <a href={`/blueprint/${cj.id}`} className="inline-block text-xs bg-emerald-600 hover:bg-emerald-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                  View Blueprint
                                </a>
                                <button onClick={() => handleGenerateAssets(cj.id)} className="text-xs bg-cyan-600 hover:bg-cyan-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                  Generate Assets
                                </button>
                              </>
                            ) : (cj.status === 'ASSETS_READY' || cj.status === 'RENDER_FAILED') ? (
                              <>
                                <a href={`/assets/${cj.id}`} className="inline-block text-xs bg-emerald-500 hover:bg-emerald-600 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                  View Assets
                                </a>
                                <button onClick={() => handleRenderVideo(cj.id)} className="text-xs bg-pink-600 hover:bg-pink-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                  Render Video
                                </button>
                              </>
                            ) : (cj.status === 'VIDEO_READY' || cj.status === 'PUBLISH_FAILED' || cj.status === 'PUBLISHED') ? (
                              <>
                                <a href={`/render/${cj.id}`} className="inline-block text-xs bg-indigo-500 hover:bg-indigo-600 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap">
                                  View Render
                                </a>
                                {cj.status !== 'PUBLISHED' && (
                                  <button onClick={() => handlePublish(cj.id)} className="text-xs bg-red-600 hover:bg-red-700 text-white px-3 py-1.5 rounded transition-colors whitespace-nowrap shadow-[0_0_10px_rgba(220,38,38,0.5)]">
                                    Publish to YouTube
                                  </button>
                                )}
                              </>
                            ) : (cj.status === 'GENERATING_SCRIPT' || cj.status === 'REVIEWING_SCRIPT' || cj.status === 'GENERATING_PRODUCTION_PLAN' || cj.status === 'GENERATING_ASSETS' || cj.status === 'RENDERING' || cj.status === 'PUBLISHING') ? (
                              <span className="text-xs text-gray-500 italic block">Processing...</span>
                            ) : (
                              <span className="text-xs text-gray-500 italic block">Action Required</span>
                            )}
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <JobTable jobs={jobs} onApprove={handleApprove} />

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
    </div>
  );
}
