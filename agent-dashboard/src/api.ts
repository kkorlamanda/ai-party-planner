import axios from 'axios';

const API_URL = 'http://localhost:8000/api/agents';

export interface AgentExecution {
    execution_id: number;
    status: 'pending' | 'running' | 'completed' | 'failed';
    current_agent: string | null;
    progress: number;
    started_at: string | null;
    completed_at: string | null;
    error: string | null;
}

export const getExecutions = async (): Promise<AgentExecution[]> => {
    const response = await axios.get(`${API_URL}/executions`);
    return response.data;
};

export const getStatus = async (id: number): Promise<AgentExecution> => {
    const response = await axios.get(`${API_URL}/status/${id}`);
    return response.data;
};
