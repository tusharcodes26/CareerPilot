
import {
    LayoutDashboard,
    Search,
    FileText,
    Bot,
    Sparkles,
} from "lucide-react";

const navigation = [
    {
        id: "dashboard",
        label: "Dashboard",
        icon: LayoutDashboard,
    },
    {
        id: "jobs",
        label: "Discover Jobs",
        icon: Search,
    },
    {
        id: "resume",
        label: "Resume Intelligence",
        icon: FileText,
    },
    {
        id: "copilot",
        label: "Career Copilot",
        icon: Bot,
    },
];

function Sidebar({ activePage, onNavigate }) {
    return (
        <aside className="sidebar">
            <div className="brand">
                <div className="brand-icon">
                    <Sparkles size={21} />
                </div>

                <div>
                    <h2>CareerPilot</h2>
                    <span>AI Career Agent</span>
                </div>
            </div>

            <nav className="sidebar-nav">
                {navigation.map((item) => {
                    const Icon = item.icon;

                    return (
                        <button
                            key={item.id}
                            className={
                                activePage === item.id
                                    ? "nav-item active"
                                    : "nav-item"
                            }
                            onClick={() => onNavigate(item.id)}
                        >
                            <Icon size={19} />
                            <span>{item.label}</span>
                        </button>
                    );
                })}
            </nav>

            <div className="sidebar-footer">
                <div className="status-dot" />

                <div>
                    <strong>CareerPilot AI</strong>
                    <span>Systems operational</span>
                </div>
            </div>
        </aside>
    );
}

export default Sidebar;