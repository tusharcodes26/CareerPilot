import { useRef, useState } from "react";
import {
    UploadCloud,
    FileText,
    CheckCircle2,
    GraduationCap,
    BriefcaseBusiness,
    Code2,
    Sparkles,
    X,
} from "lucide-react";

import { analyzeResume } from "../api/careerpilot";


function ResumeIntelligence() {
    const inputRef = useRef(null);

    const [file, setFile] = useState(null);
    const [profile, setProfile] = useState(null);

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");


    function selectFile(selectedFile) {
        if (!selectedFile) return;

        if (selectedFile.type !== "application/pdf") {
            setError("Please upload a PDF resume.");
            return;
        }

        setFile(selectedFile);
        setProfile(null);
        setError("");
    }


    function handleDrop(event) {
        event.preventDefault();

        selectFile(event.dataTransfer.files?.[0]);
    }


    async function handleAnalyze() {
        if (!file) return;

        try {
            setLoading(true);
            setError("");

            const result = await analyzeResume(
                1,
                file
            );

            setProfile(result.resume_profile);
        } catch (err) {
            console.error(err);

            setError(
                err.response?.data?.detail ||
                "CareerPilot couldn't analyze this resume."
            );
        } finally {
            setLoading(false);
        }
    }


    function removeFile() {
        setFile(null);
        setProfile(null);
        setError("");

        if (inputRef.current) {
            inputRef.current.value = "";
        }
    }


    return (
        <div className="page">
            <header className="discover-header">
                <span className="eyebrow">
                    GEMINI-POWERED ANALYSIS
                </span>

                <h1>Turn your resume into career intelligence.</h1>

                <p>
                    CareerPilot extracts your experience, skills,
                    projects and education into a structured profile
                    used by the recommendation engine.
                </p>
            </header>


            <section className="resume-layout">
                <div className="panel resume-upload-panel">
                    <span className="eyebrow">
                        RESUME INPUT
                    </span>

                    <h2>Upload your resume</h2>

                    <p className="panel-description">
                        Upload a PDF and CareerPilot will extract and
                        analyze its contents using Gemini.
                    </p>


                    <div
                        className={
                            file
                                ? "upload-zone has-file"
                                : "upload-zone"
                        }
                        onDragOver={(event) =>
                            event.preventDefault()
                        }
                        onDrop={handleDrop}
                        onClick={() =>
                            !file && inputRef.current?.click()
                        }
                    >
                        <input
                            ref={inputRef}
                            type="file"
                            accept=".pdf,application/pdf"
                            hidden
                            onChange={(event) =>
                                selectFile(
                                    event.target.files?.[0]
                                )
                            }
                        />

                        {!file ? (
                            <>
                                <div className="upload-icon">
                                    <UploadCloud size={27} />
                                </div>

                                <strong>
                                    Drop your resume here
                                </strong>

                                <span>
                                    or click to browse • PDF only
                                </span>
                            </>
                        ) : (
                            <div className="selected-file">
                                <div className="file-icon">
                                    <FileText size={23} />
                                </div>

                                <div>
                                    <strong>{file.name}</strong>

                                    <span>
                                        {(file.size / 1024 / 1024)
                                            .toFixed(2)}{" "}
                                        MB
                                    </span>
                                </div>

                                <button
                                    type="button"
                                    className="remove-file"
                                    onClick={(event) => {
                                        event.stopPropagation();
                                        removeFile();
                                    }}
                                >
                                    <X size={17} />
                                </button>
                            </div>
                        )}
                    </div>


                    {error && (
                        <div className="search-error">
                            {error}
                        </div>
                    )}


                    <button
                        className="primary-action"
                        disabled={!file || loading}
                        onClick={handleAnalyze}
                    >
                        <Sparkles size={17} />

                        {loading
                            ? "Analyzing with Gemini..."
                            : "Analyze resume"}
                    </button>


                    <div className="analysis-flow">
                        <div>
                            <span>01</span>
                            <p>Extract PDF text</p>
                        </div>

                        <div>
                            <span>02</span>
                            <p>Gemini analysis</p>
                        </div>

                        <div>
                            <span>03</span>
                            <p>Structured profile</p>
                        </div>

                        <div>
                            <span>04</span>
                            <p>Update recommendations</p>
                        </div>
                    </div>
                </div>


                <div className="panel resume-info-panel">
                    <span className="eyebrow">
                        HOW IT WORKS
                    </span>

                    <h2>More than keyword extraction.</h2>

                    <p>
                        CareerPilot converts unstructured resume text
                        into validated candidate data using Gemini
                        structured outputs and Pydantic.
                    </p>

                    <div className="feature-stack">
                        <div>
                            <Code2 size={19} />

                            <span>
                                <strong>Skills</strong>
                                Technical capabilities detected from your
                                resume.
                            </span>
                        </div>

                        <div>
                            <BriefcaseBusiness size={19} />

                            <span>
                                <strong>Experience</strong>
                                Roles, companies, duration and impact.
                            </span>
                        </div>

                        <div>
                            <GraduationCap size={19} />

                            <span>
                                <strong>Education</strong>
                                Degrees, institutions and graduation data.
                            </span>
                        </div>

                        <div>
                            <Sparkles size={19} />

                            <span>
                                <strong>Career signals</strong>
                                Recommended roles and professional summary.
                            </span>
                        </div>
                    </div>
                </div>
            </section>


            {loading && (
                <section className="analysis-loading">
                    <div className="loader" />

                    <h3>Understanding your resume</h3>

                    <p>
                        Gemini is extracting structured career signals...
                    </p>
                </section>
            )}


            {profile && !loading && (
                <section className="resume-results">
                    <div className="section-heading">
                        <div>
                            <span className="eyebrow">
                                AI PROFILE
                            </span>

                            <h2>Resume analysis complete</h2>
                        </div>

                        <span className="analysis-success">
                            <CheckCircle2 size={15} />
                            Saved to candidate profile
                        </span>
                    </div>


                    <div className="resume-summary-card">
                        <div>
                            <span className="small-label">
                                PROFESSIONAL SUMMARY
                            </span>

                            <p>
                                {profile.professional_summary ||
                                    "No summary extracted."}
                            </p>
                        </div>

                        <div className="recommended-role-block">
                            <span className="small-label">
                                RECOMMENDED ROLES
                            </span>

                            <div className="skill-list">
                                {profile.recommended_roles?.map(
                                    (role) => (
                                        <span
                                            className="skill-chip matched"
                                            key={role}
                                        >
                                            {role}
                                        </span>
                                    )
                                )}
                            </div>
                        </div>
                    </div>


                    <div className="resume-result-grid">
                        <article className="panel result-card">
                            <div className="result-heading">
                                <Code2 size={19} />
                                <h3>Technical skills</h3>
                            </div>

                            <div className="skill-list">
                                {profile.skills?.map((skill) => (
                                    <span
                                        className="skill-chip"
                                        key={skill}
                                    >
                                        {skill}
                                    </span>
                                ))}
                            </div>
                        </article>


                        <article className="panel result-card">
                            <div className="result-heading">
                                <GraduationCap size={19} />
                                <h3>Education</h3>
                            </div>

                            <div className="timeline-list">
                                {profile.education?.map(
                                    (education, index) => (
                                        <div key={index}>
                                            <strong>
                                                {education.degree}
                                            </strong>

                                            <span>
                                                {education.institution}
                                            </span>

                                            <small>
                                                {education.graduation_year}
                                            </small>
                                        </div>
                                    )
                                )}
                            </div>
                        </article>


                        <article className="panel result-card wide">
                            <div className="result-heading">
                                <BriefcaseBusiness size={19} />
                                <h3>Experience</h3>
                            </div>

                            <div className="experience-list">
                                {profile.experience?.map(
                                    (experience, index) => (
                                        <div
                                            className="experience-item"
                                            key={index}
                                        >
                                            <div>
                                                <strong>
                                                    {experience.role}
                                                </strong>

                                                <span>
                                                    {experience.company}
                                                </span>
                                            </div>

                                            <small>
                                                {experience.duration}
                                            </small>

                                            <p>
                                                {experience.description}
                                            </p>
                                        </div>
                                    )
                                )}
                            </div>
                        </article>


                        <article className="panel result-card wide">
                            <div className="result-heading">
                                <Sparkles size={19} />
                                <h3>Projects</h3>
                            </div>

                            <div className="project-grid">
                                {profile.projects?.map(
                                    (project, index) => (
                                        <div
                                            className="project-item"
                                            key={index}
                                        >
                                            <strong>
                                                {project.name}
                                            </strong>

                                            <p>
                                                {project.description}
                                            </p>

                                            <div className="skill-list">
                                                {project.technologies?.map(
                                                    (technology) => (
                                                        <span
                                                            className="skill-chip"
                                                            key={technology}
                                                        >
                                                            {technology}
                                                        </span>
                                                    )
                                                )}
                                            </div>
                                        </div>
                                    )
                                )}
                            </div>
                        </article>
                    </div>
                </section>
            )}
        </div>
    );
}


export default ResumeIntelligence;