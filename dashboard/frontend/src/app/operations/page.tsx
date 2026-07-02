"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

export default function OperationsPage() {
    const [health, setHealth] = useState<any>(null);
    const [metrics, setMetrics] = useState<any>(null);
    const [backups, setBackups] = useState<any[]>([]);

    const fetchData = () => {
        fetch("/api/system/status")
            .then(res => res.json())
            .then(data => {
                setHealth(data.health);
                setMetrics(data.metrics);
            });
        
        fetch("/api/system/backups")
            .then(res => res.json())
            .then(data => {
                if (data.success) setBackups(data.backups);
            });
    };

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 10000); // refresh every 10s
        return () => clearInterval(interval);
    }, []);

    const handleBackup = async () => {
        await fetch("/api/system/backup", { method: "POST" });
        fetchData();
    };

    if (!health || !metrics) return <div className="p-8 text-center">Loading Operations Dashboard...</div>;

    return (
        <div className="p-8 max-w-6xl mx-auto space-y-8 bg-gray-50 min-h-screen font-sans">
            <div className="flex justify-between items-center bg-white p-6 rounded-xl shadow-sm border border-gray-200">
                <div className="space-y-1">
                    <h1 className="text-3xl font-bold text-gray-900 tracking-tight">System Operations</h1>
                    <p className="text-gray-500 font-medium">Environment: <span className="text-blue-600 font-bold uppercase">Production</span></p>
                </div>
                <div className="space-x-3">
                    <button 
                        onClick={handleBackup}
                        className="px-5 py-2.5 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 transition-all shadow-sm"
                    >
                        Create Backup
                    </button>
                    <Link href="/">
                        <button className="px-5 py-2.5 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200 transition-all shadow-sm">
                            Dashboard
                        </button>
                    </Link>
                </div>
            </div>

            {/* Health Status */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col justify-between">
                    <div className="text-sm font-semibold text-gray-500 uppercase tracking-wide">System Status</div>
                    <div className="mt-2 text-2xl font-bold flex items-center">
                        <span className={`w-3 h-3 rounded-full mr-2 ${health.status === 'healthy' ? 'bg-green-500' : 'bg-red-500'}`}></span>
                        <span className={health.status === 'healthy' ? 'text-green-600' : 'text-red-600'}>
                            {health.status.toUpperCase()}
                        </span>
                    </div>
                </div>
                <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col justify-between">
                    <div className="text-sm font-semibold text-gray-500 uppercase tracking-wide">Database</div>
                    <div className="mt-2 text-2xl font-bold text-gray-900">
                        {health.database === 'ok' ? 'Connected' : 'Error'}
                    </div>
                </div>
                <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col justify-between">
                    <div className="text-sm font-semibold text-gray-500 uppercase tracking-wide">Gemini API</div>
                    <div className="mt-2 text-lg font-bold text-gray-900">
                        {health.gemini === 'configured' ? 'Configured' : 'Missing Key'}
                    </div>
                </div>
                <div className="bg-white p-6 rounded-xl border shadow-sm flex flex-col justify-between">
                    <div className="text-sm font-semibold text-gray-500 uppercase tracking-wide">Telegram</div>
                    <div className="mt-2 text-lg font-bold text-gray-900">
                        {health.telegram === 'configured' ? 'Configured' : 'Missing Config'}
                    </div>
                </div>
            </div>

            {/* Metrics */}
            <div className="bg-white rounded-xl shadow-sm border p-6 space-y-6">
                <h2 className="text-xl font-bold text-gray-900">Real-Time Metrics</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                    <div>
                        <div className="text-sm text-gray-500 mb-1">CPU Usage</div>
                        <div className="text-2xl font-bold text-blue-600">{metrics.cpu_percent}%</div>
                        <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                            <div className="bg-blue-600 h-2 rounded-full" style={{ width: `${metrics.cpu_percent}%` }}></div>
                        </div>
                    </div>
                    <div>
                        <div className="text-sm text-gray-500 mb-1">Memory Usage</div>
                        <div className="text-2xl font-bold text-purple-600">{metrics.memory_mb} MB</div>
                    </div>
                    <div>
                        <div className="text-sm text-gray-500 mb-1">Uptime</div>
                        <div className="text-2xl font-bold text-gray-900">{Math.floor(metrics.uptime_seconds / 3600)}h {Math.floor((metrics.uptime_seconds % 3600)/60)}m</div>
                    </div>
                    <div>
                        <div className="text-sm text-gray-500 mb-1">Active Tasks</div>
                        <div className="text-2xl font-bold text-orange-600">{metrics.active_tasks}</div>
                    </div>
                </div>
            </div>

            {/* Backups */}
            <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
                <div className="px-6 py-4 border-b bg-gray-50 flex justify-between items-center">
                    <h2 className="text-xl font-bold text-gray-900">Database Backups</h2>
                    <span className="text-sm font-medium text-gray-500">Automated Daily Backups Active</span>
                </div>
                <table className="w-full text-left">
                    <thead className="text-sm font-semibold text-gray-500 uppercase tracking-wider bg-gray-50 border-b">
                        <tr>
                            <th className="px-6 py-3">Filename</th>
                            <th className="px-6 py-3">Size</th>
                            <th className="px-6 py-3">Created</th>
                            <th className="px-6 py-3 text-right">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y text-gray-700">
                        {backups.map(b => (
                            <tr key={b.filename} className="hover:bg-gray-50 transition-colors">
                                <td className="px-6 py-4 font-mono text-sm font-medium text-gray-900">{b.filename}</td>
                                <td className="px-6 py-4">{b.size_mb} MB</td>
                                <td className="px-6 py-4">{new Date(b.created_at).toLocaleString()}</td>
                                <td className="px-6 py-4 text-right">
                                    <button 
                                        className="text-indigo-600 hover:text-indigo-900 font-medium text-sm disabled:opacity-50"
                                        onClick={() => alert("Restore feature requires server restart and is disabled in UI MVP.")}
                                    >
                                        Restore
                                    </button>
                                </td>
                            </tr>
                        ))}
                        {backups.length === 0 && (
                            <tr>
                                <td colSpan={4} className="px-6 py-8 text-center text-gray-500">
                                    No backups found.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
