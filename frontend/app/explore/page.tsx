"use client";

import { useState, useEffect } from "react";
import TopNavigation from "@/components/TopNavigation";
import { Compass, Search, MapPin, Users, DollarSign, Heart, Share2, Filter, Star, MessageCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from "@/components/ui/card";
import Link from "next/link";

interface ExplorePlan {
    id: number;
    title: string;
    description: string;
    image: string;
    theme: string;
    budget: number;
    location: string;
    likes: number;
    author: string;
    rating: number;
}

export default function ExplorePage() {
    const [searchTerm, setSearchTerm] = useState("");
    const [selectedCategory, setSelectedCategory] = useState("All");

    const categories = ["All", "Birthdays", "Weddings", "Corporate", "Holidays", "Themed"];

    // Mock data for exploration
    const explorePlans: ExplorePlan[] = [
        {
            id: 1,
            title: "Neon Cyberpunk Rave",
            description: "A futuristic party with neon lights, techno music, and sci-fi decor.",
            image: "https://images.unsplash.com/photo-1545128485-c400e7702796?w=800&auto=format&fit=crop&q=60",
            theme: "Cyberpunk",
            budget: 5000,
            location: "Warehouse District",
            likes: 124,
            author: "Alex Cheong",
            rating: 4.8
        },
        {
            id: 2,
            title: "Bohemian Garden Wedding",
            description: "Intimate outdoor wedding with fairy lights, acoustic music, and rustic vibes.",
            image: "https://images.unsplash.com/photo-1519225421980-715cb0202128?w=800&auto=format&fit=crop&q=60",
            theme: "Bohemian",
            budget: 15000,
            location: "Botanical Gardens",
            likes: 356,
            author: "Sarah Jenkins",
            rating: 4.9
        },
        {
            id: 3,
            title: "80s Retro Arcade Bash",
            description: "Blast from the past with vintage arcade games, synthwave, and neon colors.",
            image: "https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=800&auto=format&fit=crop&q=60",
            theme: "Retro 80s",
            budget: 3000,
            location: "Arcade Bar",
            likes: 89,
            author: "Mike Ross",
            rating: 4.7
        },
        {
            id: 4,
            title: "Elegant Masquerade Ball",
            description: "A mysterious and sophisticated evening with masks, classical music, and champagne.",
            image: "https://images.unsplash.com/photo-1514525253440-b39345208668?w=800&auto=format&fit=crop&q=60",
            theme: "Masquerade",
            budget: 8000,
            location: "Grand Ballroom",
            likes: 212,
            author: "Elena Gilbert",
            rating: 5.0
        }
    ];

    const filteredPlans = explorePlans.filter(plan =>
        (selectedCategory === "All" || plan.theme.includes(selectedCategory)) &&
        (plan.title.toLowerCase().includes(searchTerm.toLowerCase()) || plan.theme.toLowerCase().includes(searchTerm.toLowerCase()))
    );

    return (
        <TopNavigation>
            <div className="p-8">
                <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
                    <div>
                        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">Explore Party Plans</h1>
                        <p className="text-gray-600 dark:text-gray-400">Discover trending ideas from the community</p>
                    </div>

                    <div className="relative w-full md:w-auto min-w-[300px]">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                        <input
                            type="text"
                            placeholder="Search parties..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                            className="w-full pl-10 pr-4 py-2 rounded-lg border border-gray-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-purple-500"
                        />
                    </div>
                </div>

                {/* Categories */}
                <div className="flex gap-2 overflow-x-auto pb-6 mb-2">
                    {categories.map((category) => (
                        <Button
                            key={category}
                            variant={selectedCategory === category ? "default" : "outline"}
                            onClick={() => setSelectedCategory(category)}
                            className="rounded-full whitespace-nowrap"
                        >
                            {category}
                        </Button>
                    ))}
                </div>

                {/* Grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                    {filteredPlans.map((plan) => (
                        <Card key={plan.id} className="group hover:shadow-xl transition-all duration-300 border-none bg-white/50 dark:bg-zinc-900/50 backdrop-blur-sm overflow-hidden flex flex-col h-full">
                            <div className="relative h-48 overflow-hidden">
                                <img
                                    src={plan.image}
                                    alt={plan.title}
                                    className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
                                />
                                <div className="absolute top-2 right-2 bg-black/50 backdrop-blur-md rounded-full px-2 py-1 flex items-center gap-1 text-xs text-white">
                                    <Star size={12} className="text-yellow-400 fill-current" />
                                    {plan.rating}
                                </div>
                            </div>

                            <CardHeader className="pb-2">
                                <div className="flex justify-between items-start mb-1">
                                    <span className="text-xs font-medium text-purple-600 dark:text-purple-400 uppercase tracking-wider">{plan.theme}</span>
                                    <button className="text-gray-400 hover:text-red-500 transition-colors">
                                        <Heart size={18} />
                                    </button>
                                </div>
                                <CardTitle className="text-xl line-clamp-1">{plan.title}</CardTitle>
                                <CardDescription className="line-clamp-2">{plan.description}</CardDescription>
                            </CardHeader>

                            <CardContent className="py-2 flex-grow">
                                <div className="flex flex-col gap-2 text-sm text-gray-500 dark:text-gray-400">
                                    <div className="flex items-center gap-2">
                                        <MapPin size={16} />
                                        <span className="truncate">{plan.location}</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <DollarSign size={16} />
                                        <span>Est. ${plan.budget.toLocaleString()}</span>
                                    </div>
                                </div>
                            </CardContent>

                            <CardFooter className="pt-2 border-t border-gray-100 dark:border-zinc-800 mt-auto">
                                <div className="flex justify-between items-center w-full text-sm">
                                    <span className="text-gray-500 dark:text-gray-400">by {plan.author}</span>
                                    <div className="flex items-center gap-3">
                                        <div className="flex items-center gap-1 text-gray-500">
                                            <Heart size={14} />
                                            <span>{plan.likes}</span>
                                        </div>
                                        <button className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 flex items-center gap-1">
                                            <MessageCircle size={16} />
                                            <span>Comments</span>
                                        </button>
                                    </div>
                                </div>
                            </CardFooter>
                        </Card>
                    ))}
                </div>
            </div>
        </TopNavigation>
    );
}
