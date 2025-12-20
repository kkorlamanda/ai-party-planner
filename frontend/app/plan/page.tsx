"use client";

import React, { useEffect, useState } from "react";
import Sidebar from "@/components/Sidebar";
import { Calendar, DollarSign, MapPin, Users, Sparkles, Image as ImageIcon, LayoutGrid } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { useSearchParams } from "next/navigation";

interface PartyContext {
    theme?: string;
    budget?: number;
    location?: string;
    num_guests?: number;
    num_rooms?: number;
    num_tables?: number;
}

interface ParsedSections {
    timeline?: string[];
    budget_breakdown?: string[];
    venue?: string[];
    decorations?: string[];
    food_beverages?: string[];
    entertainment?: string[];
    vendors?: string[];
    other?: string[];
}

export default function PlanPage() {
    const searchParams = useSearchParams();
    const initialInput = searchParams.get("initial_input");

    const [context, setContext] = useState<PartyContext>({});
    const [sections, setSections] = useState<ParsedSections>({});
    const [aiResponse, setAiResponse] = useState("");
    const [isLoading, setIsLoading] = useState(true);
    const [chatHistory, setChatHistory] = useState<any[]>([]);
    const [isProcessing, setIsProcessing] = useState(false);
    const [chatInput, setChatInput] = useState("");

    useEffect(() => {
        if (initialInput) {
            handleInitialInput(initialInput);
        } else {
            loadPlanData();
        }
    }, [initialInput]);

    const handleChatSubmit = async () => {
        if (!chatInput.trim() || isProcessing) return;

        setIsProcessing(true);
        const message = chatInput;
        setChatInput("");

        try {
            const response = await fetch("http://localhost:8000/api/chat/message", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ content: message, session_id: "default" })
            });

            if (response.ok) {
                await loadPlanData();
            }
        } catch (error) {
            console.error("Error sending message:", error);
        } finally {
            setIsProcessing(false);
        }
    };

    const handleInitialInput = async (input: string) => {
        setIsLoading(true);
        setIsProcessing(true);
        // Optimistic UI update
        setChatHistory([{ role: "user", content: input }]);

        try {
            const response = await fetch("http://localhost:8000/api/chat/message", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ content: input, session_id: "default" })
            });

            if (response.ok) {
                // Refresh data to get the AI response and updated context
                await loadPlanData();
            }
        } catch (error) {
            console.error("Error processing initial input:", error);
        } finally {
            setIsLoading(false);
            setIsProcessing(false);
        }
    };

    const loadPlanData = async () => {
        try {
            const contextRes = await fetch("http://localhost:8000/api/chat/context/default");
            const contextData = await contextRes.json();
            setContext(contextData);

            const historyRes = await fetch("http://localhost:8000/api/chat/history/default");
            const history = await historyRes.json();
            setChatHistory(history);

            if (history.length > 0) {
                const lastAssistant = history.slice().reverse().find((msg: any) => msg.role === "assistant");
                if (lastAssistant) {
                    setAiResponse(lastAssistant.content);
                    parseSections(lastAssistant.content);
                }
            }
        } catch (error) {
            console.error("Error loading plan data:", error);
        } finally {
            setIsLoading(false);
        }
    };

    const parseSections = (text: string) => {
        const parsed: ParsedSections = {};
        const lines = text.split('\n');
        let currentSection = 'other';

        lines.forEach(line => {
            const lower = line.toLowerCase();
            if (lower.includes('timeline') || lower.includes('schedule')) {
                currentSection = 'timeline';
            } else if (lower.includes('budget') || lower.includes('cost')) {
                currentSection = 'budget_breakdown';
            } else if (lower.includes('venue') || lower.includes('location')) {
                currentSection = 'venue';
            } else if (lower.includes('decoration') || lower.includes('decor')) {
                currentSection = 'decorations';
            } else if (lower.includes('food') || lower.includes('beverage')) {
                currentSection = 'food_beverages';
            } else if (lower.includes('entertainment') || lower.includes('music')) {
                currentSection = 'entertainment';
            } else if (line.trim()) {
                if (!parsed[currentSection as keyof ParsedSections]) {
                    parsed[currentSection as keyof ParsedSections] = [];
                }
                parsed[currentSection as keyof ParsedSections]?.push(line);
            }
        });

        setSections(parsed);
    };

    if (isLoading) {
        return (
            <Sidebar>
                <div className="flex items-center justify-center min-h-screen">
                    <div className="text-center">
                        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
                        <p className="mt-4 text-gray-600 dark:text-gray-400">Loading your party plan...</p>
                    </div>
                </div>
            </Sidebar>
        );
    }

    const sectionTitles: Record<string, string> = {
        timeline: "Timeline & Schedule",
        budget_breakdown: "Budget Breakdown",
        venue: "Venue & Location",
        decorations: "Decorations & Theme",
        food_beverages: "Food & Beverages",
        entertainment: "Entertainment",
        vendors: "Vendors & Services",
        other: "Additional Details"
    };

    return (
        <Sidebar>
            <div className="p-8">
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                    {/* Left Column: Plan Details */}
                    <div className="lg:col-span-2 space-y-8">
                        {/* Hero Section */}
                        <Card className="bg-gradient-to-r from-purple-600 to-pink-600 border-none text-white">
                            <CardHeader>
                                <CardTitle className="text-4xl text-white">
                                    {context.theme ? `${context.theme} Party` : "Your Party Plan"}
                                </CardTitle>
                                <CardDescription className="text-purple-100">
                                    Let's make this celebration unforgettable!
                                </CardDescription>
                            </CardHeader>
                            <CardContent>
                                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                    {context.budget && (
                                        <div className="bg-white/20 backdrop-blur-sm rounded-lg p-4">
                                            <DollarSign size={24} className="mb-2" />
                                            <p className="text-sm opacity-90">Budget</p>
                                            <p className="text-xl font-bold">${context.budget?.toLocaleString()}</p>
                                        </div>
                                    )}
                                    {context.num_guests && (
                                        <div className="bg-white/20 backdrop-blur-sm rounded-lg p-4">
                                            <Users size={24} className="mb-2" />
                                            <p className="text-sm opacity-90">Guests</p>
                                            <p className="text-xl font-bold">{context.num_guests}</p>
                                        </div>
                                    )}
                                    {context.location && (
                                        <div className="bg-white/20 backdrop-blur-sm rounded-lg p-4">
                                            <MapPin size={24} className="mb-2" />
                                            <p className="text-sm opacity-90">Location</p>
                                            <p className="text-xl font-bold">{context.location}</p>
                                        </div>
                                    )}
                                    {context.theme && (
                                        <div className="bg-white/20 backdrop-blur-sm rounded-lg p-4">
                                            <Sparkles size={24} className="mb-2" />
                                            <p className="text-sm opacity-90">Theme</p>
                                            <p className="text-xl font-bold capitalize">{context.theme}</p>
                                        </div>
                                    )}
                                </div>
                            </CardContent>
                        </Card>

                        {/* Action Buttons */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <Link href="/visuals">
                                <Card className="hover:border-purple-500 transition-colors cursor-pointer">
                                    <CardHeader>
                                        <div className="flex items-center gap-3">
                                            <ImageIcon className="text-purple-600" size={24} />
                                            <div>
                                                <CardTitle className="text-lg">Generate AI Visuals</CardTitle>
                                                <CardDescription>Create stunning party images</CardDescription>
                                            </div>
                                        </div>
                                    </CardHeader>
                                </Card>
                            </Link>
                            <Link href="/rooms">
                                <Card className="hover:border-purple-500 transition-colors cursor-pointer">
                                    <CardHeader>
                                        <div className="flex items-center gap-3">
                                            <LayoutGrid className="text-purple-600" size={24} />
                                            <div>
                                                <CardTitle className="text-lg">Plan Rooms</CardTitle>
                                                <CardDescription>Organize multi-room layouts</CardDescription>
                                            </div>
                                        </div>
                                    </CardHeader>
                                </Card>
                            </Link>
                        </div>

                        {/* AI Response Sections */}
                        <div className="space-y-6">
                            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Party Details</h2>

                            {Object.entries(sections).map(([key, items]) => {
                                if (!items || items.length === 0) return null;

                                return (
                                    <Card key={key}>
                                        <CardHeader>
                                            <CardTitle>{sectionTitles[key] || key}</CardTitle>
                                        </CardHeader>
                                        <CardContent>
                                            <div className="space-y-2">
                                                {items.map((item: string, idx: number) => (
                                                    <p key={idx} className="text-gray-700 dark:text-gray-300">
                                                        {item}
                                                    </p>
                                                ))}
                                            </div>
                                        </CardContent>
                                    </Card>
                                );
                            })}

                            {/* Fallback */}
                            {Object.keys(sections).length === 0 && aiResponse && (
                                <Card>
                                    <CardHeader>
                                        <CardTitle>Plan Details</CardTitle>
                                    </CardHeader>
                                    <CardContent>
                                        <p className="whitespace-pre-wrap text-gray-700 dark:text-gray-300">{aiResponse}</p>
                                    </CardContent>
                                </Card>
                            )}
                        </div>
                    </div>

                    {/* Right Column: Chat Interface */}
                    <div className="lg:col-span-1">
                        <div className="sticky top-8 space-y-4">
                            <div className="bg-white dark:bg-zinc-900 rounded-xl shadow-lg border border-gray-200 dark:border-zinc-800 p-4">
                                <h3 className="text-lg font-semibold mb-2">Refine Your Plan</h3>
                                <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
                                    Add more details or make changes to your party plan
                                </p>
                                <div className="space-y-3">
                                    <input
                                        type="text"
                                        value={chatInput}
                                        onChange={(e) => setChatInput(e.target.value)}
                                        onKeyPress={(e) => e.key === "Enter" && !isProcessing && handleChatSubmit()}
                                        placeholder="e.g., Add a DJ to entertainment..."
                                        disabled={isProcessing}
                                        className="w-full p-3 rounded-lg border border-gray-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-purple-500 disabled:opacity-50 disabled:cursor-not-allowed"
                                    />
                                    <button
                                        onClick={handleChatSubmit}
                                        disabled={isProcessing || !chatInput.trim()}
                                        className="w-full px-4 py-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed font-semibold"
                                    >
                                        {isProcessing ? "Processing..." : "Update Plan"}
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </Sidebar>
    );
}
