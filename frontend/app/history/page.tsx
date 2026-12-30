"use client";

import { useState, useEffect } from "react";
import TopNavigation from "@/components/TopNavigation";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Calendar, Users, DollarSign, Eye, Edit, Trash2, Share2 } from "lucide-react";

interface PartyPlan {
    id: number;
    title: string;
    description?: string;
    theme?: string;
    num_guests?: number;
    budget: number;
    currency: string;
    status: string;
    created_at: string;
    image_urls: string[];
    is_public: boolean;
    likes: number;
}

export default function HistoryPage() {
    const [plans, setPlans] = useState<PartyPlan[]>([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState<string>("all");

    useEffect(() => {
        loadHistory();
    }, [filter]);

    const loadHistory = async () => {
        try {
            let url = "http://localhost:8000/api/party-plans/history";
            if (filter !== "all") {
                url += `?status=${filter}`;
            }

            const response = await fetch(url);
            const data = await response.json();
            setPlans(data);
        } catch (error) {
            console.error("Error loading history:", error);
        } finally {
            setLoading(false);
        }
    };

    const togglePublic = async (planId: number, currentStatus: boolean) => {
        try {
            await fetch(`http://localhost:8000/api/party-plans/${planId}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ is_public: !currentStatus }),
            });
            loadHistory();
        } catch (error) {
            console.error("Error updating plan:", error);
        }
    };

    const deletePlan = async (planId: number) => {
        if (!confirm("Are you sure you want to delete this plan?")) return;

        try {
            await fetch(`http://localhost:8000/api/party-plans/${planId}`, {
                method: "DELETE",
            });
            loadHistory();
        } catch (error) {
            console.error("Error deleting plan:", error);
        }
    };

    return (
        <TopNavigation>
            <div className="p-8">
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">My Party Plans</h1>
                    <p className="text-gray-600 dark:text-gray-400">View and manage all your saved party plans</p>
                </div>

                {/* Filters */}
                <div className="flex gap-2 mb-6">
                    <Button
                        variant={filter === "all" ? "default" : "outline"}
                        onClick={() => setFilter("all")}
                    >
                        All Plans
                    </Button>
                    <Button
                        variant={filter === "planning" ? "default" : "outline"}
                        onClick={() => setFilter("planning")}
                    >
                        Planning
                    </Button>
                    <Button
                        variant={filter === "completed" ? "default" : "outline"}
                        onClick={() => setFilter("completed")}
                    >
                        Completed
                    </Button>
                </div>

                {/* Plans Grid */}
                {loading ? (
                    <div className="text-center py-12">
                        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
                    </div>
                ) : plans.length === 0 ? (
                    <Card>
                        <CardContent className="text-center py-12">
                            <p className="text-gray-500 dark:text-gray-400">No party plans yet. Start planning your first party!</p>
                        </CardContent>
                    </Card>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {plans.map((plan) => (
                            <Card key={plan.id} className="hover:shadow-lg transition-shadow">
                                {plan.image_urls && plan.image_urls.length > 0 && (
                                    <div className="aspect-video bg-gradient-to-br from-purple-400 to-pink-400 rounded-t-xl overflow-hidden">
                                        <img
                                            src={plan.image_urls[0]}
                                            alt={plan.title}
                                            className="w-full h-full object-cover"
                                        />
                                    </div>
                                )}

                                <CardHeader>
                                    <div className="flex items-start justify-between">
                                        <div>
                                            <CardTitle className="text-lg">{plan.title}</CardTitle>
                                            {plan.theme && (
                                                <CardDescription>{plan.theme} Theme</CardDescription>
                                            )}
                                        </div>
                                        <span className={`px-2 py-1 rounded-full text-xs ${plan.status === "completed"
                                            ? "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200"
                                            : "bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200"
                                            }`}>
                                            {plan.status}
                                        </span>
                                    </div>
                                </CardHeader>

                                <CardContent>
                                    <div className="space-y-2 mb-4">
                                        {plan.num_guests && (
                                            <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
                                                <Users size={16} />
                                                <span>{plan.num_guests} guests</span>
                                            </div>
                                        )}
                                        <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
                                            <DollarSign size={16} />
                                            <span>{plan.currency} {plan.budget.toLocaleString()}</span>
                                        </div>
                                        <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
                                            <Calendar size={16} />
                                            <span>{new Date(plan.created_at).toLocaleDateString()}</span>
                                        </div>
                                    </div>

                                    <div className="flex gap-2">
                                        <Button variant="outline" size="sm" className="flex-1">
                                            <Eye size={16} />
                                            View
                                        </Button>
                                        <Button
                                            variant={plan.is_public ? "default" : "outline"}
                                            size="sm"
                                            onClick={() => togglePublic(plan.id, plan.is_public)}
                                        >
                                            <Share2 size={16} />
                                        </Button>
                                        <Button
                                            variant="outline"
                                            size="sm"
                                            onClick={() => deletePlan(plan.id)}
                                        >
                                            <Trash2 size={16} />
                                        </Button>
                                    </div>
                                </CardContent>
                            </Card>
                        ))}
                    </div>
                )}
            </div>
        </TopNavigation>
    );
}
