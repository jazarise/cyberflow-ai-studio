'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

export default function StudioPage() {
  const [agents, setAgents] = useState<any[]>([]);
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [selectedWorkflow, setSelectedWorkflow] = useState<string | null>(null);
  const [workflowDetails, setWorkflowDetails] = useState<any | null>(null);

  useEffect(() => {
    fetchAgents();
    fetchWorkflows();
    
    // Auto refresh
    const interval = setInterval(() => {
      fetchWorkflows();
      if (selectedWorkflow) {
        fetchWorkflowDetails(selectedWorkflow);
      }
    }, 3000);
    
    return () => clearInterval(interval);
  }, [selectedWorkflow]);

  const fetchAgents = async () => {
    try {
      const res = await fetch('/api/studio/agents');
      if (res.ok) {
        const data = await res.json();
        setAgents(data.agents);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchWorkflows = async () => {
    try {
      const res = await fetch('/api/studio/workflows');
      if (res.ok) {
        const data = await res.json();
        setWorkflows(data.runs);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchWorkflowDetails = async (id: string) => {
    try {
      const res = await fetch(`/api/studio/workflows/${id}`);
      if (res.ok) {
        const data = await res.json();
        setWorkflowDetails(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleStartWorkflow = async () => {
    const topic = prompt("Enter a topic for the automated production workflow:");
    if (!topic) return;
    
    try {
      const res = await fetch('/api/studio/workflows/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          template_name: "standard_production",
          context: { topic }
        })
      });
      if (res.ok) {
        const data = await res.json();
        setSelectedWorkflow(data.workflow_id);
        fetchWorkflows();
        fetchWorkflowDetails(data.workflow_id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-12">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-500">Autonomous AI Studio</h1>
          <p className="text-gray-400 mt-2">Manage autonomous agents and production workflows.</p>
        </div>
        <Link href="/" className="text-sm bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg transition-colors border border-gray-700">
          ← Back to Dashboard
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Agent Registry */}
        <div className="lg:col-span-1 space-y-4">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-bold text-gray-200">Agent Roster</h2>
            <span className="text-xs bg-gray-800 text-gray-400 px-2 py-1 rounded">{agents.length} Online</span>
          </div>
          <div className="grid grid-cols-1 gap-3">
            {agents.map(agent => (
              <div key={agent.id} className="bg-gray-900 border border-gray-800 rounded-lg p-4 flex items-center justify-between group hover:border-gray-700 transition-colors">
                <div>
                  <div className="flex items-center space-x-2">
                    <span className={`w-2 h-2 rounded-full ${agent.status === 'IDLE' ? 'bg-gray-500' : 'bg-green-500 animate-pulse'}`}></span>
                    <h3 className="font-semibold text-gray-200">{agent.name}</h3>
                  </div>
                  <p className="text-xs text-gray-500 mt-1 line-clamp-1">{agent.role}</p>
                </div>
                <div className="text-right">
                  <div className="text-[10px] text-gray-500">Success</div>
                  <div className="text-xs text-green-400 font-mono">{agent.success_rate}%</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Workflow Orchestrator */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-bold text-gray-200">Production Workflows</h2>
            <button 
              onClick={handleStartWorkflow}
              className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors shadow-lg shadow-indigo-900/20 flex items-center space-x-2"
            >
              <span>+ New Production Run</span>
            </button>
          </div>
          
          {/* Active Workflows List */}
          <div className="flex space-x-3 overflow-x-auto pb-2">
            {workflows.map(wf => (
              <button 
                key={wf.id}
                onClick={() => { setSelectedWorkflow(wf.id); fetchWorkflowDetails(wf.id); }}
                className={`flex-shrink-0 w-64 p-3 rounded-lg border text-left transition-colors ${
                  selectedWorkflow === wf.id 
                  ? 'bg-indigo-900/40 border-indigo-500/50 text-indigo-100' 
                  : 'bg-gray-900 border-gray-800 text-gray-400 hover:bg-gray-800 hover:text-gray-200'
                }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-mono opacity-50 truncate w-32">{wf.id.split('-')[0]}...</span>
                  <span className={`text-[10px] px-2 py-0.5 rounded-full ${
                    wf.status === 'COMPLETED' ? 'bg-emerald-900/50 text-emerald-400' :
                    wf.status === 'FAILED' ? 'bg-red-900/50 text-red-400' :
                    'bg-blue-900/50 text-blue-400 animate-pulse'
                  }`}>{wf.status}</span>
                </div>
                <div className="font-medium text-sm truncate">{wf.context?.topic || wf.template_name}</div>
              </button>
            ))}
            {workflows.length === 0 && (
              <div className="text-sm text-gray-500 italic p-3">No active workflows</div>
            )}
          </div>
          
          {/* Workflow Details */}
          {workflowDetails ? (
            <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden mt-4">
              <div className="p-4 border-b border-gray-800 bg-gray-900/50 flex justify-between items-center">
                <h3 className="font-semibold text-gray-200">DAG Execution Trace</h3>
                <span className="text-xs font-mono text-gray-500">ID: {workflowDetails.run.id}</span>
              </div>
              
              {/* Steps Graph */}
              <div className="p-6 overflow-x-auto">
                <div className="flex items-center space-x-2 min-w-max">
                  {workflowDetails.steps.map((step: any, index: number) => (
                    <div key={step.id} className="flex items-center">
                      <div className={`flex flex-col items-center justify-center w-32 h-24 rounded-lg border p-2 text-center transition-colors relative ${
                        step.status === 'COMPLETED' ? 'bg-emerald-900/20 border-emerald-800/50 text-emerald-300' :
                        step.status === 'RUNNING' ? 'bg-blue-900/20 border-blue-500/50 text-blue-300 shadow-[0_0_15px_rgba(59,130,246,0.2)]' :
                        step.status === 'FAILED' ? 'bg-red-900/20 border-red-800/50 text-red-300' :
                        'bg-gray-800/30 border-gray-700/50 text-gray-500'
                      }`}>
                        {step.status === 'RUNNING' && (
                          <div className="absolute -top-1 -right-1 flex space-x-1">
                            <span className="flex h-3 w-3 relative">
                              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                              <span className="relative inline-flex rounded-full h-3 w-3 bg-blue-500"></span>
                            </span>
                          </div>
                        )}
                        <span className="text-xs opacity-60 mb-1">Step {index + 1}</span>
                        <span className="font-medium text-sm leading-tight">{step.agent_name}</span>
                        <span className="text-[10px] mt-2 opacity-80">{step.status}</span>
                      </div>
                      
                      {index < workflowDetails.steps.length - 1 && (
                        <div className="w-8 flex items-center justify-center">
                          <svg className={`w-5 h-5 ${step.status === 'COMPLETED' ? 'text-emerald-500/50' : 'text-gray-700'}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17 8l4 4m0 0l-4 4m4-4H3"></path>
                          </svg>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
              
              {/* Logs */}
              <div className="border-t border-gray-800 bg-[#0d1117] p-4">
                <h4 className="text-xs font-semibold text-gray-500 mb-3 uppercase tracking-wider">Live Agent Logs</h4>
                <div className="h-48 overflow-y-auto space-y-1 font-mono text-[11px]">
                  {workflowDetails.logs.map((log: any) => (
                    <div key={log.id} className="flex space-x-3">
                      <span className="text-gray-600 shrink-0">{new Date(log.timestamp).toLocaleTimeString()}</span>
                      <span className={`shrink-0 w-16 ${
                        log.level === 'ERROR' ? 'text-red-400' : 
                        log.level === 'WARNING' ? 'text-yellow-400' : 
                        'text-blue-400'
                      }`}>[{log.level}]</span>
                      <span className="text-fuchsia-400 shrink-0 w-32">[{log.agent_name}]</span>
                      <span className="text-gray-300">{log.message}</span>
                    </div>
                  ))}
                  {workflowDetails.logs.length === 0 && (
                    <div className="text-gray-600 italic">Waiting for logs...</div>
                  )}
                </div>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 border border-dashed border-gray-800 rounded-xl text-gray-500">
              <p>Select a workflow to view execution details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
