import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Lock, User } from 'lucide-react';
import { useData } from '../context/DataContext';

export default function Login() {
    const navigate = useNavigate();
    const { toggleRole } = useData();
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');

    const handleLogin = (e) => {
        e.preventDefault();
        // Simulate login
        navigate('/');
    };

    return (
        <div className="card w-full max-w-md p-8 animate-fade-in shadow-xl border-0 bg-white">
            <div className="text-center mb-8">
                <div className="w-12 h-12 bg-primary-600 rounded-full flex items-center justify-center mx-auto mb-4 shadow-lg shadow-blue-200">
                    <Lock className="text-white" size={24} />
                </div>
                <h1 className="text-2xl font-bold text-slate-800">Welcome Back</h1>
                <p className="text-slate-500 mt-1">Sign in to your account</p>
            </div>

            <form onSubmit={handleLogin} className="flex flex-col gap-5">
                <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1.5">Email Address</label>
                    <div className="relative">
                        <User size={18} className="absolute left-3 top-3.5 text-slate-400" />
                        <input
                            type="email"
                            className="input pl-10 py-3 bg-slate-50 focus:bg-white transition-colors"
                            placeholder="admin@example.com"
                            value={email}
                            onChange={e => setEmail(e.target.value)}
                        />
                    </div>
                </div>

                <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1.5">Password</label>
                    <div className="relative">
                        <Lock size={18} className="absolute left-3 top-3.5 text-slate-400" />
                        <input
                            type="password"
                            className="input pl-10 py-3 bg-slate-50 focus:bg-white transition-colors"
                            placeholder="••••••••"
                            value={password}
                            onChange={e => setPassword(e.target.value)}
                        />
                    </div>
                </div>

                <div className="flex items-center justify-between text-sm mt-1">
                    <label className="flex items-center gap-2 cursor-pointer select-none">
                        <input type="checkbox" className="rounded border-slate-300 text-primary-600 focus:ring-primary-500" />
                        <span className="text-slate-600">Remember me</span>
                    </label>
                    <a href="#" className="text-primary-600 hover:text-primary-700 font-medium hover:underline">Forgot password?</a>
                </div>

                <button type="submit" className="btn btn-primary w-full py-3 mt-2 shadow-lg shadow-blue-200 hover:shadow-blue-300 transition-all">
                    Sign In
                </button>
            </form>

            <div className="mt-8 text-center text-sm text-slate-500">
                Don't have an account? <span className="text-primary-600 font-bold cursor-pointer hover:underline" onClick={() => navigate('/signup')}>Sign Up</span>
            </div>
        </div>
    );
}
