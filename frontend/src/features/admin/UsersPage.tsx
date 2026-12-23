import React, { useEffect, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { useAuth } from '../../store/AuthContext';
import { AuditLog, WorkspaceMember, WorkspaceRole } from '../../types';

export const UsersPage: React.FC = () => {
  const { activeWorkspace } = useAuth();
  const [members, setMembers] = useState<WorkspaceMember[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [activeTab, setActiveTab] = useState<'MEMBERS' | 'AUDIT'>('MEMBERS');
  const [error, setError] = useState('');
  const [auditError, setAuditError] = useState('');

  const fetchMembers = async () => {
    setError('');
    try {
      const data = await apiRequest<WorkspaceMember[]>('/workspaces/members');
      setMembers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed loading workspace members.');
    }
  };

  const fetchAuditLogs = async () => {
    setAuditError('');
    try {
      const data = await apiRequest<AuditLog[]>('/audit/logs');
      setAuditLogs(data);
    } catch (err) {
      setAuditLogs([]);
      setAuditError(err instanceof Error ? err.message : 'Audit log access restricted to admins.');
    }
  };

  useEffect(() => {
    fetchMembers();
    fetchAuditLogs();
  }, [activeWorkspace?.id]);

  const handleRoleChange = async (memberId: string, newRole: WorkspaceRole) => {
    setError('');
    try {
      await apiRequest(`/workspaces/members/${memberId}/role`, {
        method: 'PUT',
        body: JSON.stringify({ role: newRole }),
      });
      fetchMembers();
      fetchAuditLogs();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed updating member role.');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">
          Users, Roles &amp; Security Audit
        </h1>
        <p className="text-xs text-warm-muted mt-0.5">
          Manage workspace member permissions and inspect security audit logs
        </p>
      </div>

      {error && (
        <div role="alert" className="p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="flex border-b border-warm-border gap-4 text-xs font-medium">
        <button
          type="button"
          onClick={() => setActiveTab('MEMBERS')}
          className={`pb-2 border-b-2 font-semibold ${
            activeTab === 'MEMBERS' ? 'border-olive text-olive' : 'border-transparent text-warm-muted hover:text-warm-text'
          }`}
        >
          Workspace Members ({members.length})
        </button>
        <button
          type="button"
          onClick={() => setActiveTab('AUDIT')}
          className={`pb-2 border-b-2 font-semibold ${
            activeTab === 'AUDIT' ? 'border-olive text-olive' : 'border-transparent text-warm-muted hover:text-warm-text'
          }`}
        >
          Security Audit Logs ({auditLogs.length})
        </button>
      </div>

      {activeTab === 'MEMBERS' ? (
        <div className="bg-warm-surface border border-warm-border rounded-xl shadow-sm overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-warm-bg border-b border-warm-border text-warm-muted font-medium">
                <th scope="col" className="py-3 px-4">User</th>
                <th scope="col" className="py-3 px-4">Email</th>
                <th scope="col" className="py-3 px-4">Assigned Role</th>
                <th scope="col" className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-warm-border/60">
              {members.map((m) => (
                <tr key={m.id} className="hover:bg-warm-bg/50">
                  <td className="py-3 px-4 font-semibold text-warm-text">
                    {m.user?.full_name || 'Workspace Member'}
                  </td>
                  <td className="py-3 px-4 text-warm-muted">{m.user?.email}</td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 text-[10px] font-bold bg-olive-light text-olive rounded border border-olive/20">
                      {m.role}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <select
                      aria-label={`Role for ${m.user?.email || m.id}`}
                      value={m.role}
                      onChange={(e) => handleRoleChange(m.id, e.target.value as WorkspaceRole)}
                      className="px-2 py-1 bg-warm-bg border border-warm-border rounded text-[11px] font-medium text-warm-text"
                    >
                      {['OWNER', 'ADMIN', 'EDITOR', 'VIEWER'].map((r) => (
                        <option key={r} value={r}>{r}</option>
                      ))}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : auditError ? (
        <div role="alert" className="p-4 bg-warm-surface border border-warm-border rounded-xl text-xs text-warm-muted">
          {auditError}
        </div>
      ) : (
        <div className="bg-warm-surface border border-warm-border rounded-xl shadow-sm overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-warm-bg border-b border-warm-border text-warm-muted font-medium">
                <th scope="col" className="py-3 px-4">Timestamp</th>
                <th scope="col" className="py-3 px-4">Action</th>
                <th scope="col" className="py-3 px-4">Resource</th>
                <th scope="col" className="py-3 px-4">Resource ID</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-warm-border/60 font-mono text-[11px]">
              {auditLogs.map((log) => (
                <tr key={log.id} className="hover:bg-warm-bg/50">
                  <td className="py-2.5 px-4 text-warm-muted">
                    {new Date(log.created_at).toLocaleString()}
                  </td>
                  <td className="py-2.5 px-4 font-bold text-olive">{log.action}</td>
                  <td className="py-2.5 px-4 text-warm-text">{log.resource_type}</td>
                  <td className="py-2.5 px-4 text-warm-muted truncate max-w-[150px]">
                    {log.resource_id || '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
