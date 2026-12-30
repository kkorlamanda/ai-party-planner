"use client";

import React, { useState, useEffect } from "react";
import { X, Download, Sparkles } from "lucide-react";

interface ImageGalleryProps {
    planId: number; // Keep for potential future use or consistency, though mostly unused now if logic is lifted.
    images: string[];
}

export default function ImageGallery({ planId, images }: ImageGalleryProps) {
    const [selectedImage, setSelectedImage] = useState<string | null>(null);

    // Helper to get full image URL
    const getImageUrl = (url: string) => {
        if (!url) return "";
        if (url.startsWith("/")) {
            return `http://localhost:8000${url}`;
        }
        return url;
    };

    return (
        <div className="bg-white dark:bg-zinc-900 rounded-xl shadow-lg p-6 border border-gray-200 dark:border-zinc-800">
            <h3 className="text-xl font-bold mb-4 text-gray-900 dark:text-white flex items-center gap-2">
                <Sparkles size={20} className="text-purple-500" />
                Event Gallery
            </h3>

            {/* Carousel Container */}
            <div className="relative group">
                {/* Gradient Masks */}
                <div className="absolute left-0 top-0 bottom-0 w-24 bg-gradient-to-r from-white via-white/80 to-transparent dark:from-zinc-900 dark:via-zinc-900/80 z-20 pointer-events-none"></div>
                <div className="absolute right-0 top-0 bottom-0 w-24 bg-gradient-to-l from-white via-white/80 to-transparent dark:from-zinc-900 dark:via-zinc-900/80 z-20 pointer-events-none"></div>

                <div
                    className="flex gap-8 overflow-x-auto pb-8 pt-4 px-[50%] no-scrollbar snap-x snap-mandatory scroll-smooth"
                    style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}
                >
                    {images.map((imgUrl, index) => (
                        <div
                            key={index}
                            className="relative flex-none w-80 aspect-video rounded-xl transition-all duration-500 ease-out hover:scale-110 hover:z-30 snap-center"
                            onMouseEnter={(e) => {
                                e.currentTarget.scrollIntoView({
                                    behavior: 'smooth',
                                    inline: 'center',
                                    block: 'nearest'
                                });
                            }}
                        >
                            <div
                                className="w-full h-full cursor-pointer rounded-xl overflow-hidden shadow-lg border border-gray-200 dark:border-zinc-800"
                                onClick={() => setSelectedImage(getImageUrl(imgUrl))}
                            >
                                <img
                                    src={getImageUrl(imgUrl)}
                                    alt={`Gallery Image ${index + 1}`}
                                    className="w-full h-full object-cover"
                                />
                                <div className="absolute inset-0 bg-black/0 hover:bg-black/10 transition-colors flex items-center justify-center">
                                    <Download className="text-white opacity-0 hover:opacity-100 transition-opacity drop-shadow-md" size={24} />
                                </div>
                            </div>
                        </div>
                    ))}

                    {/* Fallback if no images are present */}
                    {images.length === 0 && (
                        <div className="flex-none w-80 aspect-video rounded-xl border-2 border-dashed border-gray-200 dark:border-zinc-800 flex flex-col items-center justify-center text-gray-400">
                            <Sparkles className="mb-2 opacity-50" size={32} />
                            <p className="text-sm">Gallery empty</p>
                        </div>
                    )}
                </div>
            </div>

            {/* Image Modal */}
            {selectedImage && (
                <div
                    className="fixed inset-0 bg-black/90 flex items-center justify-center z-[100] p-4 backdrop-blur-sm"
                    onClick={() => setSelectedImage(null)}
                >
                    <div className="relative max-w-7xl w-full max-h-[90vh] flex flex-col items-center">
                        <button
                            onClick={() => setSelectedImage(null)}
                            className="absolute -top-12 right-0 text-white/80 hover:text-white transition-colors"
                        >
                            <X size={32} />
                        </button>
                        <img
                            src={selectedImage}
                            alt="Full size"
                            className="max-h-[85vh] rounded-lg shadow-2xl"
                        />
                    </div>
                </div>
            )}
        </div>
    );
}
