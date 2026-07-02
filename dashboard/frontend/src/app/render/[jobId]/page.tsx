'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';

export default function RenderPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId as string;
  
  const [renderData, setRenderData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  const [publishVisibility, setPublishVisibility] = useState('Unlisted');
  const [isPublishing, setIsPublishing] = useState(false);

  useEffect(() => {
    fetchRender();
  }, [jobId]);

  const fetchRender = async () => {
    try {
      const res = await fetch(`/api/content/${jobId}/render`);
      if (res.ok) {
        const data = await res.json();
        setRenderData(data.render);
      } else {
        setError('Failed to load render metadata. It may not exist yet.');
      }
    } catch (err) {
      setError('Error loading render metadata');
    } finally {
      setLoading(false);
    }
  };

  const handlePublish = async () => {
    setIsPublishing(true);
    try {
      const res = await fetch(`/api/content/${jobId}/publish`, { 
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ visibility: publishVisibility })
      });
      if (res.ok) {
        // Will refresh based on websocket on main page, but here we can just update local state or re-fetch
        fetchRender();
      } else {
        alert("Publish failed");
      }
    } catch (err) {
      console.error("Publish error", err);
    } finally {
      setIsPublishing(false);
    }
  };

  if (loading) return <div className="p-8 text-white">Loading render metadata...</div>;
  if (error) return (
    <div className="min-h-screen bg-gray-950 p-8">
      <button onClick={() => router.push('/')} className="text-gray-400 hover:text-white mb-4">&larr; Back</button>
      <div className="text-red-400">{error}</div>
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 font-sans p-8">
      <div className="max-w-5xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <button onClick={() => router.push('/')} className="text-gray-400 hover:text-white text-sm mb-2 inline-flex items-center">
              &larr; Back to Dashboard
            </button>
            <h1 className="text-3xl font-bold">Final Video Render</h1>
            <p className="text-gray-500">Job ID: {jobId}</p>
          </div>
          <div className="flex space-x-4">
            <span className={`px-3 py-1 rounded text-sm font-semibold uppercase ${
              renderData.status === 'PUBLISHED' ? 'bg-emerald-900/50 text-emerald-400' :
              renderData.status === 'VIDEO_READY' ? 'bg-green-900/50 text-green-400' :
              'bg-blue-900/50 text-blue-400'
            }`}>
              {renderData.status}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column: Video Player */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-black border border-gray-800 rounded-lg overflow-hidden shadow-2xl relative aspect-video flex items-center justify-center">
              {renderData.status === 'RENDERING' ? (
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-500 mx-auto mb-4"></div>
                  <p className="text-gray-400">Rendering in progress...</p>
                </div>
              ) : (
                <div className="w-full h-full bg-gray-900 flex flex-col items-center justify-center relative">
                   <div className="absolute inset-0 opacity-20 bg-gradient-to-tr from-indigo-900 to-purple-900"></div>
                   <svg className="w-20 h-20 text-white/50 mb-4 z-10" fill="currentColor" viewBox="0 0 20 20"><path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd"></path></svg>
                   <span className="text-gray-300 font-mono text-sm z-10">[ Final Video Preview Placeholder ]</span>
                   <span className="text-gray-500 text-xs mt-2 z-10">{renderData.resolution} • {renderData.fps} FPS</span>
                </div>
              )}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="bg-gray-900 border border-gray-800 rounded p-4">
                <h3 className="text-sm text-gray-400 mb-1">Output Path</h3>
                <p className="text-sm font-mono truncate">{renderData.output_path || 'Pending...'}</p>
              </div>
              <div className="bg-gray-900 border border-gray-800 rounded p-4">
                <h3 className="text-sm text-gray-400 mb-1">Render Time</h3>
                <p className="text-sm font-mono">{renderData.render_time ? `${renderData.render_time.toFixed(1)}s` : 'Pending...'}</p>
              </div>
            </div>
          </div>

          {/* Right Column: Publishing & Metadata */}
          <div className="space-y-6">
            <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
              <h2 className="text-lg font-semibold border-b border-gray-800 pb-3 mb-4">Publishing</h2>
              
              {renderData.status === 'PUBLISHED' ? (
                <div className="space-y-4">
                  <div className="bg-green-900/20 border border-green-900/50 p-4 rounded text-center">
                    <span className="block text-2xl mb-2">🎉</span>
                    <h3 className="text-green-400 font-semibold mb-1">Successfully Published</h3>
                    <a href={renderData.youtube_url} target="_blank" rel="noreferrer" className="text-indigo-400 hover:text-indigo-300 text-sm break-all">
                      {renderData.youtube_url}
                    </a>
                  </div>
                  <div className="text-sm text-gray-400">
                    <p>Visibility: <span className="text-white">{renderData.visibility}</span></p>
                    <p>Upload Time: <span className="text-white">{renderData.upload_time?.toFixed(1)}s</span></p>
                  </div>
                </div>
              ) : (
                <div className="space-y-4">
                  <div>
                    <label className="block text-xs text-gray-400 mb-1">YouTube Visibility</label>
                    <select 
                      value={publishVisibility} 
                      onChange={(e) => setPublishVisibility(e.target.value)}
                      className="w-full bg-black border border-gray-700 rounded px-3 py-2 text-sm focus:border-red-500 outline-none"
                      disabled={renderData.status !== 'VIDEO_READY' || isPublishing || renderData.status === 'PUBLISHING'}
                    >
                      <option>Private</option>
                      <option>Unlisted</option>
                      <option>Public</option>
                    </select>
                  </div>
                  
                  <button 
                    onClick={handlePublish}
                    disabled={renderData.status !== 'VIDEO_READY' || isPublishing || renderData.status === 'PUBLISHING'}
                    className={`w-full py-3 rounded font-semibold text-white transition-all shadow-[0_0_15px_rgba(220,38,38,0.3)]
                      ${renderData.status !== 'VIDEO_READY' || isPublishing || renderData.status === 'PUBLISHING' ? 'bg-gray-800 text-gray-500 cursor-not-allowed shadow-none' : 'bg-red-600 hover:bg-red-700'}
                    `}
                  >
                    {isPublishing || renderData.status === 'PUBLISHING' ? 'Uploading to YouTube...' : 'Publish to YouTube'}
                  </button>
                  
                  {renderData.status === 'RENDERING' && (
                    <p className="text-xs text-center text-gray-500 italic mt-2">Publishing will unlock when render finishes.</p>
                  )}
                </div>
              )}
            </div>

            <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
              <h2 className="text-lg font-semibold border-b border-gray-800 pb-3 mb-4">Metadata</h2>
              <ul className="space-y-2 text-sm">
                <li className="flex justify-between"><span className="text-gray-400">Resolution</span> <span className="font-mono">{renderData.resolution}</span></li>
                <li className="flex justify-between"><span className="text-gray-400">FPS</span> <span className="font-mono">{renderData.fps}</span></li>
                <li className="flex justify-between"><span className="text-gray-400">Codec</span> <span className="font-mono">{renderData.codec}</span></li>
                <li className="flex justify-between"><span className="text-gray-400">Duration</span> <span className="font-mono">{renderData.duration}s</span></li>
                <li className="flex justify-between"><span className="text-gray-400">File Size</span> <span className="font-mono">{(renderData.file_size / (1024*1024)).toFixed(2)} MB</span></li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
