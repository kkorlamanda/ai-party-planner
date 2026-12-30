import TopNavigation from "@/components/TopNavigation";
import RoomPlanner from "@/components/RoomPlanner";

export default function RoomsPage() {
    return (
        <TopNavigation>
            <div className="p-8">
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">Room Planning</h1>
                    <p className="text-gray-600 dark:text-gray-400">Design the perfect layout for your event space</p>
                </div>

                <RoomPlanner planId={1} />
            </div>
        </TopNavigation>
    );
}
