"use client";

import React, { useState } from "react";
import { Heart, Share2, MessageCircle, Star } from "lucide-react";

interface PartyPlan {
    id: number;
    title: string;
    description: string;
    budget: number;
    currency: string;
    event_date: string | null;
    location: string | null;
    likes?: number;
    shares?: number;
}

interface PlanViewerProps {
    plan: PartyPlan;
}

export default function PlanViewer({ plan }: PlanViewerProps) {
    const [likes, setLikes] = useState(plan.likes || 0);
    const [shares, setShares] = useState(plan.shares || 0);
    const [rating, setRating] = useState(0);
    const [comment, setComment] = useState("");
    const [comments, setComments] = useState<any[]>([]);

    const handleLike = async () => {
        try {
            const response = await fetch(`http://localhost:8000/api/planning/${plan.id}/like`, {
                method: "POST",
            });
            const data = await response.json();
            setLikes(data.likes);
        } catch (error) {
            console.error("Error liking plan:", error);
        }
    };

    const handleShare = async () => {
        try {
            const response = await fetch(`http://localhost:8000/api/planning/${plan.id}/share`, {
                method: "POST",
            });
            const data = await response.json();
            setShares(data.shares);
            navigator.clipboard.writeText(window.location.origin + data.share_url);
            alert("Share link copied to clipboard!");
        } catch (error) {
            console.error("Error sharing plan:", error);
        }
    };

    const handleRating = async (score: number) => {
        try {
            await fetch(`http://localhost:8000/api/planning/${plan.id}/ratings`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ score }),
            });
            setRating(score);
        } catch (error) {
            console.error("Error rating plan:", error);
        }
    };

    const handleComment = async () => {
        if (!comment.trim()) return;
        
        try {
            const response = await fetch(`http://localhost:8000/api/planning/${plan.id}/comments`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ content: comment }),
            });
            const data = await response.json();
            setComments([...comments, data]);
            setComment("");
        } catch (error) {
            console.error("Error adding comment:", error);
        }
    };

    return (
        <div className="bg-white dark:bg-zinc-900 rounded-xl shadow-lg p-6 border border-gray-200 dark:border-zinc-800">
            <h2 className="text-2xl font-bold mb-2 text-gray-900 dark:text-white">{plan.title}</h2>
            <p className="text-gray-600 dark:text-gray-400 mb-4">{plan.description}</p>
            
            <div className="grid grid-cols-2 gap-4 mb-6">
                <div>
                    <span className="text-sm text-gray-500 dark:text-gray-400">Budget:</span>
                    <p className="text-lg font-semibold text-gray-900 dark:text-white">
                        {plan.currency} {plan.budget.toLocaleString()}
                    </p>
                </div>
                <div>
                    <span className="text-sm text-gray-500 dark:text-gray-400">Location:</span>
                    <p className="text-lg font-semibold text-gray-900 dark:text-white">{plan.location || "TBD"}</p>
                </div>
            </div>

            <div className="flex gap-4 mb-6 pb-6 border-b border-gray-200 dark:border-zinc-800">
                <button
                    onClick={handleLike}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 hover:bg-red-100 dark:hover:bg-red-900/30 transition-colors"
                >
                    <Heart size={20} fill={likes > 0 ? "currentColor" : "none"} />
                    <span>{likes}</span>
                </button>
                <button
                    onClick={handleShare}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400 hover:bg-blue-100 dark:hover:bg-blue-900/30 transition-colors"
                >
                    <Share2 size={20} />
                    <span>{shares}</span>
                </button>
                <button className="flex items-center gap-2 px-4 py-2 rounded-lg bg-green-50 dark:bg-green-900/20 text-green-600 dark:text-green-400 hover:bg-green-100 dark:hover:bg-green-900/30 transition-colors">
                    <MessageCircle size={20} />
                    <span>{comments.length}</span>
                </button>
            </div>

            <div className="mb-6">
                <p className="text-sm text-gray-500 dark:text-gray-400 mb-2">Rate this plan:</p>
                <div className="flex gap-1">
                    {[1, 2, 3, 4, 5].map((star) => (
                        <button
                            key={star}
                            onClick={() => handleRating(star)}
                            className="text-yellow-400 hover:scale-110 transition-transform"
                        >
                            <Star size={24} fill={star <= rating ? "currentColor" : "none"} />
                        </button>
                    ))}
                </div>
            </div>

            <div>
                <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-white">Comments</h3>
                <div className="space-y-3 mb-4">
                    {comments.map((c, idx) => (
                        <div key={idx} className="bg-gray-50 dark:bg-zinc-800 p-3 rounded-lg">
                            <p className="text-gray-800 dark:text-gray-200">{c.content}</p>
                        </div>
                    ))}
                </div>
                <div className="flex gap-2">
                    <input
                        type="text"
                        value={comment}
                        onChange={(e) => setComment(e.target.value)}
                        onKeyPress={(e) => e.key === "Enter" && handleComment()}
                        placeholder="Add a comment..."
                        className="flex-1 p-3 rounded-lg border border-gray-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <button
                        onClick={handleComment}
                        className="px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                    >
                        Post
                    </button>
                </div>
            </div>
        </div>
    );
}
