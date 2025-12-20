"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useToast } from "@/components/ui/use-toast";
import { Theme } from "@radix-ui/themes";

const accentColors = [
    "gray", "gold", "bronze", "brown", "yellow", "amber", "orange", "tomato", "red", "ruby", "crimson", "pink", "plum", "purple", "violet", "iris", "indigo", "blue", "cyan", "teal", "jade", "green", "grass", "lime", "mint", "sky"
];

const grayColors = [
    "gray", "mauve", "slate", "sage", "olive", "sand"
];

const radii = ["none", "small", "medium", "large", "full"];
const scalings = ["90%", "95%", "100%", "105%", "110%"];

export default function AdminSettingsPage() {
    const { toast } = useToast();
    const [config, setConfig] = useState({
        accentColor: "violet",
        grayColor: "slate",
        radius: "large",
        scaling: "100%",
        panelBackground: "translucent"
    });
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        // Fetch current settings
        fetch("http://localhost:8000/api/settings/theme")
            .then(res => res.json())
            .then(data => {
                if (data) setConfig(data);
            })
            .catch(err => console.error("Failed to fetch settings:", err));
    }, []);

    const handleSave = async () => {
        setLoading(true);
        try {
            const res = await fetch("http://localhost:8000/api/settings/theme", {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(config)
            });

            if (res.ok) {
                toast({
                    title: "Settings saved",
                    description: "Global theme configuration has been updated.",
                });
                // Force reload to apply changes globally if needed, or rely on context update
                window.location.reload();
            } else {
                throw new Error("Failed to save");
            }
        } catch (error) {
            toast({
                title: "Error",
                description: "Failed to save settings.",
                variant: "destructive"
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container mx-auto py-10">
            <h1 className="text-3xl font-bold mb-8">Admin Settings</h1>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <Card>
                    <CardHeader>
                        <CardTitle>Theme Configuration</CardTitle>
                        <CardDescription>Customize the global look and feel of the application.</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-6">
                        <div className="space-y-2">
                            <Label>Accent Color</Label>
                            <div className="flex flex-wrap gap-2">
                                {accentColors.map(color => (
                                    <button
                                        key={color}
                                        className={`w-6 h-6 rounded-full border ${config.accentColor === color ? 'ring-2 ring-offset-2 ring-black dark:ring-white' : ''}`}
                                        style={{ backgroundColor: `var(--${color}-9)` }}
                                        onClick={() => setConfig({ ...config, accentColor: color })}
                                        title={color}
                                    />
                                ))}
                            </div>
                        </div>

                        <div className="space-y-2">
                            <Label>Gray Color</Label>
                            <Select
                                value={config.grayColor}
                                onValueChange={(val) => setConfig({ ...config, grayColor: val })}
                            >
                                <SelectTrigger>
                                    <SelectValue placeholder="Select gray color" />
                                </SelectTrigger>
                                <SelectContent>
                                    {grayColors.map(color => (
                                        <SelectItem key={color} value={color}>{color}</SelectItem>
                                    ))}
                                </SelectContent>
                            </Select>
                        </div>

                        <div className="space-y-2">
                            <Label>Radius</Label>
                            <Select
                                value={config.radius}
                                onValueChange={(val) => setConfig({ ...config, radius: val })}
                            >
                                <SelectTrigger>
                                    <SelectValue placeholder="Select radius" />
                                </SelectTrigger>
                                <SelectContent>
                                    {radii.map(r => (
                                        <SelectItem key={r} value={r}>{r}</SelectItem>
                                    ))}
                                </SelectContent>
                            </Select>
                        </div>

                        <div className="space-y-2">
                            <Label>Scaling</Label>
                            <Select
                                value={config.scaling}
                                onValueChange={(val) => setConfig({ ...config, scaling: val })}
                            >
                                <SelectTrigger>
                                    <SelectValue placeholder="Select scaling" />
                                </SelectTrigger>
                                <SelectContent>
                                    {scalings.map(s => (
                                        <SelectItem key={s} value={s}>{s}</SelectItem>
                                    ))}
                                </SelectContent>
                            </Select>
                        </div>

                        <Button onClick={handleSave} disabled={loading} className="w-full">
                            {loading ? "Saving..." : "Save Changes"}
                        </Button>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader>
                        <CardTitle>Live Preview</CardTitle>
                        <CardDescription>See how the theme looks with current settings.</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <Theme
                            accentColor={config.accentColor as any}
                            grayColor={config.grayColor as any}
                            radius={config.radius as any}
                            scaling={config.scaling as any}
                            panelBackground={config.panelBackground as any}
                        >
                            <div className="p-6 rounded-lg border bg-[var(--color-panel-solid)] space-y-4">
                                <h3 className="text-lg font-bold">Preview Content</h3>
                                <p className="text-[var(--gray-11)]">This is how your content will look.</p>
                                <div className="flex gap-2">
                                    <Button>Primary Button</Button>
                                    <Button variant="secondary">Secondary</Button>
                                    <Button variant="outline">Outline</Button>
                                </div>
                            </div>
                        </Theme>
                    </CardContent>
                </Card>
            </div>
        </div>
    );
}
