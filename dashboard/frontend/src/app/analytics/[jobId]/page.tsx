"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

export default function AnalyticsPage({ params }: { params: { jobId: string } }) {
    const [analytics, setAnalytics] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch(`/api/content/${params.jobId}/analytics`)
            .then(res => res.json())
            .then(data => {
                if (data.success) setAnalytics(data.analytics);
                setLoading(false);
            });
    }, [params.jobId]);

    const handleSync = async () => {
        setLoading(true);
        await fetch(`/api/content/${params.jobId}/analytics/sync`, { method: "POST" });
        setTimeout(() => {
            fetch(`/api/content/${params.jobId}/analytics`)
                .then(res => res.json())
                .then(data => {
                    if (data.success) setAnalytics(data.analytics);
                    setLoading(false);
                });
        }, 5000); // give the task some time
    };

    return (
        <div className="p-8 max-w-5xl mx-auto space-y-8">
            <div className="flex justify-between items-center">
                <h1 className="text-3xl font-bold">Video Analytics</h1>
                <div className="space-x-4">
                    <button 
                        onClick={handleSync}
                        disabled={loading}
                        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
                    >
                        {loading ? "Syncing..." : "Sync Latest Data"}
                    </button>
                    <Link href="/library">
                        <button className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200">
                            Back to Library
                        </button>
                    </Link>
                </div>
            </div>

            {!analytics && !loading && (
                <div className="p-8 text-center text-gray-500 bg-white rounded-xl shadow-sm border">
                    No analytics data found. Click Sync to fetch from YouTube.
                </div>
            )}

            {analytics && (
                <>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        <div className="bg-white p-6 rounded-xl border shadow-sm">
                            <div className="text-sm text-gray-500 font-medium mb-1">Total Views</div>
                            <div className="text-3xl font-bold text-gray-900">{analytics.views.toLocaleString()}</div>
                        </div>
                        <div className="bg-white p-6 rounded-xl border shadow-sm">
                            <div className="text-sm text-gray-500 font-medium mb-1">Click-Through Rate</div>
                            <div className="text-3xl font-bold text-blue-600">{analytics.ctr.toFixed(1)}%</div>
                        </div>
                        <div className="bg-white p-6 rounded-xl border shadow-sm">
                            <div className="text-sm text-gray-500 font-medium mb-1">Retention</div>
                            <div className="text-3xl font-bold text-green-600">{analytics.retention.toFixed(1)}%</div>
                        </div>
                        <div className="bg-white p-6 rounded-xl border shadow-sm">
                            <div className="text-sm text-gray-500 font-medium mb-1">Engagement</div>
                            <div className="text-3xl font-bold text-purple-600">{analytics.likes + analytics.comments}</div>
                        </div>
                    </div>

                    {analytics.ai_insights && (
                        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-100 rounded-xl p-6 shadow-sm">
                            <div className="flex items-center space-x-3 mb-4">
                                <div className="text-blue-600">
                                    <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                                    </svg>
                                </div>
                                <h3 className="text-xl font-bold text-gray-900">AI Performance Insights</h3>
                            </div>
                            <div className="prose text-gray-800">
                                {analytics.ai_insights.split('\n').map((line: string, i: number) => (
                                    <p key={i}>{line}</p>
                                ))}
                            </div>
                        </div>
                    )}
                </>
            )}
        </div>
    );
}
