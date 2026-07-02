"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

interface LearningPath {
    id: string;
    title: string;
    description: string;
    nodes: any[];
}

export default function RoadmapPage() {
    const [paths, setPaths] = useState<LearningPath[]>([]);
    const [title, setTitle] = useState("");
    const [desc, setDesc] = useState("");

    const fetchPaths = () => {
        fetch("/api/learning-paths")
            .then(res => res.json())
            .then(data => {
                if (data.success) setPaths(data.paths);
            });
    }

    useEffect(() => {
        fetchPaths();
    }, []);

    const handleCreate = async () => {
        await fetch("/api/learning-paths", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description: desc })
        });
        setTitle("");
        setDesc("");
        fetchPaths();
    };

    return (
        <div className="p-8 max-w-6xl mx-auto space-y-8">
            <div className="flex justify-between items-center">
                <h1 className="text-3xl font-bold">Content Roadmap</h1>
                <Link href="/">
                    <button className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200">
                        Back to Dashboard
                    </button>
                </Link>
            </div>

            <div className="bg-white rounded-xl shadow-sm border p-6 space-y-4">
                <h2 className="text-xl font-bold">Create Learning Path</h2>
                <div className="flex space-x-4">
                    <input 
                        className="flex-1 p-3 border rounded-lg" 
                        placeholder="Path Title (e.g. Networking Fundamentals)"
                        value={title}
                        onChange={e => setTitle(e.target.value)}
                    />
                    <input 
                        className="flex-1 p-3 border rounded-lg" 
                        placeholder="Description"
                        value={desc}
                        onChange={e => setDesc(e.target.value)}
                    />
                    <button 
                        onClick={handleCreate}
                        className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium"
                    >
                        Create
                    </button>
                </div>
            </div>

            <div className="space-y-6">
                {paths.map(path => (
                    <div key={path.id} className="bg-white rounded-xl shadow-sm border overflow-hidden">
                        <div className="p-6 bg-gray-50 border-b">
                            <h2 className="text-xl font-bold text-gray-900">{path.title}</h2>
                            <p className="text-gray-500">{path.description}</p>
                        </div>
                        <div className="p-6">
                            {path.nodes.length === 0 ? (
                                <p className="text-gray-400 italic">No topics added to this path yet.</p>
                            ) : (
                                <ul className="space-y-3">
                                    {path.nodes.map((node, i) => (
                                        <li key={node.id} className="flex items-center space-x-3 text-gray-700">
                                            <span className="w-8 h-8 flex items-center justify-center bg-blue-100 text-blue-700 rounded-full font-bold text-sm">
                                                {i + 1}
                                            </span>
                                            <span>Job ID: {node.job_id}</span>
                                        </li>
                                    ))}
                                </ul>
                            )}
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
