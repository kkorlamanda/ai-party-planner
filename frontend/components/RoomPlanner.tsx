"use client";

import React, { useState, useEffect } from "react";
import { Plus, Trash2, Home } from "lucide-react";

interface Room {
    id: number;
    name: string;
    description?: string;
    theme?: string;
}

interface RoomPlannerProps {
    planId: number;
}

export default function RoomPlanner({ planId }: RoomPlannerProps) {
    const [rooms, setRooms] = useState<Room[]>([]);
    const [newRoom, setNewRoom] = useState({ name: "", description: "", theme: "" });
    const [isAdding, setIsAdding] = useState(false);

    const loadRooms = async () => {
        try {
            const response = await fetch(`http://localhost:8000/api/planning/${planId}/rooms`);
            const data = await response.json();
            setRooms(data);
        } catch (error) {
            console.error("Error loading rooms:", error);
        }
    };

    useEffect(() => {
        loadRooms();
    }, [planId]);

    const handleAddRoom = async () => {
        if (!newRoom.name.trim()) return;

        try {
            const response = await fetch(`http://localhost:8000/api/planning/${planId}/rooms`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(newRoom),
            });
            const data = await response.json();
            setRooms([...rooms, data]);
            setNewRoom({ name: "", description: "", theme: "" });
            setIsAdding(false);
        } catch (error) {
            console.error("Error adding room:", error);
        }
    };

    const handleDeleteRoom = async (roomId: number) => {
        try {
            await fetch(`http://localhost:8000/api/planning/${planId}/rooms/${roomId}`, {
                method: "DELETE",
            });
            setRooms(rooms.filter(r => r.id !== roomId));
        } catch (error) {
            console.error("Error deleting room:", error);
        }
    };

    return (
        <div className="bg-white dark:bg-zinc-900 rounded-xl shadow-lg p-6 border border-gray-200 dark:border-zinc-800">
            <div className="flex justify-between items-center mb-6">
                <h3 className="text-xl font-bold text-gray-900 dark:text-white">Room Planning</h3>
                <button
                    onClick={() => setIsAdding(!isAdding)}
                    className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                    <Plus size={20} />
                    Add Room
                </button>
            </div>

            {/* Add Room Form */}
            {isAdding && (
                <div className="mb-6 p-4 bg-gray-50 dark:bg-zinc-800 rounded-lg">
                    <input
                        type="text"
                        placeholder="Room name (e.g., Main Hall, Garden)"
                        value={newRoom.name}
                        onChange={(e) => setNewRoom({ ...newRoom, name: e.target.value })}
                        className="w-full mb-3 p-3 rounded-lg border border-gray-300 dark:border-zinc-700 bg-white dark:bg-zinc-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <input
                        type="text"
                        placeholder="Theme (optional)"
                        value={newRoom.theme}
                        onChange={(e) => setNewRoom({ ...newRoom, theme: e.target.value })}
                        className="w-full mb-3 p-3 rounded-lg border border-gray-300 dark:border-zinc-700 bg-white dark:bg-zinc-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <textarea
                        placeholder="Description (optional)"
                        value={newRoom.description}
                        onChange={(e) => setNewRoom({ ...newRoom, description: e.target.value })}
                        className="w-full mb-3 p-3 rounded-lg border border-gray-300 dark:border-zinc-700 bg-white dark:bg-zinc-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                        rows={2}
                    />
                    <div className="flex gap-2">
                        <button
                            onClick={handleAddRoom}
                            className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                        >
                            Save Room
                        </button>
                        <button
                            onClick={() => setIsAdding(false)}
                            className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
                        >
                            Cancel
                        </button>
                    </div>
                </div>
            )}

            {/* Rooms Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {rooms.map((room) => (
                    <div
                        key={room.id}
                        className="p-4 border-2 border-gray-200 dark:border-zinc-700 rounded-lg hover:border-blue-500 transition-colors"
                    >
                        <div className="flex justify-between items-start mb-2">
                            <div className="flex items-center gap-2">
                                <Home className="text-blue-600" size={20} />
                                <h4 className="font-semibold text-gray-900 dark:text-white">{room.name}</h4>
                            </div>
                            <button
                                onClick={() => handleDeleteRoom(room.id)}
                                className="text-red-600 hover:text-red-700"
                            >
                                <Trash2 size={18} />
                            </button>
                        </div>
                        {room.theme && (
                            <p className="text-sm text-purple-600 dark:text-purple-400 mb-1">
                                Theme: {room.theme}
                            </p>
                        )}
                        {room.description && (
                            <p className="text-sm text-gray-600 dark:text-gray-400">{room.description}</p>
                        )}
                    </div>
                ))}
            </div>

            {rooms.length === 0 && !isAdding && (
                <div className="text-center py-12 text-gray-500 dark:text-gray-400">
                    <Home size={48} className="mx-auto mb-4 opacity-50" />
                    <p>No rooms added yet. Click "Add Room" to start planning!</p>
                </div>
            )}
        </div>
    );
}
