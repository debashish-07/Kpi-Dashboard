import React, { createContext, useContext, useState, useEffect } from 'react';

const DataContext = createContext();

export const useData = () => useContext(DataContext);

export const DataProvider = ({ children }) => {
    // === Core Data ===
    const [dashboardData, setDashboardData] = useState(null);
    const [workOrders, setWorkOrders] = useState([]);
    const [deliveries, setDeliveries] = useState([]); // Sales Orders
    const [loading, setLoading] = useState(false); // Changed to false - Dashboard has embedded data

    // === Features State (Mocking MongoDB features) ===
    const [userRole, setUserRole] = useState('user'); // 'user' | 'admin'
    const [users, setUsers] = useState([
        { id: 1, name: 'John Doe', role: 'admin', email: 'john@example.com' },
        { id: 2, name: 'Alice Smith', role: 'user', email: 'alice@example.com' },
        { id: 3, name: 'Bob Jones', role: 'user', email: 'bob@example.com' }
    ]);

    // Chat
    const [messages, setMessages] = useState([
        { id: 1, sender: 'System', text: 'Welcome to the Professional Chat Room.', time: new Date().toLocaleTimeString(), type: 'system' },
        { id: 2, sender: 'Alice Smith', text: 'Anyone checked the Q3 reports?', time: new Date().toLocaleTimeString(), type: 'user' }
    ]);

    // Tasks (Admin assigned)
    const [tasks, setTasks] = useState([
        { id: 101, title: 'Review Q1 Performance', assignedTo: 'Alice Smith', deadline: '2026-01-15', status: 'Pending' },
        { id: 102, title: 'Update Safety Protocols', assignedTo: 'Bob Jones', deadline: '2026-01-20', status: 'Pending' },
    ]);

    const API = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

    // === Actions ===

    // 1. Fetch Data
    const fetchData = async () => {
        try {
            const [dashRes, woRes, delRes] = await Promise.all([
                fetch(`${API}/dashboard/summary`),
                fetch(`${API}/data/work-orders`),
                fetch(`${API}/data/deliveries`)
            ]);

            const dashJson = dashRes.ok ? await dashRes.json() : {};
            const woJson = woRes.ok ? await woRes.json() : { data: [] };
            const delJson = delRes.ok ? await delRes.json() : { data: [] };

            setDashboardData(dashJson);
            setWorkOrders(woJson.data || []);
            setDeliveries(delJson.data || []);
        } catch (error) {
            console.error("Data Fetch Error:", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
        // Optional: Poll for updates every 30s
        const interval = setInterval(fetchData, 30000);
        return () => clearInterval(interval);
    }, []);

    // 2. Auth / Admin Actions
    const toggleRole = () => {
        setUserRole(prev => prev === 'admin' ? 'user' : 'admin');
    };

    const makeAdmin = (userId) => {
        setUsers(users.map(u => u.id === userId ? { ...u, role: 'admin' } : u));
    };

    const makeUser = (userId) => {
        setUsers(users.map(u => u.id === userId ? { ...u, role: 'user' } : u));
    };

    // 3. Task Actions
    const assignTask = (task) => {
        const newTask = { ...task, id: Math.floor(Math.random() * 10000), status: 'Pending' };
        setTasks([...tasks, newTask]);
    };

    const completeTask = (taskId) => {
        setTasks(tasks.filter(t => t.id !== taskId));
    };

    // 4. Chat Actions
    const sendMessage = (text, senderName) => {
        const newMsg = {
            id: Date.now(),
            sender: senderName,
            text,
            time: new Date().toLocaleTimeString(),
            type: 'user'
        };
        setMessages([...messages, newMsg]);
    };

    // 5. Data Entry (Persist to Backend for Automating Data)
    const addDataPoint = async (type, data) => {
        try {
            const endpoint = type === 'work_order' ? '/data/work-orders' : '/data/deliveries';
            // Optimistic update
            if (type === 'work_order') setWorkOrders([data, ...workOrders]);
            if (type === 'sales_order') setDeliveries([data, ...deliveries]);

            const res = await fetch(`${API}${endpoint}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            if (res.ok) {
                alert("Data successfully added to system database!");
                fetchData(); // Refresh to catch any computed fields
            } else {
                throw new Error("Failed to save data");
            }
        } catch (err) {
            console.error(err);
            alert("Error saving data to backend. (Check if backend is running)");
        }
    };

    return (
        <DataContext.Provider value={{
            // Data
            dashboardData,
            workOrders,
            salesOrders: deliveries, // Alias for deliveries
            loading,

            // Auth / Users
            userRole,
            users,
            toggleRole,
            makeAdmin,
            makeUser,

            // Features
            messages,
            sendMessage,
            tasks,
            assignTask,
            completeTask,
            addDataPoint
        }}>
            {children}
        </DataContext.Provider>
    );
};
