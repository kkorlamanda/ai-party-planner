"use client";

import TopNavigation from "@/components/TopNavigation";
import ImageGallery from "@/components/ImageGallery";

export default function VisualsPage() {
    return (
        <TopNavigation>
            <div className="p-8">
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">AI-Generated Visuals</h1>
                    <p className="text-gray-600 dark:text-gray-400">Your party visualizations are auto-generated from your plan details</p>
                </div>

                <ImageGallery planId={1} />
            </div>
        </TopNavigation>
    );
}
