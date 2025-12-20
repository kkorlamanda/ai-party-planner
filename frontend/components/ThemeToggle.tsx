"use client";

import React, { useState, useEffect } from "react";
import { useTheme } from "next-themes";
import { Sun, Moon, Monitor } from "lucide-react";
import * as DropdownMenu from "@radix-ui/react-dropdown-menu";
import { Button } from "@/components/ui/button";

export default function ThemeToggle() {
    const [mounted, setMounted] = useState(false);
    const { theme, setTheme } = useTheme();

    // Avoid hydration mismatch
    useEffect(() => {
        setMounted(true);
    }, []);

    if (!mounted) {
        return (
            <Button variant="ghost" size="icon">
                <Sun size={20} />
            </Button>
        );
    }

    const getIcon = () => {
        switch (theme) {
            case "light":
                return <Sun size={20} />;
            case "dark":
                return <Moon size={20} />;
            default:
                return <Monitor size={20} />;
        }
    };

    return (
        <DropdownMenu.Root>
            <DropdownMenu.Trigger asChild>
                <Button variant="ghost" size="icon">
                    {getIcon()}
                </Button>
            </DropdownMenu.Trigger>

            <DropdownMenu.Portal>
                <DropdownMenu.Content
                    className="min-w-[160px] bg-white dark:bg-zinc-900 rounded-lg shadow-lg border border-gray-200 dark:border-zinc-800 p-1 z-50"
                    sideOffset={5}
                >
                    <DropdownMenu.Item
                        className="flex items-center gap-3 px-3 py-2 rounded-md cursor-pointer hover:bg-gray-100 dark:hover:bg-zinc-800 outline-none"
                        onClick={() => setTheme("light")}
                    >
                        <Sun size={18} />
                        <span className="text-sm">Light</span>
                        {theme === "light" && (
                            <span className="ml-auto text-purple-600">✓</span>
                        )}
                    </DropdownMenu.Item>

                    <DropdownMenu.Item
                        className="flex items-center gap-3 px-3 py-2 rounded-md cursor-pointer hover:bg-gray-100 dark:hover:bg-zinc-800 outline-none"
                        onClick={() => setTheme("dark")}
                    >
                        <Moon size={18} />
                        <span className="text-sm">Dark</span>
                        {theme === "dark" && (
                            <span className="ml-auto text-purple-600">✓</span>
                        )}
                    </DropdownMenu.Item>

                    <DropdownMenu.Item
                        className="flex items-center gap-3 px-3 py-2 rounded-md cursor-pointer hover:bg-gray-100 dark:hover:bg-zinc-800 outline-none"
                        onClick={() => setTheme("system")}
                    >
                        <Monitor size={18} />
                        <span className="text-sm">System</span>
                        {theme === "system" && (
                            <span className="ml-auto text-purple-600">✓</span>
                        )}
                    </DropdownMenu.Item>
                </DropdownMenu.Content>
            </DropdownMenu.Portal>
        </DropdownMenu.Root>
    );
}
