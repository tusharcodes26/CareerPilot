
import {
    MapPin,
    Building2,
    CheckCircle2,
} from "lucide-react";

import MatchScore from "./MatchScore";

function JobCard({ job }) {
    return (
        <article className="job-card">
            <div className="job-card-header">
                <div>
                    <span className="job-type">
                        Recommended role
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
                </div>

                <MatchScore score={job.match_score} />
            </div>

            {job.matched_skills?.length > 0 && (
                <div className="matched-section">
                    <span className="small-label">
                        Matching skills
                    </span>

                    <div className="skill-list">
                        {job.matched_skills
                            .slice(0, 5)
                            .map((skill) => (
                                <span
                                    className="skill-chip matched"
                                    key={skill}
                                >
                                    <CheckCircle2 size={13} />
                                    {skill}
                                </span>
                            ))}
                    </div>
                </div>
            )}

            <p className="job-explanation">
                {job.explanation}
            </p>
        </article>
    );
}

export default JobCard;