'use client';

import React, { useState } from 'react';
import { Bot, Send, Sparkles, Volume2, Dumbbell, User } from 'lucide-react';
import { videoApi } from '@/lib/api';

interface Message {
  id: string;
  sender: 'user' | 'ai';
  text: string;
  drills?: string[];
}

interface AiCoachChatProps {
  videoId: string;
  movementProfile?: string;
}

const QUICK_PROMPTS = [
  'How do I fix my front knee collapse?',
  'Which drills will improve my stability score?',
  'How can I improve my high front elbow?',
  'What is causing my limb asymmetry?',
];

export default function AiCoachChat({ videoId, movementProfile = 'GENERAL' }: AiCoachChatProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      sender: 'ai',
      text: `Hello! I am your AI Movement Coach. Ask me any biomechanical questions about your [${movementProfile}] recording!`,
    },
  ]);
  const [inputMsg, setInputMsg] = useState('');
  const [loading, setLoading] = useState(false);

  const speakText = (text: string) => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.0;
      window.speechSynthesis.speak(utterance);
    }
  };

  const handleSend = async (queryText?: string) => {
    const textToSend = queryText || inputMsg;
    if (!textToSend.trim() || loading) return;

    const userMsgId = Date.now().toString();
    const newMessages: Message[] = [
      ...messages,
      { id: userMsgId, sender: 'user', text: textToSend },
    ];
    setMessages(newMessages);
    if (!queryText) setInputMsg('');
    setLoading(true);

    try {
      const res = await videoApi.askAiCoach(videoId, textToSend);
      const aiMsgId = (Date.now() + 1).toString();
      setMessages([
        ...newMessages,
        {
          id: aiMsgId,
          sender: 'ai',
          text: res.reply,
          drills: res.suggested_drills,
        },
      ]);
    } catch (err) {
      console.error('AI Coach Chat Error:', err);
      setMessages([
        ...newMessages,
        {
          id: Date.now().toString(),
          sender: 'ai',
          text: 'Sorry, I am having trouble connecting to the AI Coach engine right now. Please try again.',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-card rounded-3xl border border-slate-800 p-6 flex flex-col space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800 pb-4">
        <div className="flex items-center space-x-2.5">
          <div className="p-2.5 rounded-2xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-white text-base">Ask AI Movement Coach</h3>
            <p className="text-xs text-slate-400">
              Instant biomechanical guidance & tailored corrective training drills
            </p>
          </div>
        </div>

        <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-cyan-500/10 text-cyan-300 border border-cyan-500/30">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Active [{movementProfile}] AI</span>
        </span>
      </div>

      {/* Messages List */}
      <div className="space-y-3 max-h-80 overflow-y-auto pr-2">
        {messages.map((m) => (
          <div
            key={m.id}
            className={`flex items-start space-x-3 ${
              m.sender === 'user' ? 'flex-row-reverse space-x-reverse' : ''
            }`}
          >
            <div
              className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 text-xs font-bold ${
                m.sender === 'user'
                  ? 'bg-emerald-500/20 border border-emerald-500/40 text-emerald-300'
                  : 'bg-cyan-500/20 border border-cyan-500/40 text-cyan-300'
              }`}
            >
              {m.sender === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
            </div>

            <div
              className={`p-4 rounded-2xl text-xs leading-relaxed max-w-lg space-y-2.5 ${
                m.sender === 'user'
                  ? 'bg-emerald-500/10 border border-emerald-500/30 text-slate-200'
                  : 'bg-slate-900/90 border border-slate-800 text-slate-300'
              }`}
            >
              <p>{m.text}</p>

              {/* Actionable Drills Badges */}
              {m.drills && m.drills.length > 0 && (
                <div className="pt-2 border-t border-slate-800 space-y-1.5">
                  <span className="text-[11px] font-bold text-cyan-400 uppercase tracking-wider flex items-center space-x-1">
                    <Dumbbell className="w-3.5 h-3.5" />
                    <span>Recommended Training Drills:</span>
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {m.drills.map((drill, idx) => (
                      <span
                        key={idx}
                        className="bg-slate-950 border border-cyan-500/30 text-cyan-300 text-[10px] font-semibold px-2.5 py-1 rounded-lg"
                      >
                        ✓ {drill}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Voice Listen Button */}
              {m.sender === 'ai' && (
                <button
                  onClick={() => speakText(m.text)}
                  className="text-[10px] font-bold text-slate-400 hover:text-cyan-300 transition-colors flex items-center space-x-1 pt-1"
                >
                  <Volume2 className="w-3 h-3" />
                  <span>Listen to Coach</span>
                </button>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex items-center space-x-2 text-xs text-slate-400 italic pl-11">
            <Sparkles className="w-4 h-4 text-cyan-400 animate-spin" />
            <span>AI Coach is analyzing your kinematics...</span>
          </div>
        )}
      </div>

      {/* Quick Suggestion Chips */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {QUICK_PROMPTS.map((prompt, idx) => (
          <button
            key={idx}
            onClick={() => handleSend(prompt)}
            disabled={loading}
            className="px-3 py-1.5 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-800 text-[11px] font-semibold text-slate-300 shrink-0 transition-all hover:border-cyan-500/40"
          >
            💬 {prompt}
          </button>
        ))}
      </div>

      {/* Input Box */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="flex items-center space-x-2 pt-2 border-t border-slate-800"
      >
        <input
          type="text"
          value={inputMsg}
          onChange={(e) => setInputMsg(e.target.value)}
          placeholder="Ask AI Coach a question about your form or drills..."
          className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={!inputMsg.trim() || loading}
          className="bg-gradient-to-r from-cyan-500 to-teal-600 hover:from-cyan-600 hover:to-teal-700 text-white px-4 py-2.5 rounded-xl text-xs font-bold transition-all shadow-md shadow-cyan-500/20 disabled:opacity-50 flex items-center space-x-1"
        >
          <Send className="w-3.5 h-3.5" />
          <span>Ask</span>
        </button>
      </form>
    </div>
  );
}
