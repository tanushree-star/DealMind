"use client";

import Recorder from "../components/Recorder";
import { useState } from "react";

export default function Home() {
  const [dealId, setDealId] = useState("acme-corp");
  const [callId, setCallId] = useState("call1");
  const [transcript, setTranscript] = useState("");
  const [memory, setMemory] = useState<any>(null);
  const [followup, setFollowup] = useState("");
  const [prepDoc, setPrepDoc] = useState("");
  const [costData, setCostData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [activeAction, setActiveAction] = useState("");
  const [toast, setToast] = useState("");

  const apiBase = "http://127.0.0.1:8001";

  async function ingestTranscript() {
    setLoading(true);
    setActiveAction("Ingesting transcript...");
    try {
      const res = await fetch(`${apiBase}/ingest-transcript`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ deal_id: dealId, call_id: callId, transcript }),
      });
      const data = await res.json();
      setMemory(data);
    } catch (e: any) {
      alert("Ingest failed: " + e.message);
    }
    setLoading(false);
    setActiveAction("");
  }

  async function refreshDeal() {
    setLoading(true);
    setActiveAction("Loading deal memory...");
    const res = await fetch(`${apiBase}/deal/${dealId}`);
    const data = await res.json();
    setMemory(data);
    setLoading(false);
    setActiveAction("");
  }

  async function draftFollowup() {
    setLoading(true);
    setActiveAction("Drafting follow-up email...");
    const res = await fetch(`${apiBase}/draft-followup`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        deal_id: dealId,
        recipient_name: "Sarah",
        goal: "Draft a follow-up to Sarah for tomorrow",
      }),
    });
    const data = await res.json();
    setFollowup(data.email || JSON.stringify(data));
    setLoading(false);
    setActiveAction("");
    loadCost();
  }

  async function buildPrep() {
    setLoading(true);
    setActiveAction("Building prep doc...");
    const res = await fetch(`${apiBase}/prep-call`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        deal_id: dealId,
        goal: "Prep me for tomorrow's call",
      }),
    });
    const data = await res.json();
    setPrepDoc(data.prep_doc || JSON.stringify(data));
    setLoading(false);
    setActiveAction("");
    loadCost();
  }

  async function loadCost() {
    const res = await fetch(`${apiBase}/cost/${dealId}`);
    const data = await res.json();
    setCostData(data);
  }

  return (
    <main className="min-h-screen p-6 bg-slate-50">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-1">DealMind</h1>
        <p className="text-slate-500 mb-6">
          The sales deal intelligence agent that never forgets an objection.
        </p>

        <Recorder
          onTranscript={(text) => {
            setTranscript(text);
            setToast("Transcription complete");
            setTimeout(() => setToast(""), 3000);
          }}
          onStatus={(status) => setActiveAction(status)}
        />

        {activeAction && (
          <div className="bg-blue-100 text-blue-800 p-2 rounded mb-4 text-sm">
            {activeAction}
          </div>
        )}

        {toast && (
          <div className="bg-emerald-100 text-emerald-900 p-2 rounded mb-4 text-sm">
            {toast}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* LEFT: Transcript input */}
          <div className="bg-white rounded-2xl p-4 shadow">
            <h2 className="font-semibold text-lg mb-3">📞 Transcript Input</h2>

            <label className="block text-sm mb-1">Deal ID</label>
            <input
              className="w-full border rounded p-2 mb-3"
              value={dealId}
              onChange={(e) => setDealId(e.target.value)}
            />

            <label className="block text-sm mb-1">Call ID</label>
            <input
              className="w-full border rounded p-2 mb-3"
              value={callId}
              onChange={(e) => setCallId(e.target.value)}
            />

            <label className="block text-sm mb-1">Transcript</label>
            <textarea
              className="w-full border rounded p-2 h-72 mb-3 font-mono text-xs"
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Paste call transcript here..."
            />

            <div className="flex gap-2 flex-wrap">
              <button
                onClick={ingestTranscript}
                disabled={loading}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded disabled:opacity-50"
              >
                Ingest
              </button>
              <button
                onClick={refreshDeal}
                disabled={loading}
                className="bg-slate-700 hover:bg-slate-800 text-white px-4 py-2 rounded disabled:opacity-50"
              >
                Refresh Memory
              </button>
            </div>
          </div>

          {/* MIDDLE: Memory display */}
          <div className="bg-white rounded-2xl p-4 shadow">
            <h2 className="font-semibold text-lg mb-3">🧠 Deal Memory</h2>

            {memory?.reflection && (
              <div className="mb-4 space-y-2 text-sm">
                <div className="bg-slate-100 p-2 rounded">
                  <strong>Calls remembered:</strong>{" "}
                  {memory.reflection.num_calls}
                </div>

                <div>
                  <strong className="text-red-700">Active objections:</strong>
                  <ul className="list-disc list-inside text-xs">
                    {memory.reflection.active_objections?.map(
                      (o: string, i: number) => (
                        <li key={i}>{o}</li>
                      )
                    )}
                  </ul>
                </div>

                <div>
                  <strong className="text-blue-700">Stakeholders:</strong>
                  <ul className="list-disc list-inside text-xs">
                    {memory.reflection.stakeholders?.map(
                      (s: any, i: number) => (
                        <li key={i}>
                          {s.name} — {s.role} ({s.sentiment})
                        </li>
                      )
                    )}
                  </ul>
                </div>

                <div>
                  <strong className="text-purple-700">Competitors:</strong>{" "}
                  <span className="text-xs">
                    {memory.reflection.competitors?.join(", ") || "none"}
                  </span>
                </div>

                <div>
                  <strong className="text-green-700">Personal details:</strong>
                  <ul className="list-disc list-inside text-xs">
                    {memory.reflection.personal_details?.map(
                      (p: string, i: number) => (
                        <li key={i}>{p}</li>
                      )
                    )}
                  </ul>
                </div>

                <div>
                  <strong className="text-amber-700">Commitments:</strong>
                  <ul className="list-disc list-inside text-xs">
                    {memory.reflection.commitments?.map((c: any, i: number) => (
                      <li key={i}>
                        {c.owner}: {c.action}{" "}
                        {c.due_date && `(${c.due_date})`}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            <details className="text-xs">
              <summary className="cursor-pointer text-slate-500">
                Raw JSON
              </summary>
              <pre className="whitespace-pre-wrap overflow-auto max-h-80 mt-2 bg-slate-100 p-2 rounded">
                {memory ? JSON.stringify(memory, null, 2) : "No memory yet"}
              </pre>
            </details>
          </div>

          {/* RIGHT: Outputs */}
          <div className="bg-white rounded-2xl p-4 shadow">
            <h2 className="font-semibold text-lg mb-3">✉️ Outputs</h2>

            <div className="flex gap-2 mb-4 flex-wrap">
              <button
                onClick={draftFollowup}
                disabled={loading}
                className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded disabled:opacity-50"
              >
                Draft Follow-up
              </button>
              <button
                onClick={buildPrep}
                disabled={loading}
                className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded disabled:opacity-50"
              >
                Prep Call
              </button>
              <button
                onClick={loadCost}
                className="bg-amber-600 hover:bg-amber-700 text-white px-4 py-2 rounded"
              >
                Cost
              </button>
            </div>

            <h3 className="font-medium mt-2 mb-1 text-sm">Follow-up Email</h3>
            <pre className="text-xs whitespace-pre-wrap border rounded p-3 bg-slate-50 min-h-[140px]">
              {followup || "No follow-up generated yet"}
            </pre>

            <h3 className="font-medium mt-4 mb-1 text-sm">Prep Doc</h3>
            <pre className="text-xs whitespace-pre-wrap border rounded p-3 bg-slate-50 min-h-[140px]">
              {prepDoc || "No prep doc generated yet"}
            </pre>

            {costData && (
              <>
                <h3 className="font-medium mt-4 mb-1 text-sm">
                  💰 Cascadeflow Cost Log
                </h3>
                <div className="text-xs border rounded p-3 bg-slate-50">
                  <div className="font-bold mb-2">
                    Total: ${costData.total_cost_usd}
                  </div>
                  {costData.events?.map((e: any, i: number) => (
                    <div key={i} className="border-b py-1">
                      <div>
                        <strong>{e.task_type}</strong> → {e.model}
                      </div>
                      <div className="text-slate-500">
                        ${e.estimated_cost_usd} — {e.reason}
                      </div>
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
