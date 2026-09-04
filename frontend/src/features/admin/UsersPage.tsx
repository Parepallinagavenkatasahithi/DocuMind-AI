import React, { useEffect, useState } from 'react';
import { Users, Shield, Clock, FileText, UserPlus, Lock } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { AuditLog, WorkspaceMember, WorkspaceRole } from '../../types';

export const UsersPage: React.FC = () => {
  const [members, setMembers] = useState<WorkspaceMember[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [activeTab, setActiveTab] = useState<'MEMBERS' | 'AUDIT'>('MEMBERS');

  const fetchMembers = async () => {
    try {
      const data = await apiRequest<WorkspaceMember[]>('/workspaces/members');
      setMembers(data);
    } catch (err) {
      console.error('Failed fetching workspace members:', err);
    }
  };

  const fetchAuditLogs = async () => {
    try {
      const data = await apiRequest<AuditLog[]>('/audit/logs');
      setAuditLogs(data);
    } catch (err) {
      console.error('Failed fetching audit logs:', err);
    }
  };

  useEffect(() => {
    fetchMembers();
    fetchAuditLogs();
  }, []);

  const handleRoleChange = async (memberId: string, newRole: WorkspaceRole) => {
    try {
      await apiRequest(`/workspaces/members/${memberId}/role`, {
        method: 'PUT',
        body: JSON.stringify({ role: newRole }),
      });
      fetchMembers();
      fetchAuditLogs();
    } catch (err: any) {
      alert(err.message || 'Failed updating member role.');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Users, Roles & Security Audit</h1>
        <p className="text-xs text-warm-muted mt-0.5">Manage workspace member permissions and inspect security audit logs</p>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-warm-border gap-4 text-xs font-medium">
        <button
          onClick={() => setActiveTab('MEMBERS')}
          className={`pb-2 border-b-2 font-semibold transition-colors ${
            activeTab === 'MEMBERS' ? 'border-olive text-olive' : 'border-transparent text-warm-muted hover:text-warm-text'
          }`}
        >
          Workspace Members ({members.length})
        </button>
        <button
          onClick={() => setActiveTab('AUDIT')}
          className={`pb-2 border-b-2 font-semibold transition-colors ${
            activeTab === 'AUDIT' ? 'border-olive text-olive' : 'border-transparent text-warm-muted hover:text-warm-text'
          }`}
        >
          Security Audit Logs ({auditLogs.length})
        </button>
      </div>

      {activeTab === 'MEMBERS' ? (
        <div className="bg-warm-surface border border-warm-border rounded-xl shadow-sm overflow-hidden">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-warm-bg border-b border-warm-border text-warm-muted font-medium">
                <th className="py-3 px-4">User</th>
                <th className="py-3 px-4">Email</th>
                <th className="py-3 px-4">Assigned Role</th>
                <th className="py-3 px-4 text-right">Actions</th>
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
                      value={m.role}
                      onChange={(e) => handleRoleChange(m.id, e.target.value as WorkspaceRole)}
                      className="px-2 py-1 bg-warm-bg border border-warm-border rounded text-[11px] font-medium text-warm-text focus:outline-none"
                    >
                      {['OWNER', 'ADMIN', 'EDITOR', 'VIEWER'].map((r) => (
                        <option key={r} value={r}>
                          {r}
                        </option>
                      ))}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="bg-warm-surface border border-warm-border rounded-xl shadow-sm overflow-hidden">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-warm-bg border-b border-warm-border text-warm-muted font-medium">
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4">Action</th>
                <th className="py-3 px-4">Resource</th>
                <th className="py-3 px-4">Resource ID</th>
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
                  <td className="py-2.5 px-4 text-warm-muted truncate max-w-[150px]">{log.resource_id || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
