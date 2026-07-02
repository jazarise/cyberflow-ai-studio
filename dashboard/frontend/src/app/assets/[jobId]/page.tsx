'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';

export default function AssetsPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId as string;
  
  const [assets, setAssets] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  useEffect(() => {
    fetchAssets();
  }, [jobId]);

  const fetchAssets = async () => {
    try {
      const res = await fetch(`/api/content/${jobId}/assets`);
      if (res.ok) {
        const data = await res.json();
        setAssets(data.assets);
      } else {
        setError('Failed to load assets');
      }
    } catch (err) {
      setError('Error loading assets');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    try {
      const res = await fetch(`/api/content/${jobId}/assets/approve`, { method: 'POST' });
      if (res.ok) {
        alert("Assets Approved! Ready for final video rendering.");
        router.push('/');
      }
    } catch (err) {
      console.error("Failed to approve assets", err);
    }
  };

  // Group assets by scene
  const scenesMap = new Map();
  assets.forEach(asset => {
    if (!scenesMap.has(asset.scene_number)) {
      scenesMap.set(asset.scene_number, []);
    }
    scenesMap.get(asset.scene_number).push(asset);
  });
  
  const scenesList = Array.from(scenesMap.entries()).sort((a, b) => a[0] - b[0]);

  if (loading) return <div className="p-8 text-white">Loading assets...</div>;
  if (error) return <div className="p-8 text-red-400">{error}</div>;

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 font-sans p-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <button onClick={() => router.push('/')} className="text-gray-400 hover:text-white text-sm mb-2 inline-flex items-center">
              &larr; Back to Dashboard
            </button>
            <h1 className="text-3xl font-bold">Generated Assets</h1>
            <p className="text-gray-500">Job ID: {jobId}</p>
          </div>
          <div className="flex space-x-4">
            <button className="bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded">
              Download All (ZIP)
            </button>
            <button onClick={handleApprove} className="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded font-medium shadow-[0_0_15px_rgba(5,150,105,0.5)]">
              Approve Assets
            </button>
          </div>
        </div>

        {assets.length === 0 ? (
           <div className="text-center py-20 bg-gray-900 rounded border border-gray-800">
             <h2 className="text-xl font-medium text-gray-400 mb-2">No assets found</h2>
             <p className="text-sm text-gray-600">This job may still be generating assets or the generation failed.</p>
           </div>
        ) : (
          <div className="space-y-8">
            {scenesList.map(([sceneNum, sceneAssets]) => (
              <div key={sceneNum} className="bg-gray-900 border border-gray-800 rounded-lg overflow-hidden shadow-lg">
                <div className="bg-black/40 px-6 py-4 border-b border-gray-800">
                  <h3 className="text-lg font-semibold text-white">Scene {sceneNum} Assets</h3>
                </div>
                
                <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
                  {sceneAssets.map((asset: any) => (
                    <div key={asset.id} className="bg-gray-950 rounded border border-gray-800 p-4 flex flex-col h-full">
                      <div className="flex justify-between items-center mb-4">
                        <span className={`text-xs font-bold uppercase tracking-wider px-2 py-1 rounded ${
                          asset.asset_type === 'voice' ? 'bg-indigo-900/50 text-indigo-400' :
                          asset.asset_type === 'image' ? 'bg-pink-900/50 text-pink-400' :
                          asset.asset_type === 'subtitle' ? 'bg-amber-900/50 text-amber-400' :
                          'bg-gray-800 text-gray-400'
                        }`}>
                          {asset.asset_type}
                        </span>
                        <span className="text-xs text-green-500 font-medium">READY</span>
                      </div>
                      
                      <div className="flex-grow flex items-center justify-center bg-black/50 rounded mb-4 min-h-[120px] p-4 text-center">
                        {asset.asset_type === 'voice' ? (
                          <div className="w-full">
                            <div className="h-12 flex items-center justify-center border border-gray-700 rounded bg-gray-900 text-gray-500 text-xs mb-2">
                              [ Audio Waveform Placeholder ]
                            </div>
                            <audio controls className="w-full h-8" />
                          </div>
                        ) : asset.asset_type === 'image' ? (
                          <div className="w-full h-32 flex items-center justify-center border border-dashed border-gray-700 text-gray-500 text-xs">
                            [ Image Preview ]
                          </div>
                        ) : asset.asset_type === 'subtitle' ? (
                          <div className="text-xs font-mono text-gray-400 overflow-hidden text-left w-full line-clamp-4">
                            1<br/>00:00:00,000 --&gt; 00:00:05,000<br/>Subtitle text preview...
                          </div>
                        ) : (
                          <span className="text-gray-500 text-sm">Preview not available</span>
                        )}
                      </div>
                      
                      <div className="text-xs text-gray-500 mb-4 font-mono truncate">
                        {asset.file_path}
                      </div>
                      
                      <div className="mt-auto flex justify-between items-center border-t border-gray-800 pt-3">
                        <span className="text-xs text-gray-600">{asset.provider} ({(asset.generation_time).toFixed(2)}s)</span>
                        <div className="flex space-x-2">
                          <button className="text-xs bg-gray-800 hover:bg-gray-700 px-2 py-1 rounded transition">Regen</button>
                          <button className="text-xs bg-gray-800 hover:bg-gray-700 px-2 py-1 rounded transition">Upload</button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
