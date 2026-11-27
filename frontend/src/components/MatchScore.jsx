
function MatchScore({ score = 0 }) {
    const safeScore = Math.round(Number(score) || 0);

    return (
        <div className="match-score">
            <div
                className="score-ring"
                style={{
                    "--score": `${safeScore * 3.6}deg`,
                }}
            >
                <div className="score-inner">
                    <strong>{safeScore}%</strong>
                    <span>match</span>
                </div>
            </div>
        </div>
    );
}

export default MatchScore;