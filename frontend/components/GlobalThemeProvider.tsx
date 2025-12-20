"use client";

import { Theme, ThemeProps } from "@radix-ui/themes";
import { useEffect, useState } from "react";

interface ThemeConfig {
    accentColor: ThemeProps["accentColor"];
    grayColor: ThemeProps["grayColor"];
    radius: ThemeProps["radius"];
    scaling: ThemeProps["scaling"];
    panelBackground: ThemeProps["panelBackground"];
}

const defaultConfig: ThemeConfig = {
    accentColor: "violet",
    grayColor: "slate",
    radius: "large",
    scaling: "100%",
    panelBackground: "translucent",
};

export function GlobalThemeProvider({ children }: { children: React.ReactNode }) {
    const [config, setConfig] = useState<ThemeConfig>(defaultConfig);
    const [mounted, setMounted] = useState(false);

    useEffect(() => {
        setMounted(true);
        // Fetch theme config from API
        fetch("http://localhost:8000/api/settings/theme")
            .then((res) => res.json())
            .then((data) => {
                if (data) {
                    setConfig(data);
                }
            })
            .catch((err) => console.error("Failed to fetch theme config:", err));
    }, []);

    if (!mounted) {
        return <>{children}</>;
    }

    return (
        <Theme
            accentColor={config.accentColor}
            grayColor={config.grayColor}
            radius={config.radius}
            scaling={config.scaling}
            panelBackground={config.panelBackground}
        >
            <div className="min-h-screen bg-gradient-to-br from-gray-50 via-gray-50 to-gray-100 dark:from-gray-950 dark:via-gray-900 dark:to-gray-950 transition-colors duration-500">
                {children}
            </div>
        </Theme>
    );
}
