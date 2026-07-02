'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';

export default function BlueprintPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId as string;
  
  const [scenes, setScenes] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  useEffect(() => {
    fetchBlueprint();
  }, [jobId]);

  const fetchBlueprint = async () => {
    try {
      const res = await fetch(`/api/content/${jobId}/blueprint`);
      if (res.ok) {
        const data = await res.json();
        setScenes(data.scenes);
      } else {
        setError('Failed to load blueprint');
      }
    } catch (err) {
      setError('Error loading blueprint');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    try {
      const res = await fetch(`/api/content/${jobId}/blueprint/approve`, { method: 'POST' });
      if (res.ok) {
        alert("Blueprint Approved! Ready for rendering.");
        router.push('/');
      }
    } catch (err) {
      console.error("Failed to approve blueprint", err);
    }
  };

  if (loading) return <div className="p-8 text-white">Loading blueprint...</div>;
  if (error) return <div className="p-8 text-red-400">{error}</div>;

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 font-sans p-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <button onClick={() => router.push('/')} className="text-gray-400 hover:text-white text-sm mb-2 inline-flex items-center">
              &larr; Back to Dashboard
            </button>
            <h1 className="text-3xl font-bold">Production Blueprint</h1>
            <p className="text-gray-500">Job ID: {jobId}</p>
          </div>
          <div className="flex space-x-4">
            <button className="bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded">
              Export JSON
            </button>
            <button onClick={handleApprove} className="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded font-medium shadow-[0_0_15px_rgba(5,150,105,0.5)]">
              Approve Blueprint
            </button>
          </div>
        </div>

        <div className="space-y-6">
          {scenes.map((scene, index) => (
            <div key={scene.id} className="bg-gray-900 border border-gray-800 rounded-lg overflow-hidden shadow-lg">
              <div className="bg-black/40 px-6 py-4 border-b border-gray-800 flex justify-between items-center">
                <div className="flex items-center space-x-4">
                  <span className="bg-indigo-900 text-indigo-300 font-bold px-3 py-1 rounded">Scene {scene.scene_number}</span>
                  <h3 className="text-xl font-semibold text-white">{scene.scene_title}</h3>
                </div>
                <div className="text-sm font-mono text-gray-400 bg-black/50 px-3 py-1 rounded">
                  {scene.scene_duration}
                </div>
              </div>
              
              <div className="p-6 grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Audio/Narration Column */}
                <div className="space-y-4">
                  <div>
                    <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Narration</h4>
                    <div className="bg-gray-950 p-4 rounded border border-gray-800 text-gray-300 text-sm italic">
                      "{scene.narration}"
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Music</h4>
                      <p className="text-sm text-cyan-400">{scene.music_style}</p>
                    </div>
                    <div>
                      <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">SFX</h4>
                      <p className="text-sm text-yellow-400">{scene.sound_effects}</p>
                    </div>
                  </div>
                </div>

                {/* Visuals Column */}
                <div className="space-y-4">
                  <div>
                    <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Visual Prompt</h4>
                    <p className="text-sm text-gray-300 bg-gray-800/50 p-3 rounded">{scene.visual_prompt}</p>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">B-Roll</h4>
                      <p className="text-sm text-gray-400">{scene.b_roll_notes}</p>
                    </div>
                    <div>
                      <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Animations</h4>
                      <p className="text-sm text-purple-400">{scene.animation_notes}</p>
                    </div>
                  </div>

                  <div>
                    <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">On-Screen Text / Overlay</h4>
                    <div className="bg-black/30 border border-gray-700 p-3 rounded">
                      <p className="text-sm text-white font-medium">{scene.text_overlay}</p>
                    </div>
                  </div>
                  
                  <div className="flex flex-wrap gap-2">
                    {scene.keywords && scene.keywords.map((kw: string, i: number) => (
                      <span key={i} className="text-xs bg-blue-900/40 text-blue-300 px-2 py-1 rounded border border-blue-900/60">
                        {kw}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
              <div className="bg-black/20 px-6 py-3 border-t border-gray-800 flex justify-between items-center">
                <span className="text-xs text-gray-500">Transition: {scene.transition}</span>
                <div className="flex space-x-3">
                  <button className="text-xs text-blue-400 hover:text-blue-300">Edit Scene</button>
                  <button className="text-xs text-red-400 hover:text-red-300">Delete</button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
