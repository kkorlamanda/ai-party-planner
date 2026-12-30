import { useState, useEffect } from 'react';
import { getExecutions, type AgentExecution } from './api';
import { Activity, CheckCircle, AlertCircle, Clock, Search, RefreshCw, LayoutDashboard } from 'lucide-react';

function App() {
  const [executions, setExecutions] = useState<AgentExecution[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);

  const fetchData = async () => {
    try {
      if (executions.length === 0) setLoading(true); // Only show loading spinner on first load
      const data = await getExecutions();
      setExecutions(data);
      setError(null);
      if (!selectedId && data.length > 0) {
        setSelectedId(data[0].execution_id);
      }
    } catch (err: any) {
      console.error('Failed to fetch executions', err);
      setError(err.message || 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000); // Poll every 5s
    return () => clearInterval(interval);
  }, []);

  const selectedExecution = executions.find(e => e.execution_id === selectedId);

  return (
    <div className="flex h-screen bg-slate-50 text-slate-900">
      {/* Sidebar */}
      <div className="w-80 bg-white border-r border-slate-200 flex flex-col">
        <div className="p-4 border-b border-slate-200 flex items-center gap-2">
          <div className="bg-blue-600 p-2 rounded-lg text-white">
            <LayoutDashboard size={20} />
          </div>
          <h1 className="font-bold text-lg">Agent Monitor</h1>
        </div>

        <div className="flex-1 overflow-y-auto p-2 space-y-2">
          <div className="flex justify-between items-center px-2 py-1 text-xs font-semibold text-slate-500 uppercase tracking-wider">
            <span>Recent Executions</span>
            <button onClick={fetchData} className="p-1 hover:bg-slate-100 rounded">
              <RefreshCw size={14} />
            </button>
          </div>

          {error ? (
            <div className="p-4 text-center">
              <p className="text-red-500 text-sm mb-2">Connection Failed</p>
              <p className="text-xs text-slate-400 mb-2">{error}</p>
              <button onClick={fetchData} className="text-xs bg-slate-100 hover:bg-slate-200 px-2 py-1 rounded text-slate-600">Retry</button>
            </div>
          ) : loading && executions.length === 0 ? (
            <div className="text-center py-8 text-slate-400">Loading...</div>
          ) : executions.length === 0 ? (
            <div className="text-center py-8 text-slate-400 px-4">
              <p className="text-sm">No executions found.</p>
              <p className="text-xs mt-2">Start a new party plan to see agents in action.</p>
            </div>
          ) : (
            executions.map((exec) => (
              <button
                key={exec.execution_id}
                onClick={() => setSelectedId(exec.execution_id)}
                className={`w-full text-left p-3 rounded-xl border transition-all ${selectedId === exec.execution_id
                  ? 'bg-blue-50 border-blue-200 shadow-sm ring-1 ring-blue-100'
                  : 'bg-white border-slate-100 hover:border-slate-300 hover:shadow-sm'
                  }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <span className="font-medium text-slate-700">#{exec.execution_id}</span>
                  <StatusBadge status={exec.status} />
                </div>
                <div className="text-xs text-slate-500 flex items-center gap-1 mb-1">
                  <Clock size={12} />
                  {new Date(exec.started_at || '').toLocaleTimeString()}
                </div>
                {exec.status === 'running' && (
                  <div className="w-full bg-slate-100 h-1.5 rounded-full mt-2 overflow-hidden">
                    <div
                      className="bg-blue-500 h-full rounded-full transition-all duration-500"
                      style={{ width: `${exec.progress}%` }}
                    />
                  </div>
                )}
              </button>
            ))
          )}
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-y-auto bg-slate-50 p-8">
        {selectedExecution ? (
          <div className="max-w-4xl mx-auto space-y-6">
            <header className="flex justify-between items-start">
              <div>
                <h2 className="text-2xl font-bold text-slate-900 mb-1">
                  Execution #{selectedExecution.execution_id}
                </h2>
                <div className="flex items-center gap-4 text-sm text-slate-500">
                  <span className="flex items-center gap-1">
                    <Clock size={14} />
                    Started {new Date(selectedExecution.started_at || '').toLocaleString()}
                  </span>
                  {selectedExecution.completed_at && (
                    <span className="flex items-center gap-1">
                      <CheckCircle size={14} />
                      Completed {new Date(selectedExecution.completed_at).toLocaleString()}
                    </span>
                  )}
                </div>
              </div>
              <StatusBadge status={selectedExecution.status} size="lg" />
            </header>

            {/* Progress Card */}
            <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm">
              <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
                <Activity size={18} className="text-blue-500" />
                Pipeline Progress
              </h3>

              <div className="relative pt-4 pb-2">
                <div className="flex mb-2 items-center justify-between">
                  <div className="text-xs font-semibold inline-block py-1 px-2 uppercase rounded-full text-blue-600 bg-blue-200">
                    {selectedExecution.current_agent || 'Waiting...'}
                  </div>
                  <div className="text-right">
                    <span className="text-xs font-semibold inline-block text-blue-600">
                      {selectedExecution.progress}%
                    </span>
                  </div>
                </div>
                <div className="overflow-hidden h-2 mb-4 text-xs flex rounded bg-blue-100">
                  <div
                    style={{ width: `${selectedExecution.progress}%` }}
                    className="shadow-none flex flex-col text-center whitespace-nowrap text-white justify-center bg-blue-500 transition-all duration-500"
                  ></div>
                </div>
              </div>

              {selectedExecution.error && (
                <div className="mt-4 p-4 bg-red-50 border border-red-100 rounded-lg text-red-700 text-sm flex gap-3 items-start">
                  <AlertCircle className="shrink-0 mt-0.5" size={16} />
                  <div>
                    <span className="font-semibold block mb-1">Execution Failed</span>
                    {selectedExecution.error}
                  </div>
                </div>
              )}
            </div>

            {/* Agent Steps Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Just a placeholder for verified agent steps visualization 
                   In a real app, we'd fetch the detailed steps from the backend results
               */}
              <StepCard
                title="1. Chat Planning"
                status={getStepStatus(selectedExecution, 'ChatPlanningAgent', 0)}
                description="Initial requirement gathering and theme extraction"
              />
              <StepCard
                title="2. Product Search"
                status={getStepStatus(selectedExecution, 'ProductSearchAgent', 1)}
                description="Searching for products matching the theme"
              />
              <StepCard
                title="3. Venue & Food"
                status={getStepStatus(selectedExecution, 'VenueFoodAgent', 2)}
                description="Finding venues and catering options"
              />
              <StepCard
                title="4. Visual Generation"
                status={getStepStatus(selectedExecution, 'VisualGenerationAgent', 3)}
                description="Generating AI images for the event"
              />
              <StepCard
                title="5. Final Planning"
                status={getStepStatus(selectedExecution, 'FinalPlanningAgent', 4)}
                description="Consolidating all data into final plan"
              />
            </div>
          </div>
        ) : (
          <div className="h-full flex items-center justify-center text-slate-400">
            <div className="text-center">
              <Search size={48} className="mx-auto mb-4 opacity-50" />
              <p>Select an execution to view details</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function StatusBadge({ status, size = 'sm' }: { status: string; size?: 'sm' | 'lg' }) {
  const styles = {
    pending: 'bg-slate-100 text-slate-600 ring-slate-200',
    running: 'bg-blue-50 text-blue-700 ring-blue-200 animate-pulse',
    completed: 'bg-green-50 text-green-700 ring-green-200',
    failed: 'bg-red-50 text-red-700 ring-red-200',
  };

  const icons = {
    pending: <Clock size={size === 'lg' ? 16 : 12} />,
    running: <RefreshCw size={size === 'lg' ? 16 : 12} className="animate-spin" />,
    completed: <CheckCircle size={size === 'lg' ? 16 : 12} />,
    failed: <AlertCircle size={size === 'lg' ? 16 : 12} />,
  };

  return (
    <span className={`
      inline-flex items-center gap-1.5 font-medium rounded-full ring-1 ring-inset
      ${styles[status as keyof typeof styles] || styles.pending}
      ${size === 'lg' ? 'px-3 py-1 text-sm' : 'px-2 py-0.5 text-xs'}
    `}>
      {icons[status as keyof typeof icons]}
      <span className="capitalize">{status}</span>
    </span>
  );
}

function StepCard({ title, status, description }: { title: string; status: 'waiting' | 'active' | 'done' | 'error'; description: string }) {
  const statusStyles = {
    waiting: 'border-slate-200 bg-white opacity-60',
    active: 'border-blue-500 bg-blue-50 ring-1 ring-blue-500',
    done: 'border-green-200 bg-green-50',
    error: 'border-red-200 bg-red-50',
  };

  return (
    <div className={`p-4 rounded-xl border transition-all ${statusStyles[status]}`}>
      <h4 className="font-semibold text-slate-900 mb-1 flex justify-between">
        {title}
        {status === 'done' && <CheckCircle size={16} className="text-green-600" />}
        {status === 'active' && <RefreshCw size={16} className="text-blue-600 animate-spin" />}
      </h4>
      <p className="text-sm text-slate-500 leading-snug">{description}</p>
    </div>
  );
}

// Helper to guess step status based on global progress
// Real implementation would need detailed step tracking in backend
function getStepStatus(data: AgentExecution, agentName: string, index: number): 'waiting' | 'active' | 'done' | 'error' {
  if (data.status === 'failed' && data.current_agent === agentName) return 'error';
  if (data.status === 'completed') return 'done';

  const agents = ['ChatPlanningAgent', 'ProductSearchAgent', 'VenueFoodAgent', 'VisualGenerationAgent', 'FinalPlanningAgent'];
  const currentIndex = agents.indexOf(data.current_agent || '');

  if (currentIndex > index) return 'done';
  if (currentIndex === index) return 'active';
  return 'waiting';
}

export default App;
