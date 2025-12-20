"use client";

import ChatWindow from "@/components/ChatWindow";
import ThemeToggle from "@/components/ThemeToggle";
import { useRouter } from "next/navigation";
import { useState, useEffect } from "react";

const PARTY_IDEAS = [
    "plan a space-themed birthday party for 50 guests with a $5000 budget",
    "organize a bachelor party in Las Vegas for 15 people",
    "throw an elegant office holiday gathering for 100 employees",
    "create a tropical beach wedding reception for 80 guests",
    "host a surprise 50th birthday celebration with live music",
    "arrange a corporate team building event with outdoor activities",
    "plan a sweet sixteen party with a DJ and photo booth",
    "organize a graduation party with catering for 60 people",
    "throw a Halloween costume party with spooky decorations",
    "host a baby shower brunch for 30 guests"
];

export default function HomePage() {
    const router = useRouter();
    const [currentIdeaIndex, setCurrentIdeaIndex] = useState(0);
    const [displayedText, setDisplayedText] = useState("");
    const [isDeleting, setIsDeleting] = useState(false);
    const [typingSpeed, setTypingSpeed] = useState(50);

    const handleChatSubmit = (message: string) => {
        // Encode message and redirect to plan page
        const encodedMessage = encodeURIComponent(message);
        router.push(`/plan?initial_input=${encodedMessage}`);
    };

    useEffect(() => {
        let timeoutId: NodeJS.Timeout;

        const currentIdea = PARTY_IDEAS[currentIdeaIndex];

        const handleTyping = () => {
            if (isDeleting) {
                // Deleting
                if (displayedText.length > 0) {
                    setDisplayedText(currentIdea.substring(0, displayedText.length - 1));
                    setTypingSpeed(30);
                } else {
                    // Finished deleting, move to next idea
                    setIsDeleting(false);
                    setCurrentIdeaIndex((prev) => (prev + 1) % PARTY_IDEAS.length);
                    // Pause before starting to type new idea
                    setTypingSpeed(500);
                }
            } else {
                // Typing forward
                if (displayedText.length < currentIdea.length) {
                    setDisplayedText(currentIdea.substring(0, displayedText.length + 1));
                    setTypingSpeed(50);
                } else {
                    // Finished typing, wait then start deleting
                    setIsDeleting(true);
                    // Longer pause when full text is visible
                    setTypingSpeed(2000);
                }
            }
        };

        timeoutId = setTimeout(handleTyping, typingSpeed);

        return () => clearTimeout(timeoutId);
    }, [displayedText, isDeleting, currentIdeaIndex, typingSpeed]);

    return (
        <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 flex items-center justify-center p-4">
            {/* Theme Toggle - Top Right */}
            <div className="fixed top-4 right-4 z-50">
                <ThemeToggle />
            </div>

            {/* Background decoration */}
            <div className="absolute inset-0 overflow-hidden">
                <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob"></div>
                <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-blue-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-2000"></div>
                <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-80 h-80 bg-pink-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-4000"></div>
            </div>

            {/* Main content */}
            <div className="relative z-10 w-full max-w-4xl">
                {/* Header */}
                <div className="text-center mb-8">
                    <h1 className="text-5xl md:text-6xl font-bold text-white mb-4 bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-pink-400">
                        Party Planner AI
                    </h1>
                    <p className="text-xl text-gray-300">
                        Tell us about your dream party, and we'll make it happen
                    </p>
                </div>

                {/* Chat Window */}
                <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl border border-white/20 p-6">
                    <ChatWindow onSend={handleChatSubmit} />
                </div>

                {/* Footer hint with typing effect */}
                <div className="mt-6 max-w-2xl mx-auto">
                    <p className="text-gray-400 text-sm min-h-[1.5rem] text-left">
                        💡 Try: <span className="text-gray-300">I want to {displayedText}</span>
                        <span className="animate-pulse">|</span>
                    </p>
                </div>
            </div>
        </div>
    );
}
