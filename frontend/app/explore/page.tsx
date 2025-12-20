"use client";

import { useState, useEffect } from "react";
import Sidebar from "@/components/Sidebar";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Heart, MessageCircle, Users, DollarSign } from "lucide-react";

interface ExplorePlan {
    id: number;
    title: string;
    description?: string;
    theme?: string;
    num_guests?: number;
    budget: number;
    currency: string;
    image_urls: string[];
    real_party_photos: string[];
    likes: number;
    status: string;
    owner_username: string;
}

export default function ExplorePage() {
    const [plans, setPlans] = useState<ExplorePlan[]>([]);
    const [loading, setLoading] = useState(true);
    const [sortBy, setSortBy] = useState("popular");

    useEffect(() => {
        loadExplorePlans();
    }, [sortBy]);

    const loadExplorePlans = async () => {
        try {
            const response = await fetch(`http://localhost:8000/api/explore?sort_by=${sortBy}`);
            const data = await response.json();
            setPlans(data);
        } catch (error) {
            console.error("Error loading explore catalog:", error);
        } finally {
            setLoading(false);
        }
    };

    const toggleLike = async (planId: number) => {
        try {
            await fetch(`http://localhost:8000/api/explore/${planId}/like`, {
                method: "POST",
            });
            loadExplorePlans();
        } catch (error) {
            console.error("Error toggling like:", error);
        }
    };

    return (
        <Sidebar>
            <div className="p-8">
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">Explore Party Plans</h1>
                    <p className="text-gray-600 dark:text-gray-400">Discover amazing party ideas from our community</p>
                </div>

                {/* Sort Options */}
                <div className="flex gap-2 mb-6">
                    <Button
                        variant={sortBy === "popular" ? "default" : "outline"}
                        onClick={() => setSortBy("popular")}
                    >
                        Most Popular
                    </Button>
                    <Button
                        variant={sortBy === "recent" ? "default" : "outline"}
                        onClick={() => setSortBy("recent")}
                    >
                        Most Recent
                    </Button>
                </div>

                {/* Explore Grid */}
                {loading ? (
                    <div className="text-center py-12">
                        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
                    </div>
                ) : plans.length === 0 ? (
                    <Card>
                        <CardContent className="text-center py-12">
                            <p className="text-gray-500 dark:text-gray-400">No public party plans yet. Be the first to share yours!</p>
                        </CardContent>
                    </Card>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {plans.map((plan) => (
                            <Card key={plan.id} className="hover:shadow-xl transition-all cursor-pointer">
                                {/* Image */}
                                <div className="aspect-video bg-gradient-to-br from-purple-400 to-pink-400 rounded-t-xl overflow-hidden">
                                    {plan.image_urls && plan.image_urls.length > 0 ? (
                                        <img
                                            src={plan.image_urls[0]}
                                            alt={plan.title}
                                            className="w-full h-full object-cover hover:scale-105 transition-transform"
                                        />
                                    ) : (
                                        <div className="w-full h-full flex items-center justify-center text-white text-6xl">
                                            🎉
                                        </div>
                                    )}
                                </div>

                                <CardHeader>
                                    <div className="flex items-start justify-between">
                                        <div className="flex-1">
                                            <CardTitle className="text-lg">{plan.title}</CardTitle>
                                            {plan.theme && (
                                                <CardDescription>{plan.theme} Theme</CardDescription>
                                            )}
                                            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                                by {plan.owner_username}
                                            </p>
                                        </div>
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
                                    </div>

                                    {/* Real Party Photos Badge */}
                                    {plan.real_party_photos && plan.real_party_photos.length > 0 && (
                                        <div className="mb-4">
                                            <span className="px-2 py-1 bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200 rounded-full text-xs">
                                                ✨ {plan.real_party_photos.length} Real Party Photos
                                            </span>
                                        </div>
                                    )}

                                    <div className="flex items-center justify-between">
                                        <Button
                                            variant="ghost"
                                            size="sm"
                                            onClick={() => toggleLike(plan.id)}
                                            className="flex items-center gap-2"
                                        >
                                            <Heart size={18} className="text-red-500" />
                                            <span>{plan.likes}</span>
                                        </Button>

                                        <Button variant="ghost" size="sm" className="flex items-center gap-2">
                                            <MessageCircle size={18} />
                                            <span>Comments</span>
                                        </Button>
                                    </div>
                                </CardContent>
                            </Card>
                        ))}
                    </div>
                )}
            </div>
        </Sidebar>
    );
}
