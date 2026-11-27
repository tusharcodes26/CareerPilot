import { useEffect, useState } from "react";

import {
    BriefcaseBusiness,
    BrainCircuit,
    MapPin,
    Target,
    UserRound,
} from "lucide-react";

import {
    getCandidate,
    getRecommendations,
} from "../api/careerpilot";

import JobCard from "../components/JobCard";

function Dashboard() {
    const [candidate, setCandidate] = useState(null);
    const [recommendations, setRecommendations] =
        useState([]);

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadDashboard() {
            try {
                setLoading(true);

                const [candidateData, recommendationData] =
                    await Promise.all([
                        getCandidate(1),
                        getRecommendations(1, 6),
                    ]);

                setCandidate(candidateData);

                setRecommendations(
                    recommendationData.recommendations || []
                );
            } catch (err) {
                console.error(err);

                setError(
                    "CareerPilot couldn't load your dashboard."
                );
            } finally {
                setLoading(false);
            }
        }

        loadDashboard();
    }, []);

    if (loading) {
        return (
            <div className="page-state">
                <div className="loader" />
                <p>Building your career dashboard...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="page-state error-state">
                <h2>Unable to load dashboard</h2>
                <p>{error}</p>
            </div>
        );
    }

    const skills =
        candidate?.skills
            ?.split(",")
            .map((skill) => skill.trim())
            .filter(Boolean) || [];

    const bestMatch =
        recommendations.length > 0
            ? recommendations[0].match_score
            : 0;

    return (
        <div className="page">
            <header className="page-header">
                <div>
                    <span className="eyebrow">
                        PERSONALIZED CAREER INTELLIGENCE
                    </span>

                    <h1>
                        Welcome back,{" "}
                        {candidate?.name?.split(" ")[0] || "Candidate"}
                    </h1>

                    <p>
                        Your profile, recommendations and career
                        signals — powered by CareerPilot AI.
                    </p>
                </div>

                <div className="profile-pill">
                    <div className="profile-avatar">
                        <UserRound size={20} />
                    </div>

                    <div>
                        <strong>{candidate?.name}</strong>
                        <span>{candidate?.preferred_role}</span>
                    </div>
                </div>
            </header>

            <section className="stat-grid">
                <div className="stat-card">
                    <div className="stat-icon">
                        <Target size={21} />
                    </div>

                    <div>
                        <span>Best Match</span>
                        <strong>{Math.round(bestMatch)}%</strong>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">
                        <BriefcaseBusiness size={21} />
                    </div>

                    <div>
                        <span>Recommendations</span>
                        <strong>{recommendations.length}</strong>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">
                        <BrainCircuit size={21} />
                    </div>

                    <div>
                        <span>Profile Skills</span>
                        <strong>{skills.length}</strong>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">
                        <MapPin size={21} />
                    </div>

                    <div>
                        <span>Preference</span>
                        <strong>
                            {candidate?.preferred_location || "Any"}
                        </strong>
                    </div>
                </div>
            </section>

            <div className="dashboard-grid">
                <section className="panel profile-panel">
                    <div className="panel-heading">
                        <div>
                            <span className="eyebrow">
                                YOUR PROFILE
                            </span>

                            <h2>Career snapshot</h2>
                        </div>
                    </div>

                    <div className="profile-details">
                        <div>
                            <span>Target role</span>
                            <strong>
                                {candidate?.preferred_role}
                            </strong>
                        </div>

                        <div>
                            <span>Preferred location</span>
                            <strong>
                                {candidate?.preferred_location}
                            </strong>
                        </div>
                    </div>

                    <div className="skills-block">
                        <span className="small-label">
                            Skills detected from your resume
                        </span>

                        <div className="skill-list">
                            {skills.slice(0, 14).map((skill) => (
                                <span
                                    className="skill-chip"
                                    key={skill}
                                >
                                    {skill}
                                </span>
                            ))}
                        </div>

                        {skills.length > 14 && (
                            <span className="more-skills">
                                +{skills.length - 14} more skills
                            </span>
                        )}
                    </div>
                </section>

                <section className="panel insight-panel">
                    <span className="eyebrow">
                        AI INSIGHT
                    </span>

                    <h2>Your profile is strongest in backend systems.</h2>

                    <p>
                        CareerPilot detected substantial experience
                        across APIs, databases and full-stack
                        engineering. Your AI-oriented roles currently
                        show skill gaps around LLMs, RAG and embeddings.
                    </p>

                    <div className="insight-callout">
                        <BrainCircuit size={20} />

                        <span>
                            Career Copilot can help you build a roadmap
                            toward your target AI role.
                        </span>
                    </div>
                </section>
            </div>

            <section className="recommendations-section">
                <div className="section-heading">
                    <div>
                        <span className="eyebrow">
                            PERSONALIZED RANKING
                        </span>

                        <h2>Top opportunities for you</h2>
                    </div>

                    <span className="ranking-note">
                        Semantic + skills + role + location
                    </span>
                </div>

                <div className="jobs-grid">
                    {recommendations
                        .slice(0, 4)
                        .map((job) => (
                            <JobCard
                                key={job.job_id}
                                job={job}
                            />
                        ))}
                </div>
            </section>
        </div>
    );
}

export default Dashboard;