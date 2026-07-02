"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

export default function ResearchPage() {
    const [topicSearch, setTopicSearch] = useState("");
    const [knowledge, setKnowledge] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);

    const handleSearch = async () => {
        if (!topicSearch.trim()) return;
        setLoading(true);
        try {
            const res = await fetch(`/api/research/knowledge/${encodeURIComponent(topicSearch)}`);
            const data = await res.json();
            if (data.success) {
                setKnowledge(data.knowledge);
            }
        } catch (e) {
            console.error(e);
        }
        setLoading(false);
    };

    return (
        <div className="p-8 max-w-6xl mx-auto space-y-8 bg-gray-50 min-h-screen font-sans">
            <div className="flex justify-between items-center bg-white p-6 rounded-xl shadow-sm border border-gray-200">
                <div className="space-y-1">
                    <h1 className="text-3xl font-bold text-gray-900 tracking-tight">Research & Knowledge Base</h1>
                    <p className="text-gray-500 font-medium">Fact Verification & Trusted Sources</p>
                </div>
                <div className="space-x-3">
                    <Link href="/">
                        <button className="px-5 py-2.5 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200 transition-all shadow-sm">
                            Dashboard
                        </button>
                    </Link>
                </div>
            </div>

            {/* Trusted Sources */}
            <div className="bg-white rounded-xl shadow-sm border p-6 space-y-4">
                <h2 className="text-xl font-bold text-gray-900">Active Trusted Authorities</h2>
                <div className="flex flex-wrap gap-2">
                    {["RFC Editor", "NIST", "MITRE ATT&CK", "OWASP", "CISA", "Microsoft Learn"].map(src => (
                        <span key={src} className="px-3 py-1 bg-green-100 text-green-800 text-sm font-medium rounded-full border border-green-200">
                            ✓ {src}
                        </span>
                    ))}
                </div>
                <p className="text-sm text-gray-500 mt-2">The AI Research Engine is restricted to extracting factual claims from these simulated authorities.</p>
            </div>

            {/* Knowledge Base Explorer */}
            <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
                <div className="p-6 border-b bg-gray-50">
                    <h2 className="text-xl font-bold text-gray-900 mb-4">Explore Knowledge Base</h2>
                    <div className="flex space-x-2">
                        <input
                            type="text"
                            placeholder="Enter a topic (e.g. TCP, Cross-Site Scripting)"
                            value={topicSearch}
                            onChange={(e) => setTopicSearch(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                            className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                        />
                        <button 
                            onClick={handleSearch}
                            disabled={loading}
                            className="px-6 py-2 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
                        >
                            {loading ? "Searching..." : "Lookup Topic"}
                        </button>
                    </div>
                </div>
                
                {knowledge.length > 0 ? (
                    <div className="p-6 grid gap-4 md:grid-cols-2">
                        {knowledge.map((k) => (
                            <div key={k.id} className="border rounded-lg p-4 bg-gray-50 flex flex-col justify-between">
                                <div>
                                    <div className="flex justify-between items-start mb-2">
                                        <span className="text-xs font-bold uppercase tracking-wider text-indigo-600 bg-indigo-100 px-2 py-1 rounded">
                                            {k.category}
                                        </span>
                                        <span className="text-xs font-medium text-gray-500">
                                            Conf: {k.confidence_score}%
                                        </span>
                                    </div>
                                    <p className="text-gray-800 text-sm">{k.content}</p>
                                </div>
                                <div className="mt-4 pt-3 border-t text-xs font-mono text-gray-500 flex items-center">
                                    <svg className="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 20 20"><path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z"/><path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clipRule="evenodd"/></svg>
                                    Citation: {k.source}
                                </div>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="p-12 text-center text-gray-500">
                        {topicSearch && !loading ? "No knowledge found for this topic." : "Search for a topic to view its verified knowledge chunks."}
                    </div>
                )}
            </div>
        </div>
    );
}
