import { useState } from "react";
import {
    Search,
    MapPin,
    Building2,
    Sparkles,
} from "lucide-react";

import { searchJobs } from "../api/careerpilot";


function DiscoverJobs() {
    const [query, setQuery] = useState("");
    const [jobs, setJobs] = useState([]);

    const [loading, setLoading] = useState(false);
    const [searched, setSearched] = useState(false);
    const [error, setError] = useState("");


    async function handleSearch(event) {
        event.preventDefault();

        if (query.trim().length < 3) {
            return;
        }

        try {
            setLoading(true);
            setError("");
            setSearched(true);

            const data = await searchJobs(
                query.trim(),
                10
            );

            setJobs(data.results || []);
        } catch (err) {
            console.error(err);

            setError(
                "CareerPilot couldn't complete this search."
            );

            setJobs([]);
        } finally {
            setLoading(false);
        }
    }


    const exampleQueries = [
        "Remote AI internship using Python and LLMs",
        "Backend internship with PostgreSQL and Docker",
        "Java Spring Boot internship",
        "Machine learning internship using Python",
    ];


    return (
        <div className="page">
            <header className="discover-header">
                <span className="eyebrow">
                    VECTOR-POWERED DISCOVERY
                </span>

                <h1>Discover your next opportunity.</h1>

                <p>
                    Search by meaning, not keywords. CareerPilot
                    understands roles, technologies and career intent
                    using semantic embeddings.
                </p>
            </header>


            <form
                className="semantic-search"
                onSubmit={handleSearch}
            >
                <Search size={21} />

                <input
                    value={query}
                    onChange={(event) =>
                        setQuery(event.target.value)
                    }
                    placeholder="Describe the kind of opportunity you want..."
                />

                <button
                    type="submit"
                    disabled={loading}
                >
                    {loading ? "Searching..." : "Search jobs"}
                </button>
            </form>


            <div className="query-suggestions">
                <span>Try:</span>

                {exampleQueries.map((example) => (
                    <button
                        key={example}
                        onClick={() => setQuery(example)}
                    >
                        {example}
                    </button>
                ))}
            </div>


            {!searched && (
                <section className="search-empty">
                    <div className="search-empty-icon">
                        <Sparkles size={26} />
                    </div>

                    <h2>Semantic job discovery</h2>

                    <p>
                        CareerPilot converts your search into a
                        384-dimensional embedding and retrieves
                        semantically similar jobs using pgvector.
                    </p>
                </section>
            )}


            {error && (
                <div className="search-error">
                    {error}
                </div>
            )}


            {searched && !loading && !error && (
                <section className="search-results">
                    <div className="section-heading">
                        <div>
                            <span className="eyebrow">
                                SEMANTIC RESULTS
                            </span>

                            <h2>
                                {jobs.length} opportunities found
                            </h2>
                        </div>

                        <span className="ranking-note">
                            Ranked by vector similarity
                        </span>
                    </div>


                    {jobs.length === 0 ? (
                        <div className="search-empty">
                            <h2>No matching opportunities</h2>

                            <p>
                                Try describing the role with different
                                skills or technologies.
                            </p>
                        </div>
                    ) : (
                        <div className="search-job-list">
                            {jobs.map((job, index) => (
                                <article
                                    className="search-job-card"
                                    key={job.id}
                                >
                                    <div className="search-rank">
                                        #{index + 1}
                                    </div>

                                    <div className="search-job-main">
                                        <span className="job-type">
                                            SEMANTIC MATCH
                                        </span>

                                        <h3>{job.title}</h3>

                                        <div className="job-meta">
                                            <span>
                                                <Building2 size={15} />
                                                {job.company}
                                            </span>

                                            <span>
                                                <MapPin size={15} />
                                                {job.location}
                                            </span>
                                        </div>

                                        <p className="search-description">
                                            {job.description}
                                        </p>

                                        <div className="skill-list">
                                            {job.skills
                                                ?.split(",")
                                                .map((skill) => skill.trim())
                                                .filter(Boolean)
                                                .slice(0, 8)
                                                .map((skill) => (
                                                    <span
                                                        className="skill-chip"
                                                        key={skill}
                                                    >
                                                        {skill}
                                                    </span>
                                                ))}
                                        </div>
                                    </div>

                                    <div className="similarity-score">
                                        <strong>
                                            {Math.round(
                                                job.similarity_score
                                            )}
                                            %
                                        </strong>

                                        <span>similarity</span>
                                    </div>
                                </article>
                            ))}
                        </div>
                    )}
                </section>
            )}
        </div>
    );
}


export default DiscoverJobs;