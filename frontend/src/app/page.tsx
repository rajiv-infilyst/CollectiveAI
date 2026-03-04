"use client";
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Shield, BrainCircuit, Activity, AlertCircle, CheckCircle2, DollarSign, Database, UserSquare } from "lucide-react";

export default function Dashboard() {
  const [debtors, setDebtors] = useState([]);
  const [stats, setStats] = useState({ total_loans: 0, recovered: 0 });
  const [activeLog, setActiveLog] = useState<any>(null);
  const [loadingId, setLoadingId] = useState<number | null>(null);

  useEffect(() => {
    fetchData();
    const ws = new WebSocket("ws://localhost:8000/ws");
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "update") {
        setActiveLog(msg.data);
        fetchData(); // Refresh list after update
        setLoadingId(null);
      }
    };
    return () => ws.close();
  }, []);

  const fetchData = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/debtors");
      const data = await res.json();
      setDebtors(data);
      
      const statsRes = await fetch("http://localhost:8000/api/dashboard_stats");
      setStats(await statsRes.json());
    } catch (e) {
      console.error(e);
    }
  };

  const processAccount = async (debtorId: number, loanId: number) => {
    setLoadingId(loanId);
    await fetch(`http://localhost:8000/api/process_loan/${debtorId}/${loanId}`, { method: "POST" });
  };

  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex justify-between items-end pb-6 border-b border-white/10">
        <div>
          <h1 className="text-4xl font-extrabold tracking-tight bg-gradient-to-r from-purple-400 to-blue-400 text-transparent bg-clip-text flex items-center gap-3">
            <BrainCircuit className="w-10 h-10 text-purple-400" />
            RecovaryAI
          </h1>
          <p className="text-muted-foreground mt-2">Autonomous Multi-Agent Loan Recovery</p>
        </div>
        <div className="flex gap-4">
           <div className="glass px-6 py-3 rounded-xl flex items-center gap-4">
             <div className="p-2 bg-blue-500/20 rounded-lg text-blue-400"><Database className="w-5 h-5"/></div>
             <div>
               <p className="text-xs text-muted-foreground uppercase tracking-wider font-semibold">Total Loans</p>
               <p className="text-xl font-bold">{stats.total_loans}</p>
             </div>
           </div>
           <div className="glass px-6 py-3 rounded-xl flex items-center gap-4">
             <div className="p-2 bg-green-500/20 rounded-lg text-green-400"><DollarSign className="w-5 h-5"/></div>
             <div>
               <p className="text-xs text-muted-foreground uppercase tracking-wider font-semibold">Recovered</p>
               <p className="text-xl font-bold">{stats.recovered}</p>
             </div>
           </div>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Column: Accounts */}
        <div className="lg:col-span-2 space-y-6">
          <h2 className="text-xl font-semibold flex items-center gap-2"><UserSquare className="w-6 h-6 text-indigo-400"/> Delinquent Accounts</h2>
          <div className="space-y-4">
            {debtors.map((debtor: any) => (
              <motion.div key={debtor.id} layout initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass p-6 rounded-2xl">
                <div className="flex justify-between items-start mb-4">
                  <div>
                    <h3 className="text-lg font-bold">{debtor.name}</h3>
                    <p className="text-sm text-muted-foreground">{debtor.email} • {debtor.phone}</p>
                  </div>
                  <div className={`px-3 py-1 rounded-full text-xs font-bold border flex items-center gap-2
                    ${debtor.risk_score > 0.7 ? 'border-red-500/30 text-red-400 bg-red-500/10' : 
                      debtor.risk_score > 0.4 ? 'border-yellow-500/30 text-yellow-400 bg-yellow-500/10' : 
                      'border-green-500/30 text-green-400 bg-green-500/10'}`}>
                    <Activity className="w-3 h-3"/> Risk Score: {debtor.risk_score}
                  </div>
                </div>

                <div className="space-y-3">
                  {debtor.loans.map((loan: any) => (
                    <div key={loan.id} className="bg-white/5 border border-white/10 p-4 rounded-xl flex justify-between items-center group hover:bg-white/10 transition-all">
                      <div>
                        <p className="text-sm font-medium">Loan #{loan.id}</p>
                        <p className="text-xs text-muted-foreground mb-1">Due: {new Date(loan.due_date).toLocaleDateString()}</p>
                        <div className="flex items-center gap-4 mt-2">
                           <div>
                             <p className="text-[10px] uppercase text-muted-foreground font-bold">Principal</p>
                             <p className="font-mono text-sm">${loan.principal.toFixed(2)}</p>
                           </div>
                           <div>
                             <p className="text-[10px] uppercase text-red-400 font-bold">Outstanding</p>
                             <p className="font-mono text-sm">${loan.outstanding_balance.toFixed(2)}</p>
                           </div>
                        </div>
                      </div>
                      
                      <div className="flex items-center gap-4">
                        <span className={`text-xs px-2 py-1 rounded-md capitalize
                          ${loan.status === 'delinquent' ? 'bg-orange-500/20 text-orange-400' :
                            loan.status === 'resolved' ? 'bg-green-500/20 text-green-400' :
                            'bg-red-500/20 text-red-400'}`}>
                          {loan.status}
                        </span>
                        
                        <button 
                          onClick={() => processAccount(debtor.id, loan.id)}
                          disabled={loan.status === 'resolved' || loadingId === loan.id}
                          className="relative overflow-hidden bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-white text-sm font-semibold px-4 py-2 rounded-lg transition-all"
                        >
                          {loadingId === loan.id ? (
                            <span className="flex items-center gap-2">
                              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                              Agents Running...
                            </span>
                          ) : 'Run Agents'}
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Right Column: Live Orchestrator Feed */}
        <div className="space-y-6">
          <h2 className="text-xl font-semibold flex items-center gap-2"><Shield className="w-6 h-6 text-green-400"/> Live Agent Feed</h2>
          
          <AnimatePresence mode="popLayout">
            {activeLog && activeLog.status === "processed" ? (
              <motion.div 
                key={activeLog.debtor + Math.random()}
                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                className="glass p-6 rounded-2xl relative overflow-hidden"
              >
                {/* Visual Flair */}
                <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 blur-3xl rounded-full"></div>
                <div className="absolute bottom-0 left-0 w-32 h-32 bg-purple-500/10 blur-3xl rounded-full"></div>

                <div className="relative z-10">
                  <div className="flex items-center gap-3 mb-6">
                     <div className="p-2 bg-indigo-500/20 text-indigo-400 rounded-lg"><BrainCircuit size={20}/></div>
                     <div>
                       <h3 className="font-bold">Orchestrator Report</h3>
                       <p className="text-xs text-muted-foreground">Target: {activeLog.debtor}</p>
                     </div>
                  </div>

                  <div className="space-y-4 text-sm">
                    {/* Compliance Check Result */}
                    <div className="bg-black/20 p-4 rounded-xl border border-white/5">
                      <p className="text-xs uppercase text-muted-foreground font-bold mb-2 flex items-center gap-2">
                        <Shield size={14} className={activeLog.compliance_result.is_compliant ? "text-green-400" : "text-amber-400"}/>
                        Compliance Agent
                      </p>
                      {activeLog.compliance_result.is_compliant ? (
                        <div className="flex items-start gap-2 text-green-400 bg-green-500/10 p-3 rounded-lg">
                          <CheckCircle2 size={16} className="shrink-0 mt-0.5" />
                          <p>Message complies with all RAG regulations.</p>
                        </div>
                      ) : (
                        <div className="space-y-2">
                          <div className="flex items-start gap-2 text-amber-400 bg-amber-500/10 p-3 rounded-lg">
                            <AlertCircle size={16} className="shrink-0 mt-0.5" />
                            <p>{activeLog.compliance_result.reason}</p>
                          </div>
                          {activeLog.compliance_result.suggested_revision && (
                            <div className="pl-6 border-l-2 border-amber-500/30 ml-2">
                              <p className="text-xs text-muted-foreground">Auto-Revision applied.</p>
                            </div>
                          )}
                        </div>
                      )}
                    </div>

                    {/* Negotiator Output */}
                    <div className="bg-black/20 p-4 rounded-xl border border-white/5">
                      <p className="text-xs uppercase text-muted-foreground font-bold mb-2 flex items-center gap-2">
                        <UserSquare size={14} className="text-blue-400"/>
                        Negotiator Agent
                      </p>
                      <div className="bg-blue-500/10 border border-blue-500/20 p-3 rounded-lg text-blue-100 italic">
                        "{activeLog.final_message}"
                      </div>
                      <p className="text-xs text-right mt-2 text-muted-foreground">Status: Sent via SMS Mock</p>
                    </div>

                  </div>
                </div>
              </motion.div>
            ) : (
              <motion.div className="glass p-10 rounded-2xl flex flex-col items-center justify-center text-center text-muted-foreground border-dashed">
                <Activity className="w-12 h-12 mb-4 opacity-20" />
                <p>Waiting for orchestration process...</p>
                <p className="text-xs mt-2">Click "Run Agents" on an account.</p>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
        
      </div>
    </div>
  );
}
