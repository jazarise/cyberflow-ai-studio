'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

export default function AdminPage() {
  const [orgs, setOrgs] = useState<any[]>([]);
  const [apiKeys, setApiKeys] = useState<any[]>([]);
  const [webhooks, setWebhooks] = useState<any[]>([]);
  const [plugins, setPlugins] = useState<any[]>([]);
  const [newKeyName, setNewKeyName] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [orgRes, keysRes, hooksRes, plugRes] = await Promise.all([
        fetch('/api/admin/orgs'),
        fetch('/api/admin/apikeys'),
        fetch('/api/admin/webhooks'),
        fetch('/api/admin/plugins')
      ]);
      
      if (orgRes.ok) setOrgs((await orgRes.json()).organizations);
      if (keysRes.ok) setApiKeys((await keysRes.json()).api_keys);
      if (hooksRes.ok) setWebhooks((await hooksRes.json()).webhooks);
      if (plugRes.ok) setPlugins((await plugRes.json()).plugins);
    } catch (err) {
      console.error(err);
    }
  };

  const createApiKey = async () => {
    if (!newKeyName) return;
    try {
      const res = await fetch('/api/admin/apikeys', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: newKeyName })
      });
      if (res.ok) {
        setNewKeyName('');
        fetchData();
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-gray-400 to-white">Enterprise Administration</h1>
          <p className="text-gray-400 mt-2">Manage Organizations, API Keys, Webhooks, and Plugins.</p>
        </div>
        <Link href="/" className="text-sm bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg transition-colors border border-gray-700">
          ← Back to Dashboard
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Organizations & Teams */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
          <h2 className="text-xl font-bold text-gray-200 mb-4">Organizations</h2>
          <div className="space-y-3">
            {orgs.map(org => (
              <div key={org.id} className="p-4 border border-gray-800 bg-gray-900/50 rounded-lg flex justify-between items-center">
                <div>
                  <div className="font-semibold">{org.name}</div>
                  <div className="text-xs text-gray-500 font-mono mt-1">{org.id}</div>
                </div>
                <span className="px-2 py-1 bg-indigo-900/50 text-indigo-400 text-xs rounded-full">{org.tier}</span>
              </div>
            ))}
            {orgs.length === 0 && <div className="text-gray-500 italic text-sm">No organizations found</div>}
          </div>
        </div>

        {/* API Keys */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-200">Public API Keys</h2>
            <div className="flex space-x-2">
              <input 
                type="text" 
                placeholder="Key Name" 
                className="bg-gray-800 border border-gray-700 rounded px-3 py-1 text-sm text-white"
                value={newKeyName}
                onChange={e => setNewKeyName(e.target.value)}
              />
              <button 
                onClick={createApiKey}
                className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-1 text-sm rounded transition-colors"
              >
                + Create Key
              </button>
            </div>
          </div>
          <div className="space-y-3">
            {apiKeys.map(key => (
              <div key={key.id} className="p-4 border border-gray-800 bg-gray-900/50 rounded-lg">
                <div className="flex justify-between mb-2">
                  <span className="font-semibold">{key.name}</span>
                  <span className="text-xs text-gray-500">Last used: {key.last_used ? new Date(key.last_used).toLocaleString() : 'Never'}</span>
                </div>
                <div className="bg-black/50 p-2 rounded text-xs font-mono text-gray-400 select-all overflow-x-auto">
                  {key.key}
                </div>
              </div>
            ))}
            {apiKeys.length === 0 && <div className="text-gray-500 italic text-sm">No API keys generated</div>}
          </div>
        </div>

        {/* Webhooks */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-200">Webhooks</h2>
            <button className="bg-gray-800 hover:bg-gray-700 text-white px-3 py-1 text-sm rounded transition-colors">
              + Add Webhook
            </button>
          </div>
          <div className="space-y-3">
            {webhooks.map(hook => (
              <div key={hook.id} className="p-4 border border-gray-800 bg-gray-900/50 rounded-lg flex items-center justify-between">
                <div>
                  <div className="font-semibold text-sm truncate w-64">{hook.url}</div>
                  <div className="flex space-x-2 mt-2">
                    {hook.events.map((e: string) => (
                      <span key={e} className="text-[10px] bg-gray-800 px-1.5 py-0.5 rounded text-gray-400">{e}</span>
                    ))}
                  </div>
                </div>
                <div>
                  <span className={`w-3 h-3 inline-block rounded-full ${hook.active ? 'bg-green-500' : 'bg-red-500'}`}></span>
                </div>
              </div>
            ))}
            {webhooks.length === 0 && <div className="text-gray-500 italic text-sm">No webhooks configured</div>}
          </div>
        </div>

        {/* Plugin Registry */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
          <h2 className="text-xl font-bold text-gray-200 mb-4">Plugin Ecosystem</h2>
          <div className="space-y-3">
            {plugins.map(plugin => (
              <div key={plugin.id} className="p-4 border border-gray-800 bg-gray-900/50 rounded-lg flex justify-between items-center">
                <div>
                  <div className="font-semibold flex items-center space-x-2">
                    <span>{plugin.name}</span>
                    <span className="text-[10px] bg-gray-800 px-1.5 rounded text-gray-400">v{plugin.version}</span>
                  </div>
                  <div className="text-xs text-gray-500 mt-1">{plugin.id}</div>
                </div>
                <div className="flex items-center space-x-3">
                  <span className="text-xs font-medium text-emerald-400">Enabled</span>
                </div>
              </div>
            ))}
            {plugins.length === 0 && <div className="text-gray-500 italic text-sm">No plugins registered</div>}
          </div>
        </div>

      </div>
    </div>
  );
}
