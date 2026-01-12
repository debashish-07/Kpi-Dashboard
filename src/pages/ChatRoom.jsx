import React, { useState, useEffect, useRef } from 'react';
import { Send, Bot, User } from 'lucide-react';
import { useData } from '../context/DataContext';
import { useNavigate } from 'react-router-dom';
import { getAssistantResponse } from '../services/assistantService';

const ChatRoom = () => {
    const { userRole } = useData();
    const navigate = useNavigate();
    const [input, setInput] = useState('');
    const [mode, setMode] = useState('ai'); // 'ai' | 'team'
    const [sessionContext] = useState({
        quarter: 'Q1 2026',
        year: '2026',
        alerts: 1,
        lastSync: '2 mins ago'
    });
    const [messages, setMessages] = useState([
        { id: 1, text: "Operational Assistant ready. I have context for Q1 2026.", sender: "AI Assistant", time: "10:00 AM", isBot: true },
    ]);

    // Suggestion pills for guided interaction
    const suggestions = [
        "Why is OTD below target?",
        "Show Q1 KPI summary",
        "Any alerts today?",
        "Generate monthly report"
    ];
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSuggestionClick = (text) => {
        setInput(text);
    };

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userName = userRole === 'admin' ? 'Admin' : 'Debashish Rout';
        const newMsg = {
            id: messages.length + 1,
            text: input,
            sender: userName,
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            isBot: false
        };

        setMessages(prev => [...prev, newMsg]);
        const userQuery = input;
        setInput('');

        // Rule-first + AI fallback via service layer
        try {
            const response = await getAssistantResponse(userQuery, sessionContext);
            
            setMessages(prev => [...prev, {
                id: prev.length + 1,
                text: response.text,
                sender: "AI Assistant",
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                isBot: true,
                actions: response.actions,
                source: response.source // 'rule' | 'ai' | 'fallback'
            }]);
        } catch (error) {
            setMessages(prev => [...prev, {
                id: prev.length + 1,
                text: "I encountered an error. Try the suggestion pills or rephrase your question.",
                sender: "AI Assistant",
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                isBot: true,
                actions: []
            }]);
        }
    };

    return (
        <div className="flex flex-col h-[calc(100vh-100px)] bg-white rounded-lg shadow-sm border border-slate-200 overflow-hidden">
            {/* Header */}
            <div className="p-4 border-b border-slate-100 flex justify-between items-center bg-slate-50">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600">
                        {mode === 'ai' ? <Bot size={24} /> : <User size={24} />}
                    </div>
                    <div>
                        <h2 className="font-bold text-slate-800">Operational Assistant</h2>
                        <div className="flex items-center gap-1.5">
                            <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                            <span className="text-xs text-slate-500">Context-aware ERP support</span>
                        </div>
                    </div>
                </div>
                <div className="flex items-center gap-2">
                    <button
                        onClick={() => setMode('ai')}
                        className={`px-3 py-1 text-xs font-semibold rounded ${mode === 'ai' ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600'}`}
                    >
                        AI
                    </button>
                    <button
                        onClick={() => setMode('team')}
                        className={`px-3 py-1 text-xs font-semibold rounded ${mode === 'team' ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600'}`}
                    >
                        Team
                    </button>
                </div>
            </div>

            {/* Context Summary - Instant Value */}
            {mode === 'ai' && (
                <div className="p-3 bg-blue-50 border-b border-blue-100">
                    <div className="text-xs font-semibold text-blue-900 mb-1">System Summary</div>
                    <div className="flex gap-4 text-xs text-blue-700">
                        <span>• Current period: {sessionContext.quarter} {sessionContext.year}</span>
                        <span>• Active alerts: {sessionContext.alerts}</span>
                        <span>• Data synced: {sessionContext.lastSync}</span>
                    </div>
                </div>
            )}

            {/* Suggestion Pills */}
            {mode === 'ai' && messages.length <= 3 && (
                <div className="p-3 bg-slate-50 border-b border-slate-100">
                    <div className="text-xs font-semibold text-slate-600 mb-2">Quick questions:</div>
                    <div className="flex flex-wrap gap-2">
                        {suggestions.map((suggestion, idx) => (
                            <button
                                key={idx}
                                onClick={() => handleSuggestionClick(suggestion)}
                                className="px-3 py-1 text-xs bg-white border border-slate-200 rounded-full hover:border-indigo-300 hover:bg-indigo-50 transition-colors"
                            >
                                {suggestion}
                            </button>
                        ))}
                    </div>
                </div>
            )}

            {/* Messages Area */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/50">
                {messages.map((msg, index) => {
                    const isOwn = !msg.isBot && (msg.sender === 'Debashish Rout' || msg.sender === 'Admin');

                    return (
                        <div key={msg.id} className={`flex gap-3 flex-col ${isOwn ? 'items-end' : 'items-start'}`}>
                            <div className={`flex gap-3 ${isOwn ? 'flex-row-reverse' : ''}`}>
                                <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${msg.isBot ? 'bg-indigo-600 text-white' : 'bg-slate-200 text-slate-600'}`}>
                                    {msg.isBot ? <Bot size={16} /> : <User size={16} />}
                                </div>

                                <div className={`max-w-[70%] group`}>
                                    <div className="flex items-baseline gap-2 mb-1">
                                        <span className={`text-xs font-bold ${isOwn ? 'text-right w-full' : ''} text-slate-700`}>{msg.sender}</span>
                                        <span className="text-[10px] text-slate-400">{msg.time}</span>
                                    </div>
                                    <div className={`p-3 rounded-2xl text-sm shadow-sm ${isOwn
                                            ? 'bg-blue-600 text-white rounded-tr-none'
                                            : 'bg-white text-slate-700 border border-slate-100 rounded-tl-none'
                                        }`}>
                                        {msg.text}
                                    </div>
                                </div>
                            </div>
                            
                            {/* Action Buttons */}
                            {msg.actions && msg.actions.length > 0 && (
                                <div className="flex gap-2 ml-11">
                                    {msg.actions.map((action, idx) => (
                                        <button
                                            key={idx}
                                            onClick={() => navigate(action.path)}
                                            className="px-3 py-1 text-xs font-semibold bg-indigo-600 text-white rounded hover:bg-indigo-700 transition-colors"
                                        >
                                            {action.label}
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>
                    );
                })}
                <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <form onSubmit={handleSend} className="p-4 bg-white border-t border-slate-100">
                <div className="flex gap-2 relative">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder={mode === 'ai' ? "Ask about KPIs, alerts, or reports…" : "Message your team…"}
                        className="flex-1 input pr-12 py-3 bg-slate-50 focus:bg-white"
                    />
                    <button
                        type="submit"
                        className={`absolute right-2 top-2 p-2 rounded-lg transition-colors ${input.trim() ? 'bg-blue-600 text-white' : 'bg-slate-200 text-slate-400'}`}
                        disabled={!input.trim()}
                    >
                        <Send size={18} />
                    </button>
                </div>
            </form>
        </div>
    );
};

export default ChatRoom;
