import api from "./client";

export async function getCandidate(candidateId = 1) {
    const response = await api.get(`/candidates/${candidateId}`);
    return response.data;
}

export async function getRecommendations(candidateId = 1, limit = 6) {
    const response = await api.get(
        `/recommendations/${candidateId}`,
        { params: { limit } }
    );

    return response.data;
}

export async function searchJobs(query, limit = 10) {
    const response = await api.get("/search/jobs", {
        params: { q: query, limit },
    });

    return response.data;
}

export async function analyzeResume(candidateId, file) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await api.post(
        `/resumes/analyze/${candidateId}`,
        formData,
        {
            headers: {
                "Content-Type": "multipart/form-data",
            },
        }
    );

    return response.data;
}

export async function chatWithAgent(
    message,
    sessionId,
    candidateId = 1
) {
    const response = await api.post("/agent/chat", {
        message,
        session_id: sessionId,
        candidate_id: candidateId,
    });

    return response.data;
}