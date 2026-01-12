import React from 'react';
import { useNavigate } from 'react-router-dom';
import { User, Mail, Lock } from 'lucide-react';

export default function SignUp() {
    const navigate = useNavigate();

    return (
        <div className="card w-full max-w-md p-8 animate-fade-in shadow-xl border-0 bg-white">
            <div className="text-center mb-8">
                <h1 className="text-2xl font-bold text-slate-800">Create Account</h1>
                <p className="text-slate-500 mt-1">Join the dashboard for free</p>
            </div>

            <form onSubmit={(e) => { e.preventDefault(); navigate('/'); }} className="flex flex-col gap-5">
                <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1.5">Full Name</label>
                    <div className="relative">
                        <User size={18} className="absolute left-3 top-3.5 text-slate-400" />
                        <input type="text" className="input pl-10 py-3 bg-slate-50 focus:bg-white transition-colors" placeholder="John Doe" />
                    </div>
                </div>

                <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1.5">Email Address</label>
                    <div className="relative">
                        <Mail size={18} className="absolute left-3 top-3.5 text-slate-400" />
                        <input type="email" className="input pl-10 py-3 bg-slate-50 focus:bg-white transition-colors" placeholder="john@example.com" />
                    </div>
                </div>

                <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1.5">Password</label>
                    <div className="relative">
                        <Lock size={18} className="absolute left-3 top-3.5 text-slate-400" />
                        <input type="password" className="input pl-10 py-3 bg-slate-50 focus:bg-white transition-colors" placeholder="Create a password" />
                    </div>
                </div>

                <button type="submit" className="btn btn-primary w-full py-3 mt-4 shadow-lg shadow-blue-200 hover:shadow-blue-300 transition-all">
                    Sign Up
                </button>
            </form>

            <div className="mt-8 text-center text-sm text-slate-500">
                Already have an account? <span className="text-primary-600 font-bold cursor-pointer hover:underline" onClick={() => navigate('/login')}>Login</span>
            </div>
        </div>
    );
}
