"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, FileText, Image, LayoutGrid, History, Compass, Menu, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import ThemeToggle from "@/components/ThemeToggle";

interface TopNavigationProps {
    children: React.ReactNode;
}

export default function TopNavigation({ children }: TopNavigationProps) {
    const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
    const pathname = usePathname();

    const navItems = [
        { name: "Home", href: "/", icon: Home },
        { name: "Current Plan", href: "/plan", icon: FileText },
        { name: "AI Visuals", href: "/visuals", icon: Image },
        { name: "Room Planning", href: "/rooms", icon: LayoutGrid },
        { name: "Explore", href: "/explore", icon: Compass },
        { name: "History", href: "/history", icon: History },
    ];

    const isActive = (href: string) => pathname === href;

    return (
        <div className="min-h-screen bg-gray-50 dark:bg-black flex flex-col">
            {/* Top Navigation Bar */}
            <header className="sticky top-0 z-50 w-full border-b border-gray-200 dark:border-zinc-800 bg-white/80 dark:bg-zinc-900/80 backdrop-blur-md">
                <div className="container mx-auto px-4 h-16 flex items-center justify-between">
                    {/* Logo */}
                    <Link href="/" className="flex items-center gap-2">
                        <span className="text-xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                            Party Planner
                        </span>
                    </Link>

                    {/* Desktop Navigation */}
                    <nav className="hidden md:flex items-center gap-1">
                        {navItems.map((item) => {
                            const Icon = item.icon;
                            return (
                                <Link key={item.href} href={item.href}>
                                    <Button
                                        variant={isActive(item.href) ? "secondary" : "ghost"}
                                        className={`gap-2 h-9 px-4 rounded-full ${isActive(item.href)
                                            ? "bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-300 font-medium"
                                            : "text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200"
                                            }`}
                                    >
                                        <Icon size={16} />
                                        <span>{item.name}</span>
                                    </Button>
                                </Link>
                            );
                        })}
                    </nav>

                    {/* Actions */}
                    <div className="flex items-center gap-2">
                        <ThemeToggle />

                        {/* Mobile Menu Toggle */}
                        <Button
                            variant="ghost"
                            size="icon"
                            className="md:hidden"
                            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                        >
                            {isMobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
                        </Button>
                    </div>
                </div>

                {/* Mobile Menu */}
                {isMobileMenuOpen && (
                    <div className="md:hidden border-t border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 absolute w-full left-0 p-4 shadow-lg">
                        <nav className="flex flex-col gap-2">
                            {navItems.map((item) => {
                                const Icon = item.icon;
                                return (
                                    <Link key={item.href} href={item.href} onClick={() => setIsMobileMenuOpen(false)}>
                                        <Button
                                            variant={isActive(item.href) ? "secondary" : "ghost"}
                                            className="w-full justify-start gap-3"
                                        >
                                            <Icon size={18} />
                                            <span>{item.name}</span>
                                        </Button>
                                    </Link>
                                );
                            })}
                        </nav>
                    </div>
                )}
            </header>

            {/* Main Content */}
            <main className="flex-1 w-full max-w-[1920px] mx-auto p-4 md:p-6 lg:p-8">
                {children}
            </main>
        </div>
    );
}
