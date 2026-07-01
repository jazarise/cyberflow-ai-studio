import React from 'react';

export type Job = {
  id: string;
  lesson_id: string;
  status: string;
  brand: string;
  progress: number;
};

interface JobTableProps {
  jobs: Job[];
  onApprove?: (jobId: string) => void;
}

export function JobTable({ jobs, onApprove }: JobTableProps) {
  return (
    <div className="overflow-x-auto rounded-lg border border-gray-700 bg-gray-900">
      <table className="min-w-full divide-y divide-gray-800">
        <thead className="bg-gray-800">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Job ID</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Brand</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Lesson</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Status</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Progress</th>
            <th className="px-6 py-3 text-right text-xs font-medium text-gray-300 uppercase tracking-wider">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-800">
          {jobs.map((job) => (
            <tr key={job.id}>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">{job.id}</td>
              <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-white">{job.brand}</td>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">{job.lesson_id}</td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">
                <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full 
                  ${job.status === 'completed' ? 'bg-green-900 text-green-300' : 
                    job.status === 'rendering' ? 'bg-blue-900 text-blue-300' : 
                    'bg-gray-700 text-gray-300'}`}>
                  {job.status}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">
                <div className="w-full bg-gray-700 rounded-full h-2.5">
                  <div className="bg-blue-500 h-2.5 rounded-full" style={{ width: `${job.progress}%` }}></div>
                </div>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                {job.status === 'WAITING_REVIEW' && (
                  <button 
                    onClick={() => onApprove && onApprove(job.id)}
                    className="text-emerald-400 hover:text-emerald-300 mr-4 font-bold"
                  >
                    Approve
                  </button>
                )}
                <button className="text-blue-400 hover:text-blue-300">Retry</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
