import Link from "next/link";

export default function DashboardPage() {
    const myPlans = [
        { id: 1, title: "Space Themed Birthday", date: "2023-12-25", status: "In Progress" },
        { id: 2, title: "Summer BBQ", date: "2024-07-04", status: "Draft" },
    ];

    return (
        <div className="min-h-screen bg-gray-50 dark:bg-black p-8">
            <header className="flex justify-between items-center mb-8">
                <div>
                    <h1 className="text-4xl font-bold mb-2">My Dashboard</h1>
                    <p className="text-gray-600 dark:text-gray-400">Manage your party plans.</p>
                </div>
                <Link
                    href="/planner"
                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                    + New Plan
                </Link>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {myPlans.map((plan) => (
                    <Link key={plan.id} href={`/planner?id=${plan.id}`}>
                        <div className="bg-white dark:bg-zinc-900 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-zinc-800 hover:border-blue-500 transition-colors cursor-pointer">
                            <div className="flex justify-between items-start mb-4">
                                <h3 className="text-xl font-semibold">{plan.title}</h3>
                                <span className={`px-2 py-1 text-xs rounded-full ${plan.status === "In Progress" ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-800"
                                    }`}>
                                    {plan.status}
                                </span>
                            </div>
                            <p className="text-gray-500 text-sm">Date: {plan.date}</p>
                        </div>
                    </Link>
                ))}
            </div>
        </div>
    );
}
