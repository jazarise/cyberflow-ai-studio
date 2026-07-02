"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

interface ContentJob {
    id: string;
    topic: string;
    difficulty: string;
    status: string;
    created_at: string;
}

export default function LibraryPage() {
    const [jobs, setJobs] = useState<ContentJob[]>([]);
    const [search, setSearch] = useState("");

    useEffect(() => {
        fetch("/api/library")
            .then(res => res.json())
            .then(data => {
                if (data.success) setJobs(data.items);
            });
    }, []);

    const handleSearch = () => {
        fetch(`/api/library/search?q=${search}`)
            .then(res => res.json())
            .then(data => {
                if (data.success) setJobs(data.items);
            });
    }

    return (
        <div className="p-8 max-w-6xl mx-auto space-y-8">
            <div className="flex justify-between items-center">
                <h1 className="text-3xl font-bold">Content Library</h1>
                <Link href="/">
                    <button className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors">
                        Back to Dashboard
                    </button>
                </Link>
            </div>
            
            <div className="flex space-x-4">
                <input 
                    type="text" 
                    placeholder="Search topics or scripts..." 
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    className="flex-1 p-3 border rounded-lg shadow-sm"
                />
                <button 
                    onClick={handleSearch}
                    className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors shadow-sm font-medium"
                >
                    Search
                </button>
            </div>

            <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
                <table className="w-full text-left">
                    <thead className="bg-gray-50 border-b">
                        <tr>
                            <th className="p-4 font-semibold text-gray-600">Topic</th>
                            <th className="p-4 font-semibold text-gray-600">Difficulty</th>
                            <th className="p-4 font-semibold text-gray-600">Status</th>
                            <th className="p-4 font-semibold text-gray-600">Created</th>
                            <th className="p-4 font-semibold text-gray-600">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y">
                        {jobs.map(job => (
                            <tr key={job.id} className="hover:bg-gray-50 transition-colors">
                                <td className="p-4 font-medium text-gray-900">{job.topic}</td>
                                <td className="p-4 text-gray-600">{job.difficulty}</td>
                                <td className="p-4">
                                    <span className="px-2 py-1 bg-blue-50 text-blue-700 rounded-full text-sm font-medium">
                                        {job.status}
                                    </span>
                                </td>
                                <td className="p-4 text-gray-600">{new Date(job.created_at).toLocaleDateString()}</td>
                                <td className="p-4 space-x-3">
                                    <Link href={`/analytics/${job.id}`}>
                                        <button className="text-blue-600 hover:text-blue-800 font-medium text-sm">
                                            Analytics
                                        </button>
                                    </Link>
                                    <Link href={`/render/${job.id}`}>
                                        <button className="text-gray-600 hover:text-gray-900 font-medium text-sm">
                                            View Job
                                        </button>
                                    </Link>
                                </td>
                            </tr>
                        ))}
                        {jobs.length === 0 && (
                            <tr>
                                <td colSpan={5} className="p-8 text-center text-gray-500">
                                    No content found. Create a video first.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
