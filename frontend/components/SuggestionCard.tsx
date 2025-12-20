import React from "react";

interface Suggestion {
    id: number;
    name: string;
    price?: number;
    description?: string;
    image?: string;
    location?: string;
}

interface SuggestionCardProps {
    suggestion: Suggestion;
    type: "product" | "venue" | "service";
}

export default function SuggestionCard({ suggestion, type }: SuggestionCardProps) {
    return (
        <div className="group relative bg-white dark:bg-zinc-900 rounded-xl overflow-hidden border border-gray-200 dark:border-zinc-800 hover:shadow-lg transition-shadow">
            <div className="aspect-square w-full bg-gray-200 dark:bg-zinc-800 relative">
                {suggestion.image ? (
                    <img src={suggestion.image} alt={suggestion.name} className="object-cover w-full h-full" />
                ) : (
                    <div className="flex items-center justify-center h-full text-gray-400">No Image</div>
                )}
            </div>
            <div className="p-4">
                <h3 className="font-semibold text-lg mb-1">{suggestion.name}</h3>
                {suggestion.price && (
                    <p className="text-blue-600 font-medium">${suggestion.price.toLocaleString()}</p>
                )}
                {suggestion.location && (
                    <p className="text-sm text-gray-500">{suggestion.location}</p>
                )}
                {suggestion.description && (
                    <p className="text-sm text-gray-600 dark:text-gray-400 mt-2 line-clamp-2">{suggestion.description}</p>
                )}
            </div>
        </div>
    );
}
