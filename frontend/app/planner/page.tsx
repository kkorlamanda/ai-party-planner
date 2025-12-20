import ChatWindow from "@/components/ChatWindow";
import PlanViewer from "@/components/PlanViewer";
import SuggestionCard from "@/components/SuggestionCard";
import ImageGallery from "@/components/ImageGallery";
import RoomPlanner from "@/components/RoomPlanner";

export default function PlannerPage() {
    // Mock data for display
    const currentPlan = {
        id: 1,
        title: "Space Themed Birthday",
        budget: 5000,
        currency: "USD",
        event_date: "2023-12-25",
        location: "Starlight Hall",
        description: "A futuristic birthday bash with galaxy decorations."
    };

    const suggestions = [
        { id: 1, name: "Galaxy Cake", price: 150, description: "Delicious chocolate cake with galaxy glaze." },
        { id: 2, name: "Astronaut Costume", price: 80, description: "High quality replica suit." },
    ];

    return (
        <div className="min-h-screen bg-gray-50 dark:bg-black p-8">
            <header className="mb-8">
                <h1 className="text-4xl font-bold mb-2">Party Planner</h1>
                <p className="text-gray-600 dark:text-gray-400">Design your perfect event with AI assistance.</p>
            </header>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Left Column: Chat */}
                <div className="lg:col-span-1">
                    <ChatWindow />
                </div>

                {/* Right Column: Plan & Suggestions */}
                <div className="lg:col-span-2 space-y-8">
                    <section>
                        <h2 className="text-2xl font-semibold mb-4">Current Plan</h2>
                        <PlanViewer plan={currentPlan} />
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4">AI-Generated Visuals</h2>
                        <ImageGallery planId={currentPlan.id} />
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4">Room Planning</h2>
                        <RoomPlanner planId={currentPlan.id} />
                    </section>

                    <section>
                        <h2 className="text-2xl font-semibold mb-4">Suggestions</h2>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            {suggestions.map((s) => (
                                <SuggestionCard key={s.id} suggestion={s} type="product" />
                            ))}
                        </div>
                    </section>
                </div>
            </div>
        </div>
    );
}
