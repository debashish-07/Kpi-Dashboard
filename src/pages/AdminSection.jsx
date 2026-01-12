import React, { useState } from 'react';
import { useData } from '../context/DataContext';
import { PlusCircle, MoreVertical } from 'lucide-react';

export default function AdminSection() {
    const { tasks, assignTask, completeTask } = useData();
    const [newTask, setNewTask] = useState({ title: '', assignedTo: '', deadline: '' });

    const handleAddTask = (e) => {
        e.preventDefault();
        if (!newTask.title || !newTask.assignedTo) return;
        assignTask(newTask);
        setNewTask({ title: '', assignedTo: '', deadline: '' });
    };

    return (
        <div className="animate-fade-in space-y-6">
            <header>
                <h1 className="text-2xl font-bold text-slate-900">Admin Dashboard</h1>
                <p className="text-slate-500">Manage tasks and deadlines.</p>
            </header>

            {/* Upcoming Deadlines Table */}
            <div className="card p-6">
                <div className="flex justify-between items-center mb-6">
                    <h2 className="text-lg font-bold text-slate-800">Upcoming Deadlines</h2>
                </div>

                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead>
                            <tr className="text-left text-xs font-bold text-slate-400 uppercase tracking-wider">
                                <th className="pb-3">Assigned To</th>
                                <th className="pb-3">Task</th>
                                <th className="pb-3">Deadline</th>
                                <th className="pb-3">Status</th>
                                <th className="pb-3 text-right">Update</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 text-sm">
                            {tasks.map(task => (
                                <tr key={task.id} className="hover:bg-slate-50">
                                    <td className="py-4">
                                        <div className="flex items-center gap-3">
                                            <div className="w-8 h-8 rounded-full border-2 border-slate-100 p-0.5">
                                                <img
                                                    src={`https://ui-avatars.com/api/?name=${task.assignedTo}&background=random`}
                                                    alt="avatar"
                                                    className="w-full h-full rounded-full"
                                                />
                                            </div>
                                            <span className="font-semibold text-slate-700">{task.assignedTo}</span>
                                        </div>
                                    </td>
                                    <td className="py-4 text-slate-600">{task.title}</td>
                                    <td className="py-4 text-slate-500">{task.deadline}</td>
                                    <td className="py-4">
                                        <span className="text-amber-500 font-medium">{task.status}</span>
                                    </td>
                                    <td className="py-4 text-right">
                                        <button
                                            onClick={() => completeTask(task.id)}
                                            className="bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-bold px-4 py-1.5 rounded shadow-sm transition-colors"
                                        >
                                            Complete
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Quick Assign Form */}
            <div className="card p-6">
                <h3 className="font-bold text-slate-800 mb-4 flex items-center gap-2">
                    <PlusCircle className="text-primary-600" />
                    Assign New Task
                </h3>
                <form onSubmit={handleAddTask} className="grid grid-cols-1 md:grid-cols-4 gap-4 items-end">
                    <div className="md:col-span-1">
                        <label className="text-xs font-bold text-slate-500 uppercase">Employee</label>
                        <input className="input mt-1" placeholder="Name" value={newTask.assignedTo} onChange={e => setNewTask({ ...newTask, assignedTo: e.target.value })} />
                    </div>
                    <div className="md:col-span-1">
                        <label className="text-xs font-bold text-slate-500 uppercase">Task</label>
                        <input className="input mt-1" placeholder="Task description" value={newTask.title} onChange={e => setNewTask({ ...newTask, title: e.target.value })} />
                    </div>
                    <div className="md:col-span-1">
                        <label className="text-xs font-bold text-slate-500 uppercase">Deadline</label>
                        <input type="date" className="input mt-1" value={newTask.deadline} onChange={e => setNewTask({ ...newTask, deadline: e.target.value })} />
                    </div>
                    <div>
                        <button type="submit" className="btn btn-primary w-full">Assign</button>
                    </div>
                </form>
            </div>
        </div>
    );
}
