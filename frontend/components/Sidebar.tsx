"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, FileText, Image, LayoutGrid, Menu, X, History, Compass } from "lucide-react";
import { Button } from "@/components/ui/button";
import * as Separator from "@radix-ui/react-separator";
import ThemeToggle from "@/components/ThemeToggle";

interface SidebarProps {
    children: React.ReactNode;
}

export default function Sidebar({ children }: SidebarProps) {
    const [isOpen, setIsOpen] = useState(false);
    const pathname = usePathname();

    const navItems = [
        { name: "Home", href: "/", icon: Home },
        { name: "Current Plan", href: "/plan", icon: FileText },
        { name: "AI Visuals", href: "/visuals", icon: Image },
        { name: "Room Planning", href: "/rooms", icon: LayoutGrid },
        { name: "My History", href: "/history", icon: History },
        { name: "Explore Plans", href: "/explore", icon: Compass },
    ];

    const isActive = (href: string) => pathname === href;

    return (
        <div className="min-h-screen bg-white dark:bg-black">
            {/* Mobile menu button */}
            <Button
                variant="outline"
                size="icon"
                onClick={() => setIsOpen(!isOpen)}
                className="lg:hidden fixed top-4 left-4 z-50"
            >
                {isOpen ? <X size={20} /> : <Menu size={20} />}
            </Button>

            {/* Theme Toggle - Top Right */}
            <div className="fixed top-4 right-4 z-50">
                <ThemeToggle />
            </div>

            {/* Sidebar */}
            <aside
                className={`fixed top-0 left-0 h-full bg-white dark:bg-zinc-900 border-r border-gray-300 dark:border-zinc-700 transition-transform duration-300 z-40 ${isOpen ? "translate-x-0" : "-translate-x-full"
                    } lg:translate-x-0 w-64 flex flex-col`}
            >
                {/* Logo */}
                <div className="p-6">
                    <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                        Party Planner
                    </h1>
                    <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">AI-Powered Events</p>
                </div>

                <Separator.Root className="bg-gray-300 dark:bg-zinc-700 h-[1px]" />

                {/* Navigation */}
                <nav className="flex-1 p-4 space-y-2">
                    {navItems.map((item) => {
                        const Icon = item.icon;
                        return (
                            <Link
                                key={item.href}
                                href={item.href}
                                onClick={() => setIsOpen(false)}
                            >
                                <Button
                                    variant={isActive(item.href) ? "default" : "ghost"}
                                    className="w-full justify-start gap-3"
                                >
                                    <Icon size={20} />
                                    <span>{item.name}</span>
                                </Button>
                            </Link>
                        );
                    })}
                </nav>

                {/* Footer */}
                <div className="p-4">
                    <Separator.Root className="bg-gray-300 dark:bg-zinc-700 h-[1px] mb-4" />
                    <div className="text-xs text-gray-600 dark:text-gray-400">
                        <p>Powered by AI</p>
                        <p className="mt-1">© 2024 Party Planner</p>
                    </div>
                </div>
            </aside>

            {/* Main content */}
            <main className="lg:ml-64 min-h-screen">
                {children}
            </main>

            {/* Overlay for mobile */}
            {isOpen && (
                <div
                    className="lg:hidden fixed inset-0 bg-black bg-opacity-50 z-30"
                    onClick={() => setIsOpen(false)}
                />
            )}
        </div>
    );
}
